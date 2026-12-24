# -*- coding: utf-8 -*-
"""Sync (or only save), then rest: Sync with Central all open files, close Revit,
count down 60 seconds (with Cancel), then Hibernate / Sleep / Shut down."""
__title__ = "Sync &\nSleep"
__author__ = "Nguyen Sy Khai"

import autoopen  # first: loads the .NET assemblies the app needs
from autoopen import storage, waketask, endofday, missed

from pyrevit import forms, script
from System import Environment

TITLE = "Revit Auto Open - Sync & Sleep"


class Item(forms.TemplateListItem):
    @property
    def name(self):
        it = self.item
        how = u"Sync with Central" if it["workshared"] else (u"Save - has changes" if it["modified"]
                                                           else u"Save")
        return it["name"] + u"   ·  " + how


def clean_name(m):
    n = m.get("display_name") or u"?"
    for tail in (u" (ACC / BIM 360)", u" (ACC)"):
        while n.endswith(tail):
            n = n[:-len(tail)]
    return n


class MorningWindow(forms.WPFWindow):
    """Step 3: date + time to reopen the synced files, or skip."""
    def __init__(self, xaml, names, hour, minute):
        import datetime
        from System import DateTime
        self.choice, self.ready = None, False
        forms.WPFWindow.__init__(self, xaml)
        self.tb_files.Text = u"The PC will wake up and reopen these files, one Revit per file:\n" + u"\n".join(u"  - " + n for n in names)
        self.cb_hour.ItemsSource = ["%02d" % x for x in range(24)]
        self.cb_minute.ItemsSource = ["%02d" % x for x in range(0, 60, 5)]
        self.cb_hour.SelectedItem = "%02d" % hour
        self.cb_minute.SelectedItem = "%02d" % (minute - minute % 5)
        d = storage.next_default_date(hour, minute)
        self.dp_date.DisplayDateStart = DateTime.Today
        self.dp_date.SelectedDate = DateTime(d.year, d.month, d.day)
        self.ready = True
        self.changed(None, None)

    def _read(self):
        import datetime
        sd = self.dp_date.SelectedDate
        if sd is None or self.cb_hour.SelectedItem is None or self.cb_minute.SelectedItem is None:
            return None
        d = datetime.date(sd.Year, sd.Month, sd.Day)
        return datetime.datetime(d.year, d.month, d.day, int(self.cb_hour.SelectedItem), int(self.cb_minute.SelectedItem))

    def changed(self, sender, e):
        if not self.ready:
            return
        import datetime
        at = self._read()
        ok = at is not None and at > datetime.datetime.now()
        self.bt_ok.IsEnabled = ok
        self.tb_when.Text = (u"Reopen at %s on %s" % (at.strftime("%H:%M"), at.strftime("%d/%m/%Y"))) if ok \
            else u"Choose a time in the future."

    def ok_click(self, sender, e):
        at = self._read()
        self.date, self.hour, self.minute = at.date(), at.hour, at.minute
        self.choice = "set"
        self.Close()

    def cancel_click(self, sender, e):
        self.Close()


SYNC, NO_SYNC = u"Sync with Central, then close Revit", u"Close Revit without syncing"


def close_without_sync(app, items):
    """Save on this PC only, close Revit and the other apps, then rest."""
    shared = [it for it in items if it["workshared"]]
    text = (u"Close WITHOUT syncing?\n\n" + u"\n".join(u"  - " + it["name"] for it in items) +
            u"\n\nYour changes are saved on this PC only. Central does NOT get them")
    text += (u", and the elements you borrowed stay yours until you sync." if shared else u".")
    text += (u"\n\nThen Revit and the other apps close (Save is pressed if they ask), and the PC rests after a "
             u"60-second countdown (with Cancel). No reopening time is set.")
    lost = endofday.unsynced_cloud_schedules(items)
    if lost:
        text += (u"\n\nWARNING: you have a schedule that opens one of these cloud models. It opens the latest cloud version and "
                 u"DISCARDS your unsynced changes:\n" +
                 u"\n".join(u"  - " + storage.when_text(s) + u": " + storage.names_text(s) for s in lost) +
                 u"\nCancel and delete it in My Schedule, or sync instead.")
    if missed.other_revit_running():
        text += u"\n\nNote: ANOTHER Revit window is open. It is not saved or closed."
    pick = forms.alert(text, title=TITLE, options=[u"Hibernate (recommended)", u"Sleep", u"Shut down", u"Cancel"])
    if not pick or pick == u"Cancel":
        return
    mode = {u"Shut down": endofday.SHUTDOWN, u"Sleep": endofday.SLEEP}.get(pick, endofday.HIBERNATE)
    active = [s for s in storage.list_all() if storage.is_active(s) and not s.get("test_only")]
    if mode == endofday.SHUTDOWN and active and not confirm_shutdown(active):
        return
    ok, err = endofday.save_only(app)
    if not ok:
        forms.alert(u"This file could not be saved, so nothing was closed and the PC stays on:\n\n" + err +
                    u"\n\nSave or close it yourself, then try again.", title=TITLE)
        return
    try:
        endofday.close_saved_files(__revit__)  # noqa: F821
    except Exception as ex:
        storage.log("Closing without sync stopped: " + str(ex))
        forms.alert(u"Your files are saved, but Revit could not close them by itself:\n" + str(ex) +
                    u"\n\nThe PC stays on. Please close Revit yourself.", title=TITLE)
        return
    endofday.launch_rest(mode, 60, no_sync=True)
    endofday.exit_revit(__revit__)  # noqa: F821


