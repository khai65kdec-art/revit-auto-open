# -*- coding: utf-8 -*-
"""When a schedule was missed: read the Windows System log (no admin needed)
to find out what the PC did around that time (Sleep, Shut down, Sign out...),
and write a report about it."""
import re
import datetime
import threading
import time

from autoopen import storage, waketask

_IDS = (1, 12, 13, 27, 42, 107, 506, 507, 1074, 7001, 7002)

_TARGET = {"4": u"Sleep", "5": u"Hibernate", "6": u"Hibernate (Fast Startup after Shut down)"}
_BOOT = {"0": u"cold start (after Shut down / power loss)",
         "1": u"fast start (Fast Startup, after Shut down)",
         "2": u"resumed from Hibernate"}


def _local(utc_text):
    try:
        t = datetime.datetime.strptime(utc_text[:19], "%Y-%m-%dT%H:%M:%S")
        offset = datetime.datetime.now() - datetime.datetime.utcnow()
        return t + datetime.timedelta(seconds=round(offset.total_seconds() / 60.0) * 60)
    except Exception:
        return None


def _data(xml, name):
    m = re.search(r"<Data Name='" + name + r"'>([^<]*)</Data>", xml)
    return m.group(1).strip() if m else ""


def read_events(hours):
    """Power-related events of the last `hours`, oldest first: list of dicts."""
    q = ("*[System[(" + " or ".join("EventID=%d" % i for i in _IDS) + ")"
         " and TimeCreated[timediff(@SystemTime) <= %d]]]" % int(hours * 3600 * 1000))
    code, out = waketask.run("wevtutil.exe", 'qe System /q:"' + q + '" /f:xml /c:400 /rd:true', 30000)
    out = out.replace('"', "'")
    events = []
    for x in re.findall(r"<Event .*?</Event>", out, re.S):
        prov = re.search(r"<Provider Name='([^']*)'", x)
        eid = re.search(r"<EventID[^>]*>(\d+)</EventID>", x)
        tc = re.search(r"SystemTime='([^']*)'", x)
        if not (prov and eid and tc):
            continue
        t = _local(tc.group(1))
        if t is None:
            continue
        events.append({"time": t, "prov": prov.group(1), "id": int(eid.group(1)), "xml": x})
    events.sort(key=lambda e: e["time"])
    return events


def describe(e):
    """(kind, text) or None. kind: down / up / logoff / logon / info."""
    p, i, x = e["prov"], e["id"], e["xml"]
    if "Kernel-Power" in p and i == 42:
        ts = _data(x, "TargetState")
        return ("sleep" if ts in ("4", "5") else "down"), u"PC entered " + _TARGET.get(ts, u"rest state (" + ts + u")")
    if "Kernel-Power" in p and i == 107:
        return "up", u"PC woke up from Sleep"
    if "Power-Troubleshooter" in p and i == 1:
        src = _data(x, "WakeSourceText")
        return "up", u"PC woke up" + (u" (woken by: " + src + u")" if src else u"")
    if "Kernel-Power" in p and i == 506:
        return "sleep", u"PC entered Modern Standby"
    if "Kernel-Power" in p and i == 507:
        return "up", u"PC left Modern Standby"
    if "Kernel-General" in p and i == 13:
        return "down", u"Windows shut down (Shut down / Restart)"
    if "Kernel-General" in p and i == 12:
        return "up", u"Windows started"
    if "Kernel-Boot" in p and i == 27:
        return "info", u"Start type: " + _BOOT.get(_data(x, "BootType"), _data(x, "BootType"))
    if p == "User32" and i == 1074:
        what = _data(x, "param5") or u"shut down"
        who = _data(x, "param7")
        prog = _data(x, "param1")
        return "down", (u"Command: " + what + u" from " + (prog.split("\\")[-1] if prog else u"?") +
                        (u" (" + who + u")" if who else u""))
    if "Winlogon" in p and i == 7002:
        return "logoff", u"Signed out"
    if "Winlogon" in p and i == 7001:
        return "logon", u"Signed in"
    return None


