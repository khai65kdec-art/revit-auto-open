# -*- coding: utf-8 -*-
"""Runs once, right after Revit has started from the wake task.
Opens the saved model. It never edits, syncs, or borrows anything."""
import os
import datetime
import time

from System import Guid, Environment

from Autodesk.Revit.DB import (OpenOptions, WorksetConfiguration, WorksetConfigurationOption,
                               ModelPathUtils, WorksharingUtils, ReloadLatestOptions)
from Autodesk.Revit.UI import IExternalEventHandler, TaskDialogResult
from Autodesk.Revit.UI.Events import TaskDialogShowingEventArgs, MessageBoxShowingEventArgs

from autoopen import storage, keepawake, popups, report


# Pop-ups answered with Cancel, matched by text in the message.
# "Geometry in the file ... has extents greater than 20 miles" -> Cancel (skip that import).
CANCEL_TEXTS = ["greater than 20 miles"]
# Pop-ups answered with Close, e.g. "Communication Error - You do not have sufficient privileges".
# "Elements Lost on Import - Some elements were lost during import" (approved 11/12/2026).
CLOSE_TEXTS = ["sufficient privileges", "elements were lost during import"]
# Pop-ups answered with OK (approved 11/12/2026):
# "One or more hatch regions were found in the imported file with unconnected boundaries".
OK_TEXTS = ["hatch regions were found in the imported file with unconnected boundaries"]


def choose(msg, dialog_id=""):
    """Approved answer for a pop-up: (result, button text) or None (leave it)."""
    low = (msg or "").lower()
    if any(k in low for k in CANCEL_TEXTS):
        return TaskDialogResult.Cancel, "Cancel"
    if dialog_id == "TaskDialog_Unresolved_References":
        return TaskDialogResult.CommandLink2, "Ignore and continue opening the project"
    # "Saved Changes Not Synchronized" (cloud model) -> Discard, approved 15/12/2026.
    if dialog_id == "TaskDialog_Unsubmitted_Changes" or "made changes that have not been synchronized" in low:
        return TaskDialogResult.CommandLink2, "Discard my changes and open the latest version of the model"
    if any(k in low for k in CLOSE_TEXTS):
        return TaskDialogResult.Close, "Close"
    if any(k in low for k in OK_TEXTS):
        return TaskDialogResult.Ok, "OK"
    return None


def _message(e):
    try:
        return e.Message or ""
    except Exception:
        return ""


def _press(e, result, button, title, msg):
    ok = False
    try:
        ok = e.OverrideResult(int(result))
    except Exception:
        pass
    if ok:
        storage.log("  -> answered: " + button + ".")
        report.add(title, msg, report.AUTO, button)
    else:
        storage.log("  -> could not answer " + button + ", left for the user.")
        report.add(title, msg, report.LEFT, None)
    return ok


def _on_dialog(sender, e):
    """Nobody is at the PC, so a pop-up would stop the opening. Every pop-up is
    logged and put in the report; only the approved ones are answered."""
    try:
        msg = _message(e)
        title = str(e.DialogId)
        storage.log("Pop-up: " + title + " | " + msg[:150].replace("\n", " "))
        did = e.DialogId if isinstance(e, TaskDialogShowingEventArgs) else ""
        pick = choose(msg, did)
        if pick is not None:
            _press(e, pick[0], pick[1], title, msg)
        else:
            # Not on the approved list: leave it for the person, just note it.
            storage.log("  -> not answered (not on the approved list).")
            report.add(title, msg, report.LEFT, None)
    except Exception as ex:
        storage.log("Pop-up handler error: " + str(ex))


