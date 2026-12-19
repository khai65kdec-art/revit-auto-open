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

_TARGET = {"4": u"Sleep", "5": u"Hibernate", "6": u"Hibernate (Fast Startup do Shut down)"}
_BOOT = {"0": u"khởi động lạnh (sau Shut down / mất điện)",
         "1": u"khởi động nhanh (Fast Startup, sau Shut down)",
         "2": u"mở lại từ Hibernate"}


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
    """(kind, Vietnamese text) or None. kind: down / up / logoff / logon / info."""
    p, i, x = e["prov"], e["id"], e["xml"]
    if "Kernel-Power" in p and i == 42:
        ts = _data(x, "TargetState")
        return ("sleep" if ts in ("4", "5") else "down"), u"Máy vào " + _TARGET.get(ts, u"trạng thái nghỉ (" + ts + u")")
    if "Kernel-Power" in p and i == 107:
        return "up", u"Máy thức dậy từ Sleep"
    if "Power-Troubleshooter" in p and i == 1:
        src = _data(x, "WakeSourceText")
        return "up", u"Máy thức dậy" + (u" (đánh thức bởi: " + src + u")" if src else u"")
    if "Kernel-Power" in p and i == 506:
        return "sleep", u"Máy vào Modern Standby"
    if "Kernel-Power" in p and i == 507:
        return "up", u"Máy ra khỏi Modern Standby"
    if "Kernel-General" in p and i == 13:
        return "down", u"Windows tắt (Shut down / Restart)"
    if "Kernel-General" in p and i == 12:
        return "up", u"Windows khởi động"
    if "Kernel-Boot" in p and i == 27:
        return "info", u"Kiểu khởi động: " + _BOOT.get(_data(x, "BootType"), _data(x, "BootType"))
    if p == "User32" and i == 1074:
        what = _data(x, "param5") or u"shut down"
        who = _data(x, "param7")
        prog = _data(x, "param1")
        return "down", (u"Lệnh " + what + u" từ " + (prog.split("\\")[-1] if prog else u"?") +
                        (u" (" + who + u")" if who else u""))
    if "Winlogon" in p and i == 7002:
        return "logoff", u"Đăng xuất (Sign out)"
    if "Winlogon" in p and i == 7001:
        return "logon", u"Đăng nhập"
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
        res["cause"] = u"Không đọc được nhật ký Windows (" + str(ex) + u")."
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
        res["cause"] = u"Máy ĐÃ thức đúng giờ (" + hhmm(near[0][0]) + u")."
        res["hint"] = u"Lỗi nằm ở bước mở Revit/file, xem nhật ký app (nút 'Lịch của tôi' > Xem nhật ký)."
    elif logged_off:
        res["cause"] = u"Bạn đã đăng xuất (Sign out) lúc " + hhmm(logged_off[0]) + u"."
        res["hint"] = u"Lịch chỉ chạy khi bạn vẫn đăng nhập. Tối về cho máy Hibernate (nút nguồn) hoặc Sleep."
    elif last_down and last_down[1] == "down":
        res["cause"] = u"Máy đã tắt hẳn lúc " + hhmm(last_down[0]) + u" (" + last_down[2] + u")."
        res["hint"] = (u"Khi Shut down / Restart, Windows không tự bật lại được. "
                       u"Tối về cho máy Hibernate (nút nguồn) hoặc Sleep. Kiểm tra nút nguồn trên thùng máy "
                       u"(nút 'Kiểm tra máy').")
    elif last_down and last_down[1] == "sleep":
        res["cause"] = u"Máy nghỉ (" + last_down[2].replace(u"Máy vào ", u"") + u") lúc " + hhmm(last_down[0]) + u" nhưng KHÔNG tự thức lúc " + due.strftime("%H:%M") + u"."
        later = [r for r in rows if r[0] > due and r[1] == "up"]
        if later:
            res["cause"] += u" Máy thức lúc " + hhmm(later[0][0]) + u" (không phải do lịch)."
        res["hint"] = (u"Có thể 'Allow wake timers' đang tắt hoặc lịch đã bị xóa. Bấm nút 'Kiểm tra máy'.")
    else:
        res["cause"] = u"Không thấy máy Sleep / Hibernate hay tắt trước giờ hẹn."
        res["hint"] = u"Có thể máy vẫn bật nhưng lịch không chạy. Bấm 'Kiểm tra máy' và 'Lịch của tôi' để xem."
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
