# -*- coding: utf-8 -*-
"""Schedule (JSON) and log file, one set per Revit version, in
%APPDATA%\\RevitAutoOpen-pyRevit\\<version>\\ (no admin needed)."""
import os
import json
import datetime

from System import Environment
from System.IO import File, FileInfo
from System.Text import Encoding

# Kinds of model location
SERVER = "server"    # RSN://server/folder/model.rvt (workshared)
CENTRAL = "central"  # \\share\folder\model.rvt (workshared, file-based)
CLOUD = "cloud"      # ACC / BIM 360
FILE = "file"        # normal, non-workshared .rvt

_DAYS = [u"Sun", u"Mon", u"Tue", u"Wed", u"Thu", u"Fri", u"Sat"]  # 0 = Sunday

_version = None


def revit_version():
    global _version
    if _version is None:
        try:
            from pyrevit import HOST_APP
            _version = str(HOST_APP.version)
        except Exception:
            _version = "unknown"
    return _version


def folder():
    d = os.path.join(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData),
                     "RevitAutoOpen-pyRevit", revit_version())
    if not os.path.isdir(d):
        os.makedirs(d)
    return d


def schedule_path():
    return os.path.join(folder(), "schedule.json")


def log_path():
    return os.path.join(folder(), "log.txt")


def log(msg):
    """Never lets logging break Revit."""
    try:
        p = log_path()
        if File.Exists(p) and FileInfo(p).Length > 1000000:
            File.Delete(p)
        line = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "  " + msg + "\r\n"
        File.AppendAllText(p, line, Encoding.UTF8)
    except Exception:
        pass


def default_schedule():
    return {
        "enabled": True,
        "kind": None,
        "display_name": None,
        "path": None,          # RSN path, UNC path or local path
        "region": None,        # cloud only
        "project_guid": None,  # cloud only
        "model_guid": None,    # cloud only
        "hour": 7,
        "minute": 0,
        "repeat": False,       # False = only once (default), True = every week on days
        "days": [1, 2, 3, 4, 5],
        "once_date": None,     # yyyy-mm-dd
        "reuse_local": True,   # workshared: reopen existing local + Reload Latest
        "local_folder": None,
        "revit_exe": None,
        "last_run_date": None,
        "models": [],          # up to MAX_MODELS files, opened in this order
        "instances": 1,        # 1 = one Revit opens the files one after another; 2-4 = Revit side by side
        "missed_key": None,    # due time already reported as missed
    }


MAX_MODELS = 4
MODEL_KEYS = ("kind", "display_name", "path", "region", "project_guid", "model_guid")


def model_key(m):
    return (m.get("kind") or "") + "|" + (m.get("path") or m.get("model_guid") or "")


def models(s):
    """Files of the schedule (older schedules had a single file at top level)."""
    m = [x for x in (s.get("models") or []) if x.get("kind")]
    if not m and s.get("kind"):
        m = [dict((k, s.get(k)) for k in MODEL_KEYS)]
    return m[:MAX_MODELS]


def instances(s):
    """One Revit per file, always (15/12/2026: opening a 2nd file in the same
    Revit made Revit crash, also after a 30 s pause). The saved 'instances'
    value is no longer used."""
    n = len(models(s))
    return max(1, min(n, MAX_MODELS)) if n else 1


def models_for_slot(s, slot, nslots):
    """Files that Revit number `slot` (1-based) of `nslots` opens: 1,3 / 2,4 ..."""
    return [m for i, m in enumerate(models(s)) if i % max(1, nslots) == slot - 1]


def names_text(s, sep=u", "):
    return sep.join((m.get("display_name") or u"?") for m in models(s)) or u"?"


def last_due(s, now=None):
    """Most recent planned run time that is not in the future (or None)."""
    now = now or datetime.datetime.now()
    if not s.get("repeat"):
        at = once_at(s) if s.get("once_date") else None
        return at if at is not None and at <= now else None
    days = s.get("days") or []
    for back in range(0, 8):
        d = now.date() - datetime.timedelta(days=back)
        if (d.weekday() + 1) % 7 in days:  # 0 = Sunday
            at = datetime.datetime(d.year, d.month, d.day, s["hour"], s["minute"])
            if at <= now:
                return at
    return None


def due_key(at):
    return at.strftime("%Y-%m-%d %H:%M") if at else None


# ---- several schedules (v0.9) ----
# Each schedule is its own file schedules\<id>.json with its own Windows tasks.
# A Revit started by a schedule knows its id (from the flag) and calls use(id);
# load() / save() then work on that schedule. schedule.json is the old single
# schedule (before v0.9); migrate() moves it into schedules\.
_cur = {"id": None}


def use(sid):
    _cur["id"] = sid or None


def current_id():
    return _cur["id"]


def schedules_folder():
    d = os.path.join(folder(), "schedules")
    if not os.path.isdir(d):
        os.makedirs(d)
    return d


def new_id():
    """Short, unique, readable: 1214-193512 (month day - time)."""
    import time
    sid = datetime.datetime.now().strftime("%m%d-%H%M%S")
    while os.path.isfile(os.path.join(schedules_folder(), sid + ".json")):
        time.sleep(1)
        sid = datetime.datetime.now().strftime("%m%d-%H%M%S")
    return sid