def _elapsed(t0):
    s = int(time.time() - t0)
    return "%02d:%02d:%02d" % (s // 3600, s % 3600 // 60, s % 60)


def _open_workshared(uiapp, s, opts):
    central = ModelPathUtils.ConvertUserVisiblePathToModelPath(s["path"])
    folder = s.get("local_folder") or Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments)
    if not os.path.isdir(folder):
        os.makedirs(folder)

    # Same naming as Revit itself: <Model>_<Autodesk user name>.rvt
    model_name = os.path.splitext(os.path.basename(s["path"].replace("/", "\\").split("\\")[-1]))[0]
    local_file = os.path.join(folder, model_name + "_" + uiapp.Application.Username + ".rvt")
    local_path = ModelPathUtils.ConvertUserVisiblePathToModelPath(local_file)

    if s.get("reuse_local", True) and os.path.isfile(local_file):
        storage.log("Reusing local copy: " + local_file)
        uidoc = uiapp.OpenAndActivateDocument(local_path, opts, False)
        storage.log("Local opened, now Reload Latest...")
        uidoc.Document.ReloadLatest(ReloadLatestOptions())
        return

    if os.path.isfile(local_file):
        # Never delete someone's local file: move it to a backup folder first.
        backup_dir = os.path.join(folder, "RevitAutoOpen_backup")
        if not os.path.isdir(backup_dir):
            os.makedirs(backup_dir)
        backup = os.path.join(backup_dir, model_name + "_" + datetime.datetime.now().strftime("%Y%m%d_%H%M") + ".rvt")
        os.rename(local_file, backup)
        storage.log("Old local moved to " + backup)

    storage.log("Creating new local: " + local_file)
    WorksharingUtils.CreateNewLocal(central, local_path)
    uiapp.OpenAndActivateDocument(local_path, opts, False)


def _open_one(uiapp, s, m, opts):
    d = dict(s)
    d.update(m)  # file fields of this model + shared settings (local folder ...)
    kind = d.get("kind")
    if kind == storage.CLOUD:
        cloud = ModelPathUtils.ConvertCloudGUIDsToCloudPath(
            d["region"], Guid(d["project_guid"]), Guid(d["model_guid"]))
        uiapp.OpenAndActivateDocument(cloud, opts, False)
    elif kind in (storage.SERVER, storage.CENTRAL):
        _open_workshared(uiapp, d, opts)
    else:
        uiapp.OpenAndActivateDocument(ModelPathUtils.ConvertUserVisiblePathToModelPath(d["path"]), opts, False)


def open_options():
    """Open ALL worksets. ('Last viewed' opened ACC models with worksets missing, 10/12/2026.)"""
    opts = OpenOptions()
    opts.SetOpenWorksetsConfiguration(WorksetConfiguration(WorksetConfigurationOption.OpenAllWorksets))
    return opts


# Pause between two files in the same Revit (approved 15/12/2026): on 15/12 Revit
# crashed when the 2nd cloud model was opened 1 s after the 1st one finished.
# Revit is left idle during the pause (the next file is opened by a new request).
PAUSE_BETWEEN_FILES = 30


def _start(uiapp, h):
    s = storage.load()
    if s is None:
        storage.log("No schedule found, nothing to open.")
        keepawake.stop()
        return None
    mine = storage.models_for_slot(s, h.slot, h.nslots)
    if not report.active():
        report.begin(s, h.is_test, mine, (h.slot, h.nslots))
    storage.log("Auto-open started" + (" (test run)" if h.is_test else "") +
                (" Revit %d/%d" % (h.slot, h.nslots) if h.nslots > 1 else "") + ": " +
                ", ".join((m.get("display_name") or "?") for m in mine))
    uiapp.DialogBoxShowing += _on_dialog
    try:
        from autoopen import failures
        failures.start(uiapp.Application)  # approved Revit errors (invalid dimension references)
    except Exception as ex:
        storage.log("Failure handler not started: " + str(ex))
    return {"s": s, "mine": mine, "i": 0, "ok": True, "t0": time.time(), "opts": open_options()}


