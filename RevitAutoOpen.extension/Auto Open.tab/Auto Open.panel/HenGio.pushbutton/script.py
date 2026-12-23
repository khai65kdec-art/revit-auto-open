# -*- coding: utf-8 -*-
"""Sets a time for the PC to wake up and open the files that are open now."""
__title__ = "Set\nTimer"
__author__ = "Nguyen Sy Khai"

import os
import datetime

import autoopen  # first: loads the .NET assemblies the app needs
from autoopen import storage, waketask, model

from pyrevit import forms, script  # also loads WPF

from System import Environment, DateTime
from System.Windows import Visibility

uidoc = __revit__.ActiveUIDocument  # noqa: F821 (pyRevit built-in)
doc = uidoc.Document if uidoc else None

DAY_BOXES = ["d0", "d1", "d2", "d3", "d4", "d5", "d6"]  # index = weekday, 0 = Sunday


class ScheduleWindow(forms.WPFWindow):
    def __init__(self, xaml, s, open_entries=None):
        self.s = s
        self.models = storage.models(s)
        self.open_entries = open_entries or []
        self.ready = False
        self.test_requested = False
        self.ok = False
        forms.WPFWindow.__init__(self, xaml)

        self.header_sub.Text = u"Revit " + storage.revit_version() + u" · Your files are open when you arrive"
        self.footer.Text = u"v" + autoopen.VERSION + u" · " + autoopen.AUTHOR
        self.inst_wanted = storage.instances(s) if len(self.models) > 1 else int(s.get("instances") or 1)
        self._refresh_models()

        self.cb_hour.ItemsSource = ["%02d" % h for h in range(24)]
        self.cb_minute.ItemsSource = ["%02d" % m for m in range(0, 60, 5)]
        self.cb_hour.SelectedItem = "%02d" % s["hour"]
        self.cb_minute.SelectedItem = "%02d" % (s["minute"] - s["minute"] % 5)

        d = storage.once_at(s).date() if s.get("once_date") else storage.next_default_date(s["hour"], s["minute"])
        if d < datetime.date.today():
            d = storage.next_default_date(s["hour"], s["minute"])
        self.dp_date.SelectedDate = DateTime(d.year, d.month, d.day)
        for i, name in enumerate(DAY_BOXES):
            getattr(self, name).IsChecked = i in s["days"]

        self.cb_reuse.IsChecked = bool(s.get("reuse_local", True))
        self.tb_local.Text = s.get("local_folder") or ""
        self._update_local_card()

        self.ready = True
        self.rb_repeat.IsChecked = bool(s.get("repeat"))
        self.rb_once.IsChecked = not s.get("repeat")
        self._update_mode()

    # ---- file list ----
    def _refresh_models(self, select=None):
        self.lb_models.Items.Clear()
        for i, m in enumerate(self.models):
            self.lb_models.Items.Add(u"%d.  %s   ·  %s" % (i + 1, m.get("display_name") or u"?", model.kind_text(m.get("kind"))))
        if select is not None and 0 <= select < len(self.models):
            self.lb_models.SelectedIndex = select
        n = len(self.models)
        self.count_text.Text = u"%d/%d" % (n, storage.MAX_MODELS)
        self.bt_remove.IsEnabled = n > 1
        self.bt_up.IsEnabled = n > 1
        self.panel_inst.Visibility = Visibility.Visible if n > 1 else Visibility.Collapsed
        # 15/12/2026: always one Revit per file (2nd file in the same Revit crashed Revit)
        items = [u"%d Revit, 1 file each" % k for k in range(1, n + 1)]
        was_ready = self.ready
        self.ready = False
        self.cb_inst.ItemsSource = items
        self.cb_inst.SelectedIndex = max(0, n - 1)
        self.cb_inst.IsEnabled = False
        self.ready = was_ready
        self._update_inst_note()
        self._update_local_card()

    def _update_inst_note(self):
        k = (self.cb_inst.SelectedIndex + 1) if self.cb_inst.SelectedIndex >= 0 else 1
        self.inst_note.Text = (u"Each file opens in its own Revit window (2 files in the same Revit made Revit close). "
                               u"Each Revit uses its own RAM, starts 30 seconds after the previous one and has its own report.")

    def _update_local_card(self):
        workshared = any(m.get("kind") in (storage.SERVER, storage.CENTRAL) for m in self.models)
        self.card_local.Visibility = Visibility.Visible if workshared else Visibility.Collapsed
        if workshared:
            self.card_note.Visibility = Visibility.Collapsed
        else:
            self.card_note.Visibility = Visibility.Visible
            self.note_text.Text = (u"ACC / BIM 360 files: Revit manages the local copy itself." if
                                   all(m.get("kind") == storage.CLOUD for m in self.models)
                                   else u"No Revit Server / central files: opened directly, no local copy needed.")

    def add_open_click(self, sender, e):
        if sender is not None:  # a real click: read the Revit windows again (files may have been opened since)
            try:
                self.open_entries = open_in_all_windows()
            except Exception:
                pass
        keys = [storage.model_key(m) for m in self.models]
        new = [m for m in self.open_entries if storage.model_key(m) not in keys]
        if not new:
            forms.alert(u"No other open files to add.\nOpen a file (in any Revit window), then click again.\n"
                        u"If a Revit window was opened before the update, click pyRevit > Reload in it.",
                        title="Revit Auto Open")
            return
        room = storage.MAX_MODELS - len(self.models)
        if room <= 0:
            forms.alert(u"The list already has %d files. Remove one first." % storage.MAX_MODELS, title="Revit Auto Open")
            return
        self.models.extend(new[:room])
        self._refresh_models()
        if len(new) > room:
            forms.alert(u"Only %d file(s) added (maximum %d)." % (room, storage.MAX_MODELS), title="Revit Auto Open")

    def remove_click(self, sender, e):
        i = self.lb_models.SelectedIndex
        if i < 0:
            forms.alert(u"Select a file in the list first.", title="Revit Auto Open")
            return
        if len(self.models) <= 1:
            return
        del self.models[i]
        self._refresh_models(min(i, len(self.models) - 1))

    def up_click(self, sender, e):
        i = self.lb_models.SelectedIndex
        if i <= 0:
            return
        self.models[i - 1], self.models[i] = self.models[i], self.models[i - 1]
        self._refresh_models(i - 1)

    def inst_changed(self, sender, e):
        if self.ready and self.cb_inst.SelectedIndex >= 0:
            self.inst_wanted = self.cb_inst.SelectedIndex + 1
        self._update_inst_note()

    # ---- events ----
    def mode_changed(self, sender, e):
        if self.ready:
            self._update_mode()

    def _update_mode(self):
        repeat = bool(self.rb_repeat.IsChecked)
        self.panel_once.Visibility = Visibility.Collapsed if repeat else Visibility.Visible
        self.panel_days.Visibility = Visibility.Visible if repeat else Visibility.Collapsed

    def browse_click(self, sender, e):
        folder = forms.pick_folder()
        if folder:
            self.tb_local.Text = folder

    def save_click(self, sender, e):
        if self._collect(check_time=True):
            self.ok = True
            self.Close()

    def test_click(self, sender, e):
        if self._collect(check_time=False):
            self.ok = True
            self.test_requested = True
            self.Close()

    def _collect(self, check_time):
        s = self.s
        s["hour"] = int(self.cb_hour.SelectedItem or "7")
        s["minute"] = int(self.cb_minute.SelectedItem or "0")
        s["repeat"] = bool(self.rb_repeat.IsChecked)
        s["days"] = [i for i, name in enumerate(DAY_BOXES) if getattr(self, name).IsChecked]
        sd = self.dp_date.SelectedDate
        if sd is not None:
            s["once_date"] = "%04d-%02d-%02d" % (sd.Year, sd.Month, sd.Day)
        s["reuse_local"] = bool(self.cb_reuse.IsChecked)
        s["local_folder"] = self.tb_local.Text.strip() or None
        s["models"] = list(self.models)
        s["instances"] = (self.cb_inst.SelectedIndex + 1) if len(self.models) > 1 and self.cb_inst.SelectedIndex >= 0 else 1
        if check_time:
            if s["repeat"] and not s["days"]:
                forms.alert(u"Choose at least one day.", title="Revit Auto Open")
                return False
            if not s["repeat"] and storage.once_at(s) <= datetime.datetime.now():
                forms.alert(u"The time " + storage.once_at(s).strftime("%H:%M %d/%m") +
                            u" has already passed. Choose another time or date.", title="Revit Auto Open")
                return False
        return True