def _path_for(sid):
    if sid:
        return os.path.join(schedules_folder(), sid + ".json")
    p = schedule_path()
    if not os.path.isfile(p):
        # old schedule already moved: an old task (no id) still finds it
        m = os.path.join(folder(), "migrated_id.txt")
        if os.path.isfile(m):
            with open(m, "r") as f:
                old = f.read().strip()
            if old:
                return os.path.join(schedules_folder(), old + ".json")
    return p


def _read(p):
    if not os.path.isfile(p):
        return None
    try:
        with open(p, "r") as f:
            data = json.load(f)
        s = default_schedule()
        s.update(data)
        if not s.get("days"):
            s["days"] = [1, 2, 3, 4, 5]
        return s
    except Exception as ex:
        log("Could not read schedule " + p + ": " + str(ex))
        return None


def load(sid=None):
    sid = sid or _cur["id"]
    p = _path_for(sid)
    s = _read(p)
    if s is not None and p.startswith(schedules_folder()):
        s["id"] = os.path.basename(p)[:-5]
    return s


def save(s):
    m = models(s)
    s["models"] = m
    if m:  # keep the old single-file fields = first file (older code, reports)
        for k in MODEL_KEYS:
            s[k] = m[0].get(k)
    sid = s.get("id") or _cur["id"]
    p = os.path.join(schedules_folder(), sid + ".json") if sid else _path_for(None)
    with open(p, "w") as f:
        json.dump(s, f, indent=2)


def delete(sid):
    p = os.path.join(schedules_folder(), sid + ".json")
    if os.path.isfile(p):
        os.remove(p)


def list_all():
    """Every saved schedule, soonest first (finished ones last)."""
    out = []
    d = schedules_folder()
    for f in os.listdir(d):
        if f.lower().endswith(".json"):
            s = _read(os.path.join(d, f))
            if s is not None:
                s["id"] = f[:-5]
                out.append(s)
    out.sort(key=sort_key)
    return out


def next_due(s, now=None):
    """Next planned run (datetime) or None if a one-off is past / turned off."""
    now = now or datetime.datetime.now()
    if not s.get("enabled"):
        return None
    if not s.get("repeat"):
        at = once_at(s)
        return at if at > now else None
    for ahead in range(0, 8):
        d = now.date() + datetime.timedelta(days=ahead)
        if (d.weekday() + 1) % 7 in (s.get("days") or []):
            at = datetime.datetime(d.year, d.month, d.day, s["hour"], s["minute"])
            if at > now:
                return at
    return None


def sort_key(s):
    n = next_due(s)
    return (0, n) if n else (1, datetime.datetime.max)


def is_active(s):
    return next_due(s) is not None


def is_shown(s, now=None):
    """Shown in 'My Schedule' (16/12/2026): weekly ones, and one-offs whose
    time has not passed yet. Passed one-offs stay hidden in the background
    one more day for the catch-up, then prune() removes them."""
    if s.get("test_only"):
        return False
    if s.get("repeat"):
        return True
    return once_at(s) > (now or datetime.datetime.now())


def prune(days=1):
    """Removes one-off schedules (file + Windows tasks) a day after their time
    (kept that long for the catch-up). Returns their ids."""
    gone = []
    limit = datetime.datetime.now() - datetime.timedelta(days=days)
    for s in list_all():
        if s.get("test_only"):
            try:
                made = datetime.datetime.fromtimestamp(
                    os.path.getmtime(os.path.join(schedules_folder(), s["id"] + ".json")))
            except Exception:
                made = datetime.datetime.now()
            if made < datetime.datetime.now() - datetime.timedelta(days=1):
                delete(s["id"])
                gone.append(s["id"])
            continue
        if not s.get("repeat") and s.get("once_date") and once_at(s) < limit:
            try:
                from autoopen import waketask
                waketask.delete(s["id"])  # its Windows tasks too
            except Exception:
                pass
            delete(s["id"])
            gone.append(s["id"])
    return gone


def next_default_date(hour, minute):
    """Today if that time is still ahead, otherwise tomorrow."""
    now = datetime.datetime.now()
    t = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    return now.date() if t > now else now.date() + datetime.timedelta(days=1)


def once_at(s):
    """Date + time of a one-off run (datetime)."""
    try:
        d = datetime.datetime.strptime(s.get("once_date") or "", "%Y-%m-%d").date()
    except ValueError:
        d = next_default_date(s["hour"], s["minute"])
    return datetime.datetime(d.year, d.month, d.day, s["hour"], s["minute"])


def when_text(s):
    """'06:45 on 09/12/2026 (one time)' or '06:45 (Mon, Tue, Wed)'."""
    t = "%02d:%02d" % (s["hour"], s["minute"])
    if not s.get("repeat"):
        return t + u" on " + once_at(s).strftime("%d/%m/%Y") + u" (one time)"
    days = sorted(s["days"], key=lambda d: 7 if d == 0 else d)
    return t + u" (" + u", ".join(_DAYS[d] for d in days) + u")"
