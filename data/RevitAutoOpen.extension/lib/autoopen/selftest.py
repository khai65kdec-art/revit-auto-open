# -*- coding: utf-8 -*-
"""Self-test (for the developer): loads every button script with pyRevit's own
IronPython engine, without running it, and builds the schedule window from
its XAML without showing it. Results go to the log. Start Revit with
REVIT_AUTOOPEN_PY=selftest to run it."""
import os
import datetime
import time
import traceback

from autoopen import storage, report

_EXT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def _find_panel():
    """The tab may be renamed (e.g. a custom .tab): find 'Auto Open.panel' in any tab."""
    for d in os.listdir(_EXT):
        p = os.path.join(_EXT, d, "Auto Open.panel")
        if d.endswith(".tab") and os.path.isdir(p):
            return p
    return os.path.join(_EXT, "Auto Open.tab", "Auto Open.panel")


_PANEL = _find_panel()
BUTTONS = ["HenGio", "LichCuaToi", "KiemTraMay", "SyncNghi", "CapNhat"]


def windows_check(flag):
    """selftest-open:<file>  opens the file in this Revit (the hooks publish it).
    selftest-list          logs what the schedule window sees from all Revit windows."""
    from Autodesk.Revit.UI import ExternalEvent, IExternalEventHandler
    from System import AppDomain

    class H(IExternalEventHandler):
        def Execute(self, uiapp):
            try:
                if flag.startswith("selftest-dimfile:"):
                    make_dim_test_files(uiapp.Application, flag[len("selftest-dimfile:"):])
                elif flag.startswith("selftest-endofday:"):
                    endofday_test(uiapp, flag[len("selftest-endofday:"):])
                elif flag.startswith("selftest-nosync:"):
                    nosync_test(uiapp, flag[len("selftest-nosync:"):])
                elif flag == "selftest-t3lab":
                    t3lab_test()
                elif flag.startswith("selftest-morning:"):
                    morning_test(uiapp, flag[len("selftest-morning:"):])
                elif flag.startswith("selftest-mkcatchup:"):
                    # writes catchup_<id>.ps1 for a saved schedule (no Windows task), for an outside test
                    from autoopen import waketask
                    from System.IO import File
                    from System.Text import Encoding
                    sid = flag[len("selftest-mkcatchup:"):]
                    File.WriteAllText(waketask.catchup_ps1(sid), waketask.catchup_script(storage.load(sid)),
                                      Encoding.UTF8)
                    storage.log("SELFTEST-WIN catch-up script written for " + sid)
                elif flag.startswith("selftest-open:"):
                    path = flag[len("selftest-open:"):]
                    uiapp.OpenAndActivateDocument(path)
                    storage.log("SELFTEST-WIN opened in pid %d: %s" % (_pid(), path))
                else:
                    sp = os.path.join(_PANEL, "HenGio.pushbutton", "script.py")
                    g = {"__name__": "selftest", "__file__": sp, "__revit__": uiapp}
                    execfile(sp, g)  # noqa: F821
                    names = [m.get("display_name") for m in g["open_in_all_windows"]()]
                    storage.log("SELFTEST-WIN list in pid %d sees: %s" % (_pid(), ", ".join(names) or "(none)"))
            except Exception:
                storage.log("SELFTEST-WIN FAILED:\n" + traceback.format_exc())

        def GetName(self):
            return "RevitAutoOpen selftest windows"

    h = H()
    ev = ExternalEvent.Create(h)
    AppDomain.CurrentDomain.SetData("RevitAutoOpen.selftestwin", [h, ev])
    ev.Raise()


_T3 = {"n": 0}


def t3lab_test():
    """Stop of the T3Lab MCP server before Revit closes (16/12/2026)."""
    import sys
    import threading
    from System import AppDomain
    from autoopen import endofday
    inst = getattr(sys, endofday.T3LAB_KEY, None) or AppDomain.CurrentDomain.GetData(endofday.T3LAB_KEY + ".ipy2")
    running = inst is not None and getattr(inst, "_is_running", False)
    if not running and _T3["n"] < 30:  # T3Lab may still be starting
        _T3["n"] += 1
        threading.Timer(3.0, AppDomain.CurrentDomain.GetData("RevitAutoOpen.selftestwin")[1].Raise).start()
        return
    if not running:
        storage.log("SELFTEST-WIN t3lab: server never started here (nothing to stop)")
        return
    port = getattr(inst, "_port", "?")
    res = endofday.stop_t3lab()
    assert not getattr(inst, "_is_running", True), res
    storage.log("SELFTEST-WIN t3lab stop OK (port %s): %s" % (port, res))