NIGHT = u"use Hibernate or Sleep, or the Sync & Sleep button.\nDo NOT Shut down, Sign out or Restart (the schedule will not run on time)."


def save_new(s, test=False):
    """Saves s as a NEW schedule (the others stay) with its own Windows tasks.
    test=True: only a test run 3 minutes from now. Returns the test time or None."""
    s["id"] = storage.new_id()
    if test:
        s["enabled"] = False  # only the test run; not a real schedule
        s["test_only"] = True
        storage.save(s)
        return waketask.create_test(s, 3)
    storage.save(s)
    try:
        waketask.create(s)
    except Exception:
        storage.delete(s["id"])  # no half-made schedule in the list
        raise
    storage.log("New schedule " + s["id"] + ": " + storage.when_text(s) + " - " + storage.names_text(s))
    return None


def open_in_all_windows():
    """Project files open in this Revit, then in the other Revit windows (same version)."""
    from autoopen import opendocs
    return opendocs.collect(__revit__.Application)  # noqa: F821


def main():
    open_entries = open_in_all_windows()
    current, problem = None, None
    if doc is not None and not doc.IsFamilyDocument:
        current, problem = model.entry(doc)
    if current is None and not open_entries:
        forms.alert(problem or u"Open the project file you want to schedule first (in any Revit window), "
                               u"then click this button again.", title="Revit Auto Open")
        return
    # v0.9: every save makes a NEW schedule (the others stay). Time and local
    # folder start from the last schedule made, files from this window.
    waketask.migrate()
    s = storage.default_schedule()
    saved = storage.list_all()
    if saved:
        last = max(saved, key=lambda x: x["id"])
        for k in ("hour", "minute", "repeat", "days", "reuse_local", "local_folder", "instances"):
            s[k] = last.get(k, s[k])
    first = current or open_entries[0]
    s["models"] = [first]
    s["enabled"] = True
    s["revit_exe"] = autoopen.revit_exe()
    if not s.get("local_folder"):
        s["local_folder"] = Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments)

    win = ScheduleWindow(script.get_bundle_file("ui.xaml"), s, open_entries)
    win.ShowDialog()
    if not win.ok:
        return

    try:
        at = save_new(s, win.test_requested)
        if win.test_requested:
            forms.alert(u"Test run set for " + at.strftime("%H:%M") + u".\n\n"
                        u"Now:\n"
                        u"1. Save / Sync your work, then close Revit.\n"
                        u"2. To rest the PC, " + NIGHT + u"\n"
                        u"3. Wait for the PC to wake up and open the file. See the result in 'My Schedule' > View reports.",
                        title="Revit Auto Open - test run")
        else:
            n = len([x for x in storage.list_all() if storage.is_active(x)])
            forms.alert(u"Schedule saved for " + storage.when_text(s) + u":\n" + storage.names_text(s, u"\n") + u"\n" +
                        (u"(You have %d schedules. See / delete them in 'My Schedule'.)\n" % n if n > 1 else u"") +
                        (u"(%d Revit side by side)\n" % storage.instances(s) if storage.instances(s) > 1 else u"") +
                        (u"" if s["repeat"] else u"The schedule turns itself off once the files are open.\n") + u"\n" +
                        u"At the end of the day: Save / Sync, close Revit, then " + NIGHT,
                        title="Revit Auto Open")
    except Exception as ex:
        storage.log("Saving schedule failed: " + str(ex))
        forms.alert(u"Could not save the schedule:\n" + str(ex), title="Revit Auto Open")


if __name__ == "__main__":
    main()