def analyze(due, now=None):
    """What happened around `due` (the planned time). Returns a dict with
    cause, hint and timeline [(time, text)] from about 16 h before `due`."""
    now = now or datetime.datetime.now()
    start = due - datetime.timedelta(hours=16)
    hours = max(1.0, (now - start).total_seconds() / 3600.0)
    res = {"due": due, "cause": u"", "hint": u"", "timeline": [], "ok": True}
    try:
        events = read_events(hours)
    except Exception as ex:
        res["ok"] = False
        res["cause"] = u"Could not read the Windows log (" + str(ex) + u")."
        return res
    rows = []
    for e in events:
        d = describe(e)
        if d and e["time"] >= start:
            rows.append((e["time"], d[0], d[1]))
    res["timeline"] = [(t, txt) for t, _, txt in rows]

    before = [r for r in rows if r[0] <= due]
    # Woke on time = within 2 minutes after the planned time (the wake timer itself).
    near = [r for r in rows if -60 <= (r[0] - due).total_seconds() <= 120 and r[1] == "up"]
    last_down = None
    for r in reversed(before):
        if r[1] in ("sleep", "down"):
            last_down = r
            break
    logged_off = False
    for r in reversed(before):
        if r[1] == "logon":
            break
        if r[1] == "logoff":
            logged_off = r
            break

    hhmm = lambda t: t.strftime("%H:%M %d/%m")
    if near:
        res["cause"] = u"The PC DID wake on time (" + hhmm(near[0][0]) + u")."
        res["hint"] = u"The problem is in opening Revit or the file. See the app log ('My Schedule' button > View log)."
    elif logged_off:
        res["cause"] = u"You signed out at " + hhmm(logged_off[0]) + u"."
        res["hint"] = u"Schedules only run while you are signed in. When you leave, put the PC into Hibernate (power button) or Sleep."
    elif last_down and last_down[1] == "down":
        res["cause"] = u"The PC was shut down at " + hhmm(last_down[0]) + u" (" + last_down[2] + u")."
        res["hint"] = (u"After Shut down / Restart, Windows cannot turn itself back on. "
                       u"When you leave, put the PC into Hibernate (power button) or Sleep. Check what the PC's power button does "
                       u"('PC Check' button).")
    elif last_down and last_down[1] == "sleep":
        res["cause"] = u"The PC was resting (" + last_down[2].replace(u"PC entered ", u"") + u") from " + hhmm(last_down[0]) + u" but did NOT wake at " + due.strftime("%H:%M") + u"."
        later = [r for r in rows if r[0] > due and r[1] == "up"]
        if later:
            res["cause"] += u" It woke at " + hhmm(later[0][0]) + u" (not because of the schedule)."
        res["hint"] = (u"'Allow wake timers' may be off, or the schedule was deleted. Click 'PC Check'.")
    else:
        res["cause"] = u"No Sleep / Hibernate or shutdown was found before the scheduled time."
        res["hint"] = u"The PC may have been on without the schedule running. Check 'PC Check' and 'My Schedule'."
    return res


def other_revit_running():
    """True if another Revit.exe (not this one) is running for this user."""
    try:
        from System.Diagnostics import Process
        me = Process.GetCurrentProcess().Id
        return any(p.Id != me for p in Process.GetProcessesByName("Revit"))
    except Exception:
        return False


def _check_one(s):
    if not s.get("enabled") or not storage.models(s):
        return
    now = datetime.datetime.now()
    due = storage.last_due(s, now)
    if due is None:
        return
    late = (now - due).total_seconds()
    if late < 20 * 60 or late > 3 * 86400:
        return
    if (s.get("last_run_date") or "") >= due.strftime("%Y-%m-%d"):
        return
    if s.get("missed_key") == storage.due_key(due):
        return
    if other_revit_running():
        return  # a catch-up run may be opening the files right now
    from autoopen import report
    a = analyze(due, now)
    s["missed_key"] = storage.due_key(due)
    storage.save(s)
    storage.log("Missed schedule " + storage.due_key(due) + ": " + a["cause"])
    report.write_missed(s, a)


def check_on_normal_start(delay_s=300):
    """Revit started by the person (not by the schedule): if a schedule was
    missed and not yet reported, write a report about it. Runs in the
    background, after a delay, so a late catch-up run can report it instead."""
    def work():
        try:
            time.sleep(delay_s)
            for s in storage.list_all():  # every schedule (v0.9)
                try:
                    _check_one(s)
                except Exception as ex:
                    storage.log("Missed-check error (" + str(s.get("id")) + "): " + str(ex))
        except Exception as ex:
            storage.log("Missed-check error: " + str(ex))
    t = threading.Thread(target=work)
    t.daemon = True
    t.start()