def morning_test(uiapp, folder):
    """Sync & Sleep step 3 (16/12/2026): a morning schedule that reopens the
    synced files is made (task with wake, tomorrow), then removed. No file is
    opened in the Revit window."""
    import autoopen
    from autoopen import endofday, waketask
    from Autodesk.Revit.DB import UnitSystem, SaveAsOptions
    pt = endofday.parse_time
    assert pt("7:30") == (7, 30) and pt("07.45") == (7, 45) and pt("730") == (7, 30) and pt("7h") == (7, 0)
    assert pt("25:00") is None and pt("abc") is None
    if not os.path.isdir(folder):
        os.makedirs(folder)
    d = uiapp.Application.NewProjectDocument(UnitSystem.Metric)
    o = SaveAsOptions()
    o.OverwriteExistingFile = True
    d.SaveAs(os.path.join(folder, "Morn.rvt"), o)
    s = None
    try:
        s, left = endofday.morning_schedule([{"doc": d, "name": "Morn"}], 6, 15, autoopen.revit_exe(), folder,
                                              datetime.date.today() + datetime.timedelta(days=2))
        assert s is not None and not left, left
        code, out = waketask.run_schtasks('/Query /TN "' + waketask.task_name(s["id"]) + '" /XML')
        assert code == 0 and "<WakeToRun>true" in out and (datetime.date.today() + datetime.timedelta(days=2)).strftime("%Y-%m-%dT06:15:00") in out, out[:300]
        assert "1@" + s["id"] + ":1/1" in out, out[:600]
        assert [m["display_name"] for m in s["models"]] == ["Morn.rvt"], s["models"]
        storage.log("SELFTEST-WIN morning schedule OK: " + storage.when_text(s))
    finally:
        if s is not None:
            waketask.remove_schedule(s["id"])
        d.Close(False)


def _make_central(app, folder, name):
    """New workshared central + a local copy. Returns the local path."""
    from Autodesk.Revit.DB import (UnitSystem, SaveAsOptions, WorksharingSaveAsOptions, ModelPathUtils,
                                   WorksharingUtils)
    central = os.path.join(folder, name + "_central.rvt")
    local = os.path.join(folder, name + "_local.rvt")
    for p in (central, local):
        if os.path.isfile(p):
            os.remove(p)
    d = app.NewProjectDocument(UnitSystem.Metric)
    d.EnableWorksharing("Shared Levels and Grids", "Workset1")
    o = SaveAsOptions()
    o.OverwriteExistingFile = True
    w = WorksharingSaveAsOptions()
    w.SaveAsCentral = True
    o.SetWorksharingOptions(w)
    d.SaveAs(central, o)
    d.Close(False)
    WorksharingUtils.CreateNewLocal(ModelPathUtils.ConvertUserVisiblePathToModelPath(central),
                                    ModelPathUtils.ConvertUserVisiblePathToModelPath(local))
    return central, local


def _add_level(doc, h):
    from Autodesk.Revit.DB import Transaction, Level
    t = Transaction(doc, "selftest level")
    t.Start()
    Level.Create(doc, h)
    t.Commit()


def _log_tail(n):
    import io
    with io.open(os.path.join(storage.folder(), "log.txt"), encoding="utf-8", errors="replace") as f:
        return f.read().splitlines()[-n:]


