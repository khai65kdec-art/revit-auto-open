# -*- coding: utf-8 -*-
"""End of day (v0.10): Sync with Central every chosen file, then close Revit
and let the PC Sleep (or Shut down) after a 60-second countdown with Cancel.

Inside Revit: sync (relinquish all, save local), report, then ask Revit to exit.
Outside Revit: rest.ps1 waits until this Revit has closed, shows the countdown,
then sleeps the PC. If any sync fails nothing else happens (Revit stays open).
Author: Nguyen Sy Khai"""
import os
import time
import traceback

from autoopen import storage, report

SLEEP = "Sleep"
HIBERNATE = "Hibernate"  # 15/12/2026: the user's PC uses Hibernate (power button)
SHUTDOWN = "Shutdown"


def candidates(app):
    """Open project files of this Revit: list of dicts
    {doc, name, workshared, cloud, modified}."""
    out = []
    for d in app.Documents:
        try:
            if d.IsLinked or d.IsFamilyDocument:
                continue
            out.append({"doc": d, "name": d.Title, "workshared": bool(d.IsWorkshared),
                        "cloud": bool(getattr(d, "IsModelInCloud", False)), "modified": bool(d.IsModified)})
        except Exception:
            pass
    return out


def _elapsed(t0):
    s = int(time.time() - t0)
    return "%02d:%02d:%02d" % (s // 3600, s % 3600 // 60, s % 60)


def _sync_one(doc):
    from Autodesk.Revit.DB import (TransactWithCentralOptions, SynchronizeWithCentralOptions,
                                   RelinquishOptions)
    opts = SynchronizeWithCentralOptions()
    opts.SetRelinquishOptions(RelinquishOptions(True))  # give back all worksets / elements
    opts.SaveLocalBefore = True
    opts.SaveLocalAfter = True
    opts.Comment = "Revit Auto Open - End-of-day sync"
    doc.SynchronizeWithCentral(TransactWithCentralOptions(), opts)


def save_local(doc):
    """After a failed sync: keep the work by saving the local copy. True or error text."""
    try:
        if doc.IsModified:
            doc.Save()
        storage.log("    local copy saved.")
        return True
    except Exception as ex:
        storage.log("    local copy NOT saved: " + str(ex))
        return type(ex).__name__ + ": " + str(ex)


def run(uiapp, items):
    """items: entries from candidates() the person chose. Workshared files are
    synced, others saved. A failed file gets its local copy saved and the rest
    still go on. Returns (all ok, error text)."""
    from autoopen import opener, failures, popups
    names = [it["name"] for it in items]
    report.begin_sync(names)
    storage.log("End of day: sync " + ", ".join(names))
    uiapp.DialogBoxShowing += opener._on_dialog  # same approved dialog answers as when opening
    try:
        failures.start(uiapp.Application)
    except Exception:
        pass
    popups.start(minutes=120)
    t0 = time.time()
    errors = []
    try:
        for it in items:
            t1 = time.time()
            report.set_current(it["name"])
            try:
                if it["workshared"]:
                    storage.log("  Sync with Central: " + it["name"])
                    _sync_one(it["doc"])
                else:
                    storage.log("  Save: " + it["name"])
                    it["doc"].Save()
                storage.log("  " + it["name"] + " OK in " + _elapsed(t1) + ".")
                report.model_done(it["name"], True, _elapsed(t1),
                                  done_text=u"Synced, worksets relinquished, local saved" if it["workshared"] else u"Saved")
            except Exception as ex:
                err = type(ex).__name__ + ": " + str(ex)
                storage.log("  " + it["name"] + " FAILED after " + _elapsed(t1) + ": " + err)
                saved = save_local(it["doc"])
                err += u" — " + (u"local copy saved" if saved is True else u"local copy could NOT be saved: " + saved)
                report.model_done(it["name"], False, _elapsed(t1), err)
                errors.append(it["name"] + u": " + err)
        report.set_current(None)
        if errors:
            storage.log("End of day: %d file(s) failed; Revit stays open, the PC will Sleep." % len(errors))
            report.finish(False, _elapsed(t0), u"Some files failed to sync: the app saved their local copies and left Revit open. "
                                              u"The PC rests after a 60-second countdown. Sync the failed files again next time.",
                          wait_pdf=True)
            return False, u"\n".join(errors)
        storage.log("End of day: all synced in " + _elapsed(t0) + ".")
        report.finish(True, _elapsed(t0), wait_pdf=True)  # PDF ready before Revit closes
        return True, None
    finally:
        try:
            uiapp.DialogBoxShowing -= opener._on_dialog
        except Exception:
            pass
        try:
            failures.stop()
        except Exception:
            pass
        popups.stop()


# ---- 24/12/2026: close Revit without a sync ----

def save_only(app):
    """Keeps the work of every open file on this PC, sends nothing to central.
    Stops at the first file that cannot be saved. Returns (ok, error text)."""
    for d in list(app.Documents):
        try:
            if d.IsLinked or not d.IsModified:
                continue
            storage.log("  Save (no sync): " + d.Title)
            d.Save()
        except Exception as ex:
            err = d.Title + u": " + str(ex)
            storage.log("  NOT saved: " + err)
            return False, err
    storage.log("End of day: files saved on this PC, NOT synced.")
    return True, None


def unsynced_cloud_schedules(items):
    """Active schedules that would open one of these cloud models. The opening
    chooses 'Discard' for unsynced cloud changes, so they would be lost."""
    from autoopen import model
    keys = set()
    for it in items:
        if it["cloud"] and it["workshared"]:
            e, _ = model.entry(it["doc"])
            if e:
                keys.add(storage.model_key(e))
    return [s for s in storage.list_all() if storage.is_active(s) and not s.get("test_only") and
            any(storage.model_key(m) in keys for m in storage.models(s))]


def close_saved_files(uiapp):
    """Closes every (already saved) file without a dialog. Revit cannot close
    the active file through its API, so an empty file is made active first.
    Closing them with File > Exit instead would ask 'Synchronize with Central?'."""
    from System.IO import Path
    from Autodesk.Revit.DB import SaveAsOptions, UnitSystem
    app = uiapp.Application
    docs = [d for d in app.Documents if not d.IsLinked]
    path = os.path.join(Path.GetTempPath(), "RevitAutoOpen_closing.rvt")
    opts = SaveAsOptions()
    opts.OverwriteExistingFile = True
    blank = app.NewProjectDocument(UnitSystem.Metric)
    blank.SaveAs(path, opts)
    blank.Close(False)
    uiapp.OpenAndActivateDocument(path)
    for d in docs:
        name = d.Title
        if d.IsModified:  # changed after the save: leave it to Revit's own question
            storage.log("  Left open (has new changes): " + name)
            continue
        d.Close(False)
        storage.log("  Closed without sync: " + name)


def rest_script():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "rest.ps1")


