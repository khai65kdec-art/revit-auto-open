# -*- coding: utf-8 -*-
"""Files open in every running Revit of this version.

Each Revit writes the project files it has open to
%APPDATA%\\RevitAutoOpen-pyRevit\\<version>\\open\\<pid>.json
when it starts and whenever a file is opened, closed or saved as.
The schedule window reads all of them, ignoring Revit windows that are
no longer running (PID gone, or reused by another program).
Author: Nguyen Sy Khai (ARC)"""
import os
import json
import datetime
import traceback

from autoopen import storage

_KEEP = "RevitAutoOpen.docwatch"


def _dir():
    d = os.path.join(storage.folder(), "open")
    if not os.path.isdir(d):
        os.makedirs(d)
    return d


def _me():
    from System.Diagnostics import Process
    p = Process.GetCurrentProcess()
    return p.Id, p.StartTime.ToUniversalTime().Ticks


def _own_entries(app):
    from autoopen import model
    return model.open_project_entries(app)


def publish(app):
    """Writes this Revit's open project files. Never raises."""
    try:
        pid, ticks = _me()
        data = {"pid": pid, "start_ticks": str(ticks),
                "updated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "models": _own_entries(app)}
        path = os.path.join(_dir(), "%d.json" % pid)
        tmp = path + ".tmp"
        with open(tmp, "w") as f:
            json.dump(data, f, indent=2)
        if os.path.isfile(path):
            os.remove(path)
        os.rename(tmp, path)
    except Exception:
        storage.log("Publishing open files failed:\n" + traceback.format_exc())


def _alive(pid, ticks):
    """True if process pid is still the same running Revit."""
    try:
        from System.Diagnostics import Process
        p = Process.GetProcessById(int(pid))
        if p.HasExited or p.ProcessName.lower() != "revit":
            return False
        return str(p.StartTime.ToUniversalTime().Ticks) == str(ticks)
    except Exception:
        return False


def collect(app):
    """Project files open in this Revit first, then in the other Revit
    windows of the same version. No duplicates."""
    out = list(_own_entries(app))
    keys = set(storage.model_key(m) for m in out)
    try:
        my_pid = _me()[0]
        d = _dir()
        for name in sorted(os.listdir(d)):
            path = os.path.join(d, name)
            if not name.endswith(".json"):
                if name.endswith(".tmp"):
                    _remove_old(path)
                continue
            try:
                with open(path, "r") as f:
                    data = json.load(f)
            except Exception:
                _remove_old(path)
                continue
            if data.get("pid") == my_pid:
                continue
            if not _alive(data.get("pid"), data.get("start_ticks")):
                try:
                    os.remove(path)  # that Revit is closed
                except Exception:
                    pass
                continue
            for m in data.get("models") or []:
                m = dict((k, m.get(k)) for k in storage.MODEL_KEYS)
                if m.get("kind") and storage.model_key(m) not in keys:
                    keys.add(storage.model_key(m))
                    out.append(m)
    except Exception:
        storage.log("Reading other Revit windows failed:\n" + traceback.format_exc())
    return out


def _remove_old(path, minutes=10):
    try:
        import time
        if time.time() - os.path.getmtime(path) > minutes * 60:
            os.remove(path)
    except Exception:
        pass


def watch(app):
    """Keeps this Revit's list up to date. Safe to call again after a
    pyRevit Reload (the old handlers are removed first)."""
    from System import AppDomain, EventHandler
    from Autodesk.Revit.DB.Events import (DocumentOpenedEventArgs, DocumentClosedEventArgs,
                                          DocumentSavedAsEventArgs)

    old = AppDomain.CurrentDomain.GetData(_KEEP)
    if old is not None:
        try:
            app.DocumentOpened -= old[0]
            app.DocumentClosed -= old[1]
            app.DocumentSavedAs -= old[2]
        except Exception:
            storage.log("Removing old open-file watchers failed:\n" + traceback.format_exc())

    def changed(sender, args):
        publish(app)

    handlers = [EventHandler[DocumentOpenedEventArgs](changed),
                EventHandler[DocumentClosedEventArgs](changed),
                EventHandler[DocumentSavedAsEventArgs](changed)]
    app.DocumentOpened += handlers[0]
    app.DocumentClosed += handlers[1]
    app.DocumentSavedAs += handlers[2]
    AppDomain.CurrentDomain.SetData(_KEEP, handlers)
    publish(app)