def endofday_test(uiapp, folder):
    """'Sync & Sleep' on test files: a failing sync stops everything; a good
    sync saves + relinquishes, then Revit exits and rest.ps1 runs as a TEST
    (it never sleeps the PC)."""
    from autoopen import endofday
    from Autodesk.Revit.DB import ModelPathUtils, OpenOptions, SaveAsOptions, UnitSystem
    if not os.path.isdir(folder):
        os.makedirs(folder)
    app = uiapp.Application
    # A) failing sync: central gone
    c2, l2 = _make_central(app, folder, "EodFail")
    ui2 = uiapp.OpenAndActivateDocument(ModelPathUtils.ConvertUserVisiblePathToModelPath(l2), OpenOptions(), False)
    _add_level(ui2.Document, 5.0)
    os.rename(c2, c2 + ".gone")
    t_before = os.path.getmtime(l2)
    ok, err = endofday.run(uiapp, [it for it in endofday.candidates(app) if it["name"].startswith("EodFail")])
    assert not ok and err, err
    assert u"local copy saved" in err and not ui2.Document.IsModified and os.path.getmtime(l2) > t_before, err
    storage.log("SELFTEST end of day: failed sync, local saved (" + err[:160] + ")")
    endofday.launch_rest(endofday.SHUTDOWN, 3, dry_run=True, failed=True)  # must turn into Hibernate, no wait
    time.sleep(8)
    assert any("would Hibernate now (not done), then show" in ln for ln in _log_tail(10)), "failed-sync rest not run"
    storage.log("SELFTEST end of day: failed sync -> Hibernate (never Shut down), Revit kept open")
    # B) good sync of a workshared file + save of a normal file
    c1, l1 = _make_central(app, folder, "EodOk")
    n = os.path.join(folder, "EodPlain.rvt")
    nd = app.NewProjectDocument(UnitSystem.Metric)
    so = SaveAsOptions()
    so.OverwriteExistingFile = True
    nd.SaveAs(n, so)
    ui1 = uiapp.OpenAndActivateDocument(ModelPathUtils.ConvertUserVisiblePathToModelPath(l1), OpenOptions(), False)
    ui2.Document.Close(False)  # the failed one (no longer active)
    _add_level(ui1.Document, 7.0)
    _add_level(nd, 9.0)
    items = endofday.candidates(app)
    assert sorted(i["name"] for i in items) == ["EodOk_local", "EodPlain"] or len(items) == 2, [i["name"] for i in items]
    ok, err = endofday.run(uiapp, items)
    assert ok, err
    assert not ui1.Document.IsModified and not nd.IsModified
    assert report.latest_pdf(), "no PDF"
    storage.log("SELFTEST end of day: sync + save OK, report " + report.latest_pdf())
    endofday.launch_rest(endofday.SLEEP, 5, dry_run=True)
    endofday.exit_revit(uiapp)


def nosync_test(uiapp, folder):
    """'Close Revit without syncing' on test files: the local copy keeps the
    change, central does not get it, Revit exits and rest.ps1 runs as a TEST."""
    from autoopen import endofday
    from Autodesk.Revit.DB import ModelPathUtils, OpenOptions
    if not os.path.isdir(folder):
        os.makedirs(folder)
    central, local = _make_central(uiapp.Application, folder, "EodNoSync")
    ui = uiapp.OpenAndActivateDocument(ModelPathUtils.ConvertUserVisiblePathToModelPath(local), OpenOptions(), False)
    _add_level(ui.Document, 11.0)
    t_central, t_local = os.path.getmtime(central), os.path.getmtime(local)
    ok, err = endofday.save_only(uiapp.Application)
    assert ok, err
    endofday.close_saved_files(uiapp)
    left = [d.Title for d in uiapp.Application.Documents]
    assert left == ["RevitAutoOpen_closing"] or left == ["RevitAutoOpen_closing.rvt"], left
    assert os.path.getmtime(local) > t_local and os.path.getmtime(central) == t_central
    storage.log("SELFTEST no sync: local saved, central untouched, files closed without a dialog")
    endofday.launch_rest(endofday.HIBERNATE, 5, dry_run=True, no_sync=True)
    endofday.exit_revit(uiapp)


