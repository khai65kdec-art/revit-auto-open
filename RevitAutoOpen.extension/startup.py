# -*- coding: utf-8 -*-
"""Revit Auto Open (pyRevit) - runs every time pyRevit loads.

If Revit was started by the wake task (env REVIT_AUTOOPEN_PY = 1 or test),
keep the PC awake and open the scheduled model as soon as Revit is ready.
Author: Nguyen Sy Khai (ARC)"""
import datetime
import traceback

from System import Environment

from autoopen import storage


def _run():
    from autoopen import keepawake, waketask, popups, report

    flag = Environment.GetEnvironmentVariable(waketask.ENV_FLAG)
    # Breadcrumb: shows that pyRevit ran this script (overwritten on every start).
    try:
        import os
        with open(os.path.join(storage.folder(), "last_startup.txt"), "w") as f:
            f.write(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S") + " flag=" + str(flag) + "\n")
    except Exception:
        pass
    # Tell the other Revit windows which files this Revit has open (for "Thêm các file đang mở").
    try:
        from pyrevit import HOST_APP
        from autoopen import opendocs
        opendocs.watch(HOST_APP.app)
    except Exception:
        storage.log("Open-file watcher error:\n" + traceback.format_exc())
    if flag and flag.startswith("selftest-"):
        # Developer checks across Revit windows: selftest-open:<file> / selftest-list
        Environment.SetEnvironmentVariable(waketask.ENV_FLAG, None)
        from autoopen import selftest
        selftest.windows_check(flag)
        return
    if flag == "selftest":
        Environment.SetEnvironmentVariable(waketask.ENV_FLAG, None)
        from autoopen import selftest
        selftest.run()
        return
    mode, slot, nslots = waketask.parse_flag(flag)
    # v0.9: several schedules. Move the old single schedule over (once), then
    # work on the schedule this Revit was started for (its id is in the flag).
    try:
        waketask.migrate()
    except Exception:
        storage.log("migrate error:\n" + traceback.format_exc())
    storage.use(waketask.flag_id(flag))
    if mode not in ("1", "test"):
        try:
            gone = storage.prune()
            if gone:
                storage.log("Old finished schedules removed: " + ", ".join(gone))
        except Exception:
            storage.log("prune error:\n" + traceback.format_exc())
        # Revit started by the person: if the last auto-open ended in a Revit crash, report it.
        try:
            from autoopen import guard
            guard.report_fatal()
            guard.sweep_left_html()  # old reports left as HTML only -> PDF (outside Revit)
        except Exception:
            storage.log("fatal-error report error:\n" + traceback.format_exc())
        # ... and report a missed schedule, if any (in the background).
        try:
            from autoopen import missed
            missed.check_on_normal_start()
        except Exception:
            storage.log("missed check error:\n" + traceback.format_exc())
        return
    # Do not pass the flag on to anything Revit starts later, or to a pyRevit reload.
    Environment.SetEnvironmentVariable(waketask.ENV_FLAG, None)
    is_test = mode == "test"
    storage.log("Revit " + storage.revit_version() + " started by the wake task (" + flag + ").")
    s = storage.load()
    now = datetime.datetime.now()
    today = now.date().strftime("%Y-%m-%d")
    if s is None or not storage.models(s) or (not is_test and not s.get("enabled")):
        storage.log("No active schedule, nothing to do.")
        return
    if not is_test and s.get("last_run_date") == today:
        storage.log("Already opened today, skipping.")
        return

    late = None
    if not is_test:
        due = storage.last_due(s, now)
        if due is not None and (now - due).total_seconds() > 10 * 60:
            # Windows ran the task late (StartWhenAvailable): the PC was off or signed out.
            from autoopen import missed
            storage.log("Late run (catch-up): planned " + storage.due_key(due) + ".")
            late = missed.analyze(due, now)
            storage.log("  cause: " + late["cause"])
            if slot == 1:
                s["missed_key"] = storage.due_key(due)
                storage.save(s)

    mine = storage.models_for_slot(s, slot, nslots)
    if not mine:
        storage.log("Nothing for Revit %d/%d." % (slot, nslots))
        return
    report.begin(s, is_test, mine, (slot, nslots), late)  # every pop-up from now on goes in the report
    try:
        from autoopen import guard
        guard.ingest()  # dialogs answered before pyRevit loaded (e.g. unsigned add-in: Load Once)
    except Exception:
        storage.log("guard notes error:\n" + traceback.format_exc())
    keepawake.start(hours=4)
    popups.start(minutes=240)
    try:
        from System import AppDomain
        from Autodesk.Revit.UI import ExternalEvent
        from autoopen import opener
        handler = opener.OpenHandler(is_test, slot, nslots)
        event = ExternalEvent.Create(handler)
        handler.event = event  # next file is asked for after a pause
        # Keep references alive for the whole Revit session.
        AppDomain.CurrentDomain.SetData("RevitAutoOpen.keep", [handler, event])
        event.Raise()  # Revit runs it once it is idle and ready
        storage.log("Open request queued.")
    except Exception:
        storage.log("Could not queue the open request:\n" + traceback.format_exc())
        keepawake.stop()
        popups.stop()


try:
    _run()
except Exception:
    storage.log("startup.py error:\n" + traceback.format_exc())