def launch_rest(mode=HIBERNATE, seconds=60, dry_run=False, failed=False, no_sync=False):
    """Starts rest.ps1 (outside Revit): waits for this Revit to close, counts
    down with a Cancel button, then sleeps / shuts down the PC.
    failed=True: sync had errors, Revit stays open, so no waiting and always
    Sleep (never Shut down); after waking the report is shown."""
    from System.Diagnostics import Process, ProcessStartInfo
    if failed and mode == SHUTDOWN:
        mode = HIBERNATE  # Revit stays open: never Shut down, Hibernate keeps it
    pdf = report.latest_pdf() or ""
    args = ('-NoProfile -NonInteractive -ExecutionPolicy Bypass -WindowStyle Hidden -File "%s" -Dir "%s" '
            '-RevitPid %d -Mode %s -Seconds %d -Report "%s" -CloseApps%s%s%s' % (
                rest_script(), storage.folder(), 0 if failed else Process.GetCurrentProcess().Id, mode, seconds,
                pdf, " -SyncFailed" if failed else "", " -NoSync" if no_sync else "", " -DryRun" if dry_run else ""))
    psi = ProcessStartInfo("powershell.exe", args)
    psi.UseShellExecute = False
    psi.CreateNoWindow = True
    Process.Start(psi)
    storage.log("End of day: %s, then %s%s." % ("Revit stays open (sync failed)" if failed else "waiting for Revit to close",
                                                 mode, " (test, no real sleep)" if dry_run else ""))


T3LAB_KEY = "_t3lab_mcp_server_singleton"


def stop_t3lab():
    """Stops the T3Lab MCP server of this Revit before it closes (approved
    16/12/2026): T3Lab answering a request while Revit shuts down crashed
    Revit (11:23 16/12). Never raises; returns what was done (for the log)."""
    import sys
    from System import AppDomain
    done = []
    seen = set()
    cands = [getattr(sys, T3LAB_KEY, None)]
    for suffix in (".ipy2", ".ipy3", ".cpy"):
        try:
            cands.append(AppDomain.CurrentDomain.GetData(T3LAB_KEY + suffix))
        except Exception:
            pass
    for inst in cands:
        if inst is None or id(inst) in seen:
            continue
        seen.add(id(inst))
        try:
            stop = getattr(inst, "stop_server", None)
            if not callable(stop):
                continue
            done.append("stopped" if stop() else "was not running")
        except Exception as ex:
            done.append("stop failed: %s" % ex)
    return ", ".join(done) or "not found"


def exit_revit(uiapp):
    """Same as File > Exit, after this command ends (no unsaved files left)."""
    try:
        storage.log("End of day: T3Lab MCP " + stop_t3lab() + ".")
    except Exception:
        pass
    from Autodesk.Revit.UI import RevitCommandId, PostableCommand
    uiapp.PostCommand(RevitCommandId.LookupPostableCommandId(PostableCommand.ExitRevit))


# ---- 16/12/2026 (approved): Sync & Sleep also books the morning opening ----

def parse_time(text):
    """'7:30', '07.30', '730', '7h30', '7' -> (7, 30) or None."""
    import re
    t = (text or u"").strip().lower().replace(u"h", u":").replace(u".", u":").rstrip(u":")
    m = re.match(r"^(\d{1,2})(?::(\d{1,2}))?$", t) or re.match(r"^(\d{1,2})(\d{2})$", t)
    if not m:
        return None
    h, mi = int(m.group(1)), int(m.group(2) or 0)
    return (h, mi) if 0 <= h <= 23 and 0 <= mi <= 59 else None


def last_time():
    """Time of the newest saved schedule (or 07:30)."""
    saved = storage.list_all()
    if saved:
        last = max(saved, key=lambda x: x["id"])
        return int(last.get("hour", 7)), int(last.get("minute", 30))
    return 7, 30


def morning_schedule(items, hour, minute, revit_exe, local_folder=None, date=None):
    """New one-off schedule (next hour:minute) that reopens the chosen files,
    one Revit per file (max 4). Returns (schedule, skipped names)."""
    import datetime
    from autoopen import model, waketask
    models, skipped = [], []
    for it in items:
        try:
            e, problem = model.entry(it["doc"])
        except Exception as ex:
            e, problem = None, str(ex)
        if e is None:
            skipped.append(it["name"])
        elif e not in models:
            models.append(e)
    if len(models) > storage.MAX_MODELS:
        skipped += [m.get("display_name") or u"?" for m in models[storage.MAX_MODELS:]]
        models = models[:storage.MAX_MODELS]
    if not models:
        return None, skipped
    s = storage.default_schedule()
    saved = storage.list_all()
    if saved:
        last = max(saved, key=lambda x: x["id"])
        for k in ("reuse_local", "local_folder"):
            s[k] = last.get(k, s[k])
    s.update(hour=hour, minute=minute, repeat=False, enabled=True, models=models,
             once_date=(date or storage.next_default_date(hour, minute)).strftime("%Y-%m-%d"),
             revit_exe=revit_exe)
    s["instances"] = len(models)
    if not s.get("local_folder"):
        s["local_folder"] = local_folder
    s["id"] = storage.new_id()
    storage.save(s)
    try:
        waketask.create(s)
    except Exception:
        storage.delete(s["id"])
        raise
    storage.log("New schedule " + s["id"] + " (from Sync & Sleep): " + storage.when_text(s) + " - " + storage.names_text(s))
    return s, skipped