def make_dim_test_files(app, folder):
    """Builds Link.rvt (2 walls) and Host.rvt (links it, dimension between the 2
    linked walls), then deletes one wall in Link.rvt. Opening Host.rvt afterwards
    should show 'dimension references are or have become invalid'."""
    from Autodesk.Revit.DB import (Transaction, Line, XYZ, Wall, Level, FilteredElementCollector, ViewPlan,
                                   ViewFamily, ViewFamilyType, ModelPathUtils, RevitLinkType, RevitLinkInstance,
                                   RevitLinkOptions, ReferenceArray, HostObjectUtils, ShellLayerType,
                                   SaveAsOptions, ElementId)
    if not os.path.isdir(folder):
        os.makedirs(folder)
    link_path = os.path.join(folder, "Link.rvt")
    host_path = os.path.join(folder, "Host.rvt")
    so = SaveAsOptions()
    so.OverwriteExistingFile = True

    def level_of(d):
        return [l for l in FilteredElementCollector(d).OfClass(Level)][0]

    def plan_of(d, lvl):
        for v in FilteredElementCollector(d).OfClass(ViewPlan):
            if not v.IsTemplate and v.GenLevel is not None and v.GenLevel.Id == lvl.Id:
                return v
        vft = [t for t in FilteredElementCollector(d).OfClass(ViewFamilyType) if t.ViewFamily == ViewFamily.FloorPlan][0]
        return ViewPlan.Create(d, vft.Id, lvl.Id)

    # 1. link file with 2 parallel walls
    a = app.NewProjectDocument(app.DefaultProjectTemplate)
    t = Transaction(a, "walls")
    t.Start()
    lv = level_of(a)
    w1 = Wall.Create(a, Line.CreateBound(XYZ(0, 0, 0), XYZ(0, 20, 0)), lv.Id, False)
    w2 = Wall.Create(a, Line.CreateBound(XYZ(10, 0, 0), XYZ(10, 20, 0)), lv.Id, False)
    t.Commit()
    w1_id, w2_id = w1.Id, w2.Id
    a.SaveAs(link_path, so)
    a.Close(False)

    # 2. host: link it, dimension between the two linked walls
    b = app.NewProjectDocument(app.DefaultProjectTemplate)
    t = Transaction(b, "link + dim")
    t.Start()
    lt = RevitLinkType.Create(b, ModelPathUtils.ConvertUserVisiblePathToModelPath(link_path), RevitLinkOptions(False))
    li = RevitLinkInstance.Create(b, lt.ElementId)
    ld = li.GetLinkDocument()
    refs = ReferenceArray()
    for wid in (w1_id, w2_id):
        lw = ld.GetElement(wid)
        r = HostObjectUtils.GetSideFaces(lw, ShellLayerType.Exterior)[0]
        refs.Append(r.CreateLinkReference(li))
    lvb = level_of(b)
    view = plan_of(b, lvb)
    dim = b.Create.NewDimension(view, Line.CreateBound(XYZ(-5, 5, 0), XYZ(15, 5, 0)), refs)
    t.Commit()
    storage.log("SELFTEST-DIM host dim id %s in view %s" % (dim.Id, view.Name))
    b.SaveAs(host_path, so)
    b.Close(False)

    # 3. delete one wall in the link file
    a = app.OpenDocumentFile(link_path)
    t = Transaction(a, "delete wall")
    t.Start()
    a.Delete(w2_id)
    t.Commit()
    a.Save()
    a.Close(False)
    storage.log("SELFTEST-DIM files ready: " + host_path)


def _pid():
    from System.Diagnostics import Process
    return Process.GetCurrentProcess().Id


def run():
    ok_all = True
    for b in BUTTONS:
        path = os.path.join(_PANEL, b + ".pushbutton", "script.py")
        g = {"__name__": "selftest", "__file__": path}
        try:
            execfile(path, g)  # noqa: F821 (IronPython 2.7)
            storage.log("SELFTEST " + b + ": imports OK")
            if b == "HenGio":
                s = storage.default_schedule()
                s.update(local_folder="C:\\Temp", instances=2, models=[
                    dict(kind=storage.SERVER, display_name="A.rvt", path="RSN://server/A.rvt"),
                    dict(kind=storage.CLOUD, display_name="B (ACC)", region="EMEA",
                         project_guid="00000000-0000-0000-0000-000000000001",
                         model_guid="00000000-0000-0000-0000-000000000002"),
                    dict(kind=storage.FILE, display_name="C.rvt", path="C:\\Temp\\C.rvt")])
                extra = [dict(kind=storage.FILE, display_name="D.rvt", path="C:\\Temp\\D.rvt")]
                w = g["ScheduleWindow"](os.path.join(os.path.dirname(path), "ui.xaml"), s, extra)
                w.add_open_click(None, None)
                w.lb_models.SelectedIndex = 3
                w.up_click(None, None)
                w._collect(check_time=False)
                w.Close()
                names = [m["display_name"] for m in s["models"]]
                storage.log("SELFTEST HenGio: window built OK, files=" + ",".join(names) +
                            " instances=" + str(s["instances"]))
                assert names == ["A.rvt", "B (ACC)", "D.rvt", "C.rvt"], names
                assert s["instances"] == 4 and storage.instances(s) == 4  # one Revit per file (15/12/2026)
            if b == "LichCuaToi":
                import datetime as _dt
                now = _dt.datetime.now()
                past = dict(storage.default_schedule(), hour=7, minute=0, once_date=(now - _dt.timedelta(days=1)).strftime("%Y-%m-%d"))
                soon = dict(storage.default_schedule(), hour=7, minute=0, once_date=(now + _dt.timedelta(days=2)).strftime("%Y-%m-%d"))
                week = dict(storage.default_schedule(), repeat=True)
                assert not storage.is_shown(past) and storage.is_shown(soon) and storage.is_shown(week)
                assert g["clean_name"]({"display_name": u"Model_A (ACC / BIM 360) (ACC / BIM 360)"}) == u"Model_A"
                assert g["day_text"](week).startswith(u"Mon\u2013Fri"), g["day_text"](week)
                w = g["ScheduleTable"](os.path.join(os.path.dirname(path), "ui.xaml"))
                rows = w.tbl.RowDefinitions.Count
                w.Show()
                w.UpdateLayout()
                _snap(w, os.path.join(storage.folder(), "selftest-lichcuatoi.png"))
                w.Close()
                storage.log("SELFTEST LichCuaToi: table OK, rows=%d, %s" % (rows, w.tb_summary.Text))
            if b == "SyncNghi":
                import datetime as _dt
                w = g["MorningWindow"](os.path.join(os.path.dirname(path), "morning.xaml"), ["A.rvt", "B"], 7, 47)
                assert w.cb_hour.SelectedItem == "07" and w.cb_minute.SelectedItem == "45"
                w.cb_hour.SelectedItem = "06"
                w.cb_minute.SelectedItem = "30"
                at = w._read()
                assert (at.hour, at.minute) == (6, 30) and at > _dt.datetime.now() and w.bt_ok.IsEnabled, at
                from System import DateTime as _D
                w.dp_date.SelectedDate = _D.Today.AddDays(3)
                w.ok_click(None, None)
                assert w.choice == "set" and w.date == _dt.date.today() + _dt.timedelta(days=3), w.date
                storage.log("SELFTEST SyncNghi: time picker OK, " + w.tb_when.Text)
        except Exception:
            ok_all = False
            storage.log("SELFTEST " + b + ": FAILED\n" + traceback.format_exc())
    try:
        _buttons_multi()
    except Exception:
        ok_all = False
        storage.log("SELFTEST buttons (several schedules): FAILED\n" + traceback.format_exc())
    try:
        _extra()
    except Exception:
        ok_all = False
        storage.log("SELFTEST extra: FAILED\n" + traceback.format_exc())
    storage.log("SELFTEST done: " + ("ALL OK" if ok_all else "SOME FAILED"))


def _snap(win, png):
    """Picture of a WPF window (hidden desktop test) for checking the layout."""
    from System.Windows.Media.Imaging import RenderTargetBitmap, PngBitmapEncoder, BitmapFrame
    from System.Windows.Media import PixelFormats
    from System.IO import FileStream, FileMode
    el = win.Content
    rb = RenderTargetBitmap(int(el.ActualWidth) + 1, int(el.ActualHeight) + 1, 96, 96, PixelFormats.Pbgra32)
    rb.Render(el)
    enc = PngBitmapEncoder()
    enc.Frames.Add(BitmapFrame.Create(rb))
    fs = FileStream(png, FileMode.Create)
    try:
        enc.Save(fs)
    finally:
        fs.Close()