def _open_next(uiapp, st):
    m = st["mine"][st["i"]]
    name = m.get("display_name") or "?"
    t1 = time.time()
    report.set_current(name)
    storage.log("Opening " + name + " [" + (m.get("kind") or "") + "] " + (m.get("path") or ""))
    try:
        _open_one(uiapp, st["s"], m, st["opts"])
        storage.log("  " + name + " opened OK in " + _elapsed(t1) + ".")
        report.model_done(name, True, _elapsed(t1))
    except Exception as ex:
        st["ok"] = False
        err = type(ex).__name__ + ": " + str(ex)
        storage.log("  " + name + " FAILED after " + _elapsed(t1) + ": " + err)
        report.model_done(name, False, _elapsed(t1), err)
    report.set_current(None)
    st["i"] += 1


def _finish(uiapp, st, is_test, error=None):
    try:
        if error is None:
            ok_all = st["ok"]
            storage.log("All done in " + _elapsed(st["t0"]) + (" (all OK)." if ok_all else " (some failed)."))
            report.finish(ok_all, _elapsed(st["t0"]))
            if not is_test:
                s = storage.load() or st["s"]  # another Revit may have saved it meanwhile
                s["last_run_date"] = datetime.date.today().strftime("%Y-%m-%d")
                if not s.get("repeat") and s.get("enabled"):
                    s["enabled"] = False  # one-off: done
                    storage.log("One-off schedule finished and turned off.")
                storage.save(s)
        else:
            storage.log("FAILED after " + _elapsed(st["t0"]) + ": " + error)
            report.finish(False, _elapsed(st["t0"]), error)
    finally:
        try:
            uiapp.DialogBoxShowing -= _on_dialog
        except Exception:
            pass
        try:
            from autoopen import failures
            failures.stop()
        except Exception:
            pass
        keepawake.release_when_user_returns()
        popups.stop_after(10)


def _raise_later(event, seconds):
    """Asks Revit for the next step after `seconds`, without keeping Revit busy."""
    import threading

    def go():
        try:
            event.Raise()
        except Exception as ex:
            storage.log("Could not ask for the next file: " + str(ex))
    tm = threading.Timer(seconds, go)
    tm.daemon = True
    tm.start()


def open_step(uiapp, h):
    """One file per call. With more files left, Revit gets PAUSE_BETWEEN_FILES
    seconds of idle time, then the next call opens the next file."""
    st = h.state
    try:
        if st is None:
            st = h.state = _start(uiapp, h)
            if st is None:
                return
        if st["i"] < len(st["mine"]):
            _open_next(uiapp, st)
        if st["i"] < len(st["mine"]) and h.event is not None:
            storage.log("  waiting %d s (Revit settles) before the next file." % h.pause)
            _raise_later(h.event, h.pause)
            return
        if st["i"] < len(st["mine"]):  # no event (direct call): go on now
            return open_step(uiapp, h)
        h.state = None
        _finish(uiapp, st, h.is_test)
    except Exception as ex:
        h.state = None
        err = type(ex).__name__ + ": " + str(ex)
        if st is None:
            storage.log("Auto-open could not start: " + err)
            keepawake.stop()
            return
        _finish(uiapp, st, h.is_test, err)


def open_scheduled_models(uiapp, is_test, slot=1, nslots=1):
    """All files at once, no pause (kept for direct calls)."""
    open_step(uiapp, OpenHandler(is_test, slot, nslots))


class OpenHandler(IExternalEventHandler):
    """Revit runs this when it is idle and ready (valid API context)."""

    def __init__(self, is_test, slot=1, nslots=1, pause=PAUSE_BETWEEN_FILES):
        self.is_test = is_test
        self.slot = slot
        self.nslots = nslots
        self.pause = pause
        self.event = None  # set by startup.py after ExternalEvent.Create
        self.state = None

    def Execute(self, uiapp):
        open_step(uiapp, self)

    def GetName(self):
        return "RevitAutoOpen"