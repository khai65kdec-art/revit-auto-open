# -*- coding: utf-8 -*-
"""Dialogs that come before pyRevit is loaded, or when Revit crashes.

guard.ps1 (same folder) is started by the wake task next to Revit. It presses
'Load Once' on "Security - Unsigned Add-In" and notes a Revit fatal error
(without pressing anything). This module brings those notes into the report.
Author: Nguyen Sy Khai"""
import io
import os
import datetime

from autoopen import storage

EVENTS = "guard_events.txt"
FATAL = "fatal.txt"
_FMT = "%Y-%m-%d %H:%M:%S"


def script_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "guard.ps1")


def command(nslots=1, sid=None):
    """cmd part that starts the guard (hidden) before Revit."""
    return ('start "" powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -WindowStyle Hidden '
            '-File "' + script_path() + '" -Dir "' + storage.folder() + '" -Slots ' + str(max(1, nslots)) +
            ((' -Sid ' + sid) if sid else ''))


def sweep_left_html(report_dir=None):
    """Starts guard.ps1 -SweepOnly (hidden): reports that stayed HTML because
    Revit closed before the PDF was made get a 'Revit was closed' note + PDF."""
    from System.Diagnostics import Process, ProcessStartInfo
    args = ('-NoProfile -NonInteractive -ExecutionPolicy Bypass -WindowStyle Hidden -File "%s" -Dir "%s" -SweepOnly%s'
            % (script_path(), storage.folder(), (' -ReportDir "%s"' % report_dir) if report_dir else ""))
    psi = ProcessStartInfo("powershell.exe", args)
    psi.UseShellExecute = False
    psi.CreateNoWindow = True
    return Process.Start(psi)


def _read(name):
    p = os.path.join(storage.folder(), name)
    if not os.path.isfile(p):
        return None
    with io.open(p, "r", encoding="utf-8-sig") as f:
        return f.read()


def ingest(max_age_min=60):
    """Puts the guard's notes (e.g. 'Load Once' pressed) into the report that
    has just begun, then removes them. Returns how many were added."""
    from autoopen import report
    text = _read(EVENTS)
    if not text:
        return 0
    try:
        os.remove(os.path.join(storage.folder(), EVENTS))
    except Exception:
        pass
    n = 0
    now = datetime.datetime.now()
    for line in text.splitlines():
        parts = line.split(u"\t")
        if len(parts) < 5:
            continue
        try:
            when = datetime.datetime.strptime(parts[0], _FMT)
        except Exception:
            continue
        if (now - when).total_seconds() > max_age_min * 60:
            continue
        action = report.AUTO if parts[3] == "auto" else report.LEFT
        report.add(parts[1], parts[2], action, parts[4] or None, when=when)
        n += 1
    return n


def report_fatal():
    """Next Revit start after a crash while opening: write a report about it.
    Returns the PDF/HTML path or None."""
    text = _read(FATAL)
    if text is None:
        return None
    try:
        os.remove(os.path.join(storage.folder(), FATAL))
    except Exception:
        pass
    from autoopen import report
    lines = text.splitlines()
    try:
        when = datetime.datetime.strptime(lines[0].strip(), _FMT)
    except Exception:
        when = datetime.datetime.now()
    sid = None
    rest = lines[1:]
    if rest and rest[0].startswith(u"sid="):
        sid = rest[0][4:].strip() or None
        rest = rest[1:]
    msg = u"\n".join(l for l in rest if l.strip()) or u"Revit has experienced a fatal error and cannot continue."
    s = (storage.load(sid) if sid else None) or {}
    try:
        due = storage.last_due(s, when) if s else None
        if due is not None:
            s["missed_key"] = storage.due_key(due)  # not a "PC did not wake" case
            storage.save(s)
    except Exception:
        pass
    storage.log("Report about the Revit fatal error at " + when.strftime(_FMT) + ".")
    report.begin(s, False, storage.models(s) if s else [])
    report.add(u"Revit", msg, report.LEFT, None, when=when)
    report.finish(False, u"", u"Revit had a fatal error at " + when.strftime("%H:%M %d/%m") +
                  u" while auto-opening files, so they did not finish opening. The app pressed nothing: you choose whether to save "
                  u"the recovery files. Please open the files again by hand.")
    return True