def _buttons_multi():
    """'Set Timer' saved twice (07:30 and 13:00) keeps BOTH; 'My Schedule' lists
    both as on; deleting one keeps the other. Far-future dates, removed after."""
    import datetime
    from autoopen import waketask
    g1 = {"__name__": "selftest", "__file__": os.path.join(_PANEL, "HenGio.pushbutton", "script.py")}
    execfile(g1["__file__"], g1)  # noqa: F821
    g2 = {"__name__": "selftest", "__file__": os.path.join(_PANEL, "LichCuaToi.pushbutton", "script.py")}
    execfile(g2["__file__"], g2)  # noqa: F821
    far = (datetime.date.today() + datetime.timedelta(days=300)).strftime("%Y-%m-%d")
    made = []
    try:
        for h, m in ((7, 30), (13, 0)):
            s = storage.default_schedule()
            s.update(hour=h, minute=m, once_date=far, revit_exe="C:\\Windows\\System32\\cmd.exe",
                     models=[dict(kind="file", display_name="ST%02d.rvt" % h, path="C:\\Temp\\ST.rvt")])
            assert g1["save_new"](s) is None
            made.append(s["id"])
        assert made[0] != made[1]
        listed = [s for s in g2["schedules"]() if s["id"] in made]
        assert [s["hour"] for s in listed] == [7, 13], [s["hour"] for s in listed]
        assert all(g2["state_text"](s).startswith(u"On") for s in listed)
        txt = g2["describe"](0, listed[0])
        assert u"07:30" in txt and u"ST07.rvt" in txt, txt
        waketask.remove_schedule(made[0])
        left = [s["id"] for s in g2["schedules"]()]
        assert made[0] not in left and made[1] in left and waketask.exists(made[1])
        # 'Turn all off' path: turn off keeps it listed, task gone
        s1 = storage.load(made[1])
        waketask.turn_off(s1)
        assert not waketask.exists(made[1]) and not storage.is_active(storage.load(made[1]))
        storage.log("SELFTEST buttons with several schedules OK")
    finally:
        for i in made:
            waketask.remove_schedule(i)


def _multi_schedules():
    """Two schedules side by side, each with its own Windows tasks; deleting one
    leaves the other. Dates far ahead (no wake), removed at the end."""
    import datetime
    from autoopen import waketask
    far = (datetime.date.today() + datetime.timedelta(days=300)).strftime("%Y-%m-%d")
    ids = ["selftest-A", "selftest-B"]
    try:
        for sid, h in zip(ids, (7, 13)):
            s = storage.default_schedule()
            s.update(id=sid, hour=h, minute=30, once_date=far, repeat=False,
                     revit_exe="C:\\Windows\\System32\\cmd.exe",
                     models=[dict(kind="file", display_name=sid + ".rvt", path="C:\\Temp\\" + sid + ".rvt")])
            storage.save(s)
            waketask.create(s)
        mine = [s for s in storage.list_all() if s["id"] in ids]
        assert [s["id"] for s in mine] == ids, [s["id"] for s in mine]  # 07:30 before 13:30
        assert all(waketask.exists(i) for i in ids)
        code, out = waketask.run_schtasks('/Query /TN "' + waketask.task_name(ids[1]) + '" /XML')
        assert "1@selftest-B:1/1" in out and "T13:30:00" in out, out
        ps = open(waketask.catchup_ps1(ids[1])).read()
        assert "schedules\\selftest-B.json" in ps and "wake task \\(1@selftest-B:" in ps
        storage.use(ids[1])
        assert storage.load()["hour"] == 13  # a run of schedule B reads B
        storage.use(None)
        waketask.remove_schedule(ids[0])
        assert not waketask.exists(ids[0]) and waketask.exists(ids[1])
        assert storage.load(ids[0]) is None and storage.load(ids[1]) is not None
        assert not os.path.isfile(waketask.catchup_ps1(ids[0]))
        storage.log("SELFTEST several schedules OK")
    finally:
        storage.use(None)
        for i in ids:
            waketask.remove_schedule(i)