def confirm_shutdown(active):
    return forms.alert(u"You have %d schedule(s) set. After Shut down the PC can NOT turn itself back on, "
                       u"so they will not run on time.\n\nShut down anyway?" % len(active),
                       title=TITLE, yes=True, no=True)


def main():
    app = __revit__.Application  # noqa: F821 (pyRevit built-in)
    all_items = endofday.candidates(app)
    if not all_items:
        forms.alert(u"No project file is open in this Revit window.", title=TITLE)
        return
    way = forms.alert(u"How do you want to finish?\n\n"
                      u"Without syncing, your changes are saved on this PC only and central does not get them.",
                      title=TITLE, options=[SYNC, NO_SYNC, u"Cancel"])
    if way == NO_SYNC:
        waketask.migrate()
        close_without_sync(app, all_items)
        return
    if way != SYNC:
        return
    # 1. which files (default: every workshared file + every file with unsaved changes)
    choices = [Item(it, checked=it["workshared"] or it["modified"]) for it in all_items]
    picked = forms.SelectFromList.show(choices, title=u"1/3  Choose files to Sync / Save", multiselect=True,
                                       button_name=u"Continue", width=620, height=420)
    if not picked:
        return
    skipped = [it for it in all_items if it not in picked and it["modified"]]
    if skipped:
        forms.alert(u"These files have unsaved changes but you did not choose them:\n" +
                    u"\n".join(u"  - " + it["name"] for it in skipped) +
                    u"\n\nRevit will ask to save when it closes, so the PC would not rest. Choose those files, "
                    u"or save / close them yourself and try again.", title=TITLE)
        return

    # 2. Sleep or Shut down
    waketask.migrate()
    active = [s for s in storage.list_all() if storage.is_active(s) and not s.get("test_only")]
    pick = forms.alert(u"2/3  What should the PC do after the sync?\n\n"
                       u"Hibernate: schedules still open your files on time (recommended).\n"
                       u"Sleep: schedules also open your files.\n"
                       u"Shut down: the PC is fully off, schedules can NOT run.",
                       title=TITLE, options=[u"Hibernate (recommended)", u"Sleep", u"Shut down", u"Cancel"])
    if not pick or pick == u"Cancel":
        return
    mode = {u"Shut down": endofday.SHUTDOWN, u"Sleep": endofday.SLEEP}.get(pick, endofday.HIBERNATE)
    if mode == endofday.SHUTDOWN and active:
        if not confirm_shutdown(active):
            return

    # 3. reopen the same files: pick date + time directly (16/12/2026, approved)
    morning = None
    if mode != endofday.SHUTDOWN:
        h, m = endofday.last_time()
        win = MorningWindow(script.get_bundle_file("morning.xaml"), [it["name"] for it in picked], h, m)
        win.ShowDialog()
        if win.choice is None:
            return
        if win.choice == "set":
            try:
                morning, left_out = endofday.morning_schedule(
                    picked, win.hour, win.minute, autoopen.revit_exe(),
                    Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments), win.date)
            except Exception as ex:
                forms.alert(u"Could not create the reopening schedule: " + str(ex) + u"\n\nNothing was synced. Please try again.",
                            title=TITLE)
                return
            if morning is None or left_out:
                forms.alert(u"These files can't be scheduled to reopen (not saved yet, or more than 4 files):\n" +
                            u"\n".join(u"  - " + n for n in left_out), title=TITLE)

    note = u""
    if morning is not None:
        note += (u"\n\nReopen at %02d:%02d on %s: " % (morning["hour"], morning["minute"], storage.once_at(morning).strftime("%d/%m/%Y")) +
                 u", ".join(clean_name(m) for m in storage.models(morning)) + u".")
    if missed.other_revit_running():
        note += (u"\n\nNote: ANOTHER Revit window is open. The app only syncs the files in this window. "
                u"Sync / close the other window first, or the PC will still rest when this window closes.")
    if not forms.alert(u"Start?\n\n" + u"\n".join(u"  - " + it["name"] for it in picked) +
                       u"\n\nAfter the sync: Revit closes, then the PC will " +
                       (u"Shut down" if mode == endofday.SHUTDOWN else mode) +
                       u" after a 60-second countdown (with Cancel).\nIf a sync fails: the app saves the local copy and leaves Revit open, and the PC still rests (" + (endofday.HIBERNATE if mode == endofday.SHUTDOWN else mode) + u")." +
                       note, title=TITLE, yes=True, no=True):
        if morning is not None:
            waketask.remove_schedule(morning["id"])  # cancelled: no morning schedule either
        return

    # 4. sync, then close Revit and rest
    ok, err = endofday.run(__revit__, list(picked))  # noqa: F821
    if not ok:
        # approved 14/12: save local (done in run), keep Revit open, still Sleep (never Shut down)
        endofday.launch_rest(mode, 60, failed=True)
        forms.alert(u"Some files FAILED to sync:\n\n" + err +
                    u"\n\nThe app saved the local copies and left Revit open. The PC will rest in 60 seconds "
                    u"(click Cancel in the countdown window if you are still here).\n"
                    u"The report opens the next time the PC wakes. Please sync the failed files again.", title=TITLE)
        return
    endofday.launch_rest(mode, 60)
    endofday.exit_revit(__revit__)  # noqa: F821


if __name__ == "__main__":
    main()