def _extra():
    import datetime
    from autoopen import waketask, missed, machine, report
    # parallel command line
    args = waketask.command_args("C:\\R\\Revit.exe", "1", 2)
    storage.log("SELFTEST cmd: " + args)
    assert "1:1/2" in args and "1:2/2" in args
    assert waketask.parse_flag("1:2/3") == ("1", 2, 3) and waketask.parse_flag("1") == ("1", 1, 1)
    # several schedules (v0.9)
    assert waketask.parse_flag("1@1214-193512:2/3") == ("1", 2, 3)
    assert waketask.parse_flag("test@1214-193512:1/1")[0] == "test"
    assert waketask.flag_id("1@1214-193512:2/3") == "1214-193512" and waketask.flag_id("1:1/1") is None
    a2 = waketask.command_args("C:\\R\\Revit.exe", waketask.flag_for("1", "AB-1"), 2)
    assert "=1@AB-1:1/2" in a2 and "=1@AB-1:2/2" in a2 and "-Sid AB-1" in a2, a2
    _multi_schedules()
    xml = waketask.build_xml("<TimeTrigger/>", "C:\\R\\Revit.exe", "1", True, 2)
    assert "<StartWhenAvailable>false</StartWhenAvailable>" in xml and "<WakeToRun>true" in xml
    # catch-up (sign-in / unlock) script, written for an outside test
    cs = storage.default_schedule()
    cs["revit_exe"] = "C:\\R\\Revit.exe"
    cs["models"] = [dict(kind="file", display_name=n, path=n) for n in "AB"]
    cs["instances"] = 2
    ps = waketask.catchup_script(cs)
    assert "1:2/2" in ps and "%(" not in ps
    cx = waketask.build_xml("<LogonTrigger/>", "x", "1", False, action="<Command>powershell.exe</Command>",
                            description="d")
    assert "<WakeToRun>false" in cx and "powershell.exe" in cx
    sp = os.path.join(storage.folder(), "selftest-catchup.ps1")
    with open(sp, "w") as f:
        f.write(ps.encode("utf-8"))
    storage.log("SELFTEST catch-up script: " + sp)
    # the real catch-up task registers (one-off and weekly), then is removed
    tn = "RevitAutoOpen selftest (mo bu)"
    for rep in (False, True):
        cs.update(repeat=rep, once_date=(datetime.date.today() + datetime.timedelta(days=1)).strftime("%Y-%m-%d"),
                  hour=7, minute=45, days=[1, 2, 3, 4, 5],
                  revit_exe="C:\\Windows\\System32\\cmd.exe")
        waketask._create_catchup(cs, tn, os.path.join(storage.folder(), "selftest-catchup-task.ps1"))
        code, out = waketask.run_schtasks('/Query /TN "' + tn + '" /XML')
        assert code == 0 and "SessionUnlock" in out and "LogonTrigger" in out, out
        assert "EventTrigger" in out and "Power-Troubleshooter" in out, out
        storage.log("SELFTEST catch-up task registered OK (repeat=%s)" % rep)
    waketask.run_schtasks('/Delete /TN "' + tn + '" /F')
    # worksets: always all
    from autoopen import opener
    wc = opener.open_options().GetOpenWorksetsConfiguration()
    with open(opener.__file__.replace(".pyc", ".py"), "r") as f:
        src = f.read()
    assert wc is not None and "OpenAllWorksets" in src and "OpenLastViewed" not in src
    storage.log("SELFTEST open worksets: all")
    # approved pop-up answers (11/12/2026)
    from Autodesk.Revit.UI import TaskDialogResult as R
    c = opener.choose
    assert c("Some elements were lost during import. ActiveX and ...") == (R.Close, "Close")
    assert c("One or more hatch regions were found in the imported file with unconnected boundaries.  "
             "These hatch regions will be ignored.") == (R.Ok, "OK")
    assert c("Geometry in the file x.dwg has extents greater than 20 miles (33km).")[1] == "Cancel"
    assert c("You do not have sufficient privileges to complete this action.")[1] == "Close"
    assert c("x", "TaskDialog_Unresolved_References")[1].startswith("Ignore")
    from Autodesk.Revit.UI import TaskDialogResult as _TDR
    u = c("You have made changes that have not been synchronized. What would you like to do?",
          "TaskDialog_Unsubmitted_Changes")
    assert u[0] == _TDR.CommandLink2 and u[1].startswith("Discard my changes"), u
    assert c("You have made changes that have not been synchronized.", "x")[1].startswith("Discard")
    assert c("Revit has experienced a fatal error and cannot continue.") is None
    assert c("Something else") is None
    from autoopen import guard
    assert "guard.ps1" in args and os.path.isfile(guard.script_path()) and "-Slots 2" in args
    storage.log("SELFTEST pop-up answers OK")
    # split of 4 files over 2 Revit
    s = storage.default_schedule()
    s["models"] = [dict(kind="file", display_name=n, path=n) for n in "ABCD"]
    s["instances"] = 2
    assert [m["display_name"] for m in storage.models_for_slot(s, 1, 2)] == ["A", "C"]
    assert [m["display_name"] for m in storage.models_for_slot(s, 2, 2)] == ["B", "D"]
    s["instances"] = 1  # old saved value is ignored: always one Revit per file
    assert storage.instances(s) == 4 and [m["display_name"] for m in storage.models_for_slot(s, 3, 4)] == ["C"]
    s["models"] = s["models"][:1]
    assert storage.instances(s) == 1
    # last due time
    s.update(repeat=True, days=[1, 2, 3, 4, 5], hour=7, minute=45)
    storage.log("SELFTEST last_due: " + str(storage.last_due(s)))
    # machine
    storage.log("SELFTEST power button: " + str(machine.power_button_action()) +
                ", fast startup: " + str(machine.fast_startup_on()))
    # missed analysis: this morning 07:45 (real event log)
    due = datetime.datetime.combine(datetime.date.today(), datetime.time(7, 45))
    a = missed.analyze(due)
    storage.log("SELFTEST missed: " + a["cause"] + " | " + a["hint"] + " | %d events" % len(a["timeline"]))
    for tt, txt in a["timeline"][-12:]:
        storage.log("    " + tt.strftime("%d/%m %H:%M:%S") + "  " + txt)
    # sample reports, in a separate folder (not the person's report folder)
    out = os.path.join(storage.folder(), "selftest-reports")
    if not os.path.isdir(out):
        os.makedirs(out)
    report.folder = lambda: out
    s["display_name"] = "A"
    s["missed_key"] = None
    report.write_missed(s, a)
    report.begin(s, False, storage.models_for_slot(s, 1, 2), (1, 2), a)
    report.set_current("A")
    report.add("Communication Error", "You do not have sufficient privileges...", report.AUTO, "Close")
    report.model_done("A", True, "00:00:21")
    report.set_current("C")
    report.add("TaskDialog_Unresolved_References", "Revit could not find or read 2 references...", report.AUTO,
               "Ignore and continue opening the project")
    report.model_done("C", False, "00:00:03", "FileNotFoundException: C")
    report.finish(False, "00:00:24")
    report.make_pdf()
    storage.log("SELFTEST reports: " + ", ".join(sorted(os.listdir(out))))
    # guard notes -> report, fatal -> report
    import io
    report.begin(storage.default_schedule(), True, [])
    t = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with io.open(os.path.join(storage.folder(), guard.EVENTS), "w", encoding="utf-8") as f:
        f.write(t + u"\tSecurity - Unsigned Add-In\tName: Model Compare\tauto\tLoad Once\r\n")
    assert guard.ingest() == 1 and not os.path.isfile(os.path.join(storage.folder(), guard.EVENTS))
    report.make_pdf()
    storage.log("SELFTEST guard notes into report OK")
    with io.open(os.path.join(storage.folder(), guard.FATAL), "w", encoding="utf-8") as f:
        f.write(t + u"\r\nRevit has experienced a fatal error and cannot continue.\r\n")
    real_load = storage.load
    storage.load = lambda: None  # do not touch the real schedule
    try:
        assert guard.report_fatal() is True
    finally:
        storage.load = real_load
    assert not os.path.isfile(os.path.join(storage.folder(), guard.FATAL))
    import time
    for _ in range(60):  # finish() makes the PDF in the background
        if report.latest_pdf():
            break
        time.sleep(1)
    assert report.latest_pdf(), "fatal report PDF missing"
    storage.log("SELFTEST fatal-error report OK")
