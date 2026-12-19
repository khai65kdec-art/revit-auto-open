# -*- coding: utf-8 -*-
"""Sync xong thì nghỉ máy: Sync with Central các file đang mở, đóng Revit,
đếm ngược 60 giây (có nút Hủy) rồi cho máy Hibernate / Sleep / Shut down."""
__title__ = "Sync &\nSleep"
__author__ = "Nguyen Sy Khai (ARC)"

import autoopen  # first: loads the .NET assemblies the app needs
from autoopen import storage, waketask, endofday, missed

from pyrevit import forms, script
from System import Environment

TITLE = "Revit Auto Open - Sync xong thì nghỉ máy"


class Item(forms.TemplateListItem):
    @property
    def name(self):
        it = self.item
        how = u"Sync with Central" if it["workshared"] else (u"Lưu (Save) - có thay đổi" if it["modified"]
                                                           else u"Lưu (Save)")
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
        self.tb_files.Text = u"Máy sẽ tự thức dậy và mở lại, mỗi file một Revit:\n" + u"\n".join(u"  - " + n for n in names)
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
        self.tb_when.Text = (u"Mở lại lúc %s ngày %s" % (at.strftime("%H:%M"), at.strftime("%d/%m/%Y"))) if ok \
            else u"Hãy chọn một giờ trong tương lai."

    def ok_click(self, sender, e):
        at = self._read()
        self.date, self.hour, self.minute = at.date(), at.hour, at.minute
        self.choice = "set"
        self.Close()

    def cancel_click(self, sender, e):
        self.Close()


def main():
    app = __revit__.Application  # noqa: F821 (pyRevit built-in)
    all_items = endofday.candidates(app)
    if not all_items:
        forms.alert(u"Không có file dự án nào đang mở trong cửa sổ Revit này.", title=TITLE)
        return
    # 1. which files (default: every workshared file + every file with unsaved changes)
    choices = [Item(it, checked=it["workshared"] or it["modified"]) for it in all_items]
    picked = forms.SelectFromList.show(choices, title=u"1/3  Chọn file cần Sync / Lưu", multiselect=True,
                                       button_name=u"Tiếp tục", width=620, height=420)
    if not picked:
        return
    skipped = [it for it in all_items if it not in picked and it["modified"]]
    if skipped:
        forms.alert(u"File này có thay đổi chưa lưu nhưng bạn không chọn:\n" +
                    u"\n".join(u"  - " + it["name"] for it in skipped) +
                    u"\n\nRevit sẽ hỏi lưu khi đóng, nên máy sẽ không nghỉ. Hãy chọn file đó, "
                    u"hoặc tự lưu / đóng nó rồi bấm lại.", title=TITLE)
        return

    # 2. Sleep or Shut down
    waketask.migrate()
    active = [s for s in storage.list_all() if storage.is_active(s) and not s.get("test_only")]
    pick = forms.alert(u"2/3  Sync xong thì máy làm gì?\n\n"
                       u"Hibernate: giống nút nguồn của máy bạn, lịch hẹn vẫn tự mở file đúng giờ (nên chọn).\n"
                       u"Sleep: lịch hẹn cũng tự mở file.\n"
                       u"Shut down: máy tắt hẳn, lịch hẹn KHÔNG chạy được.",
                       title=TITLE, options=[u"Hibernate (nên chọn)", u"Sleep", u"Shut down", u"Hủy"])
    if not pick or pick == u"Hủy":
        return
    mode = {u"Shut down": endofday.SHUTDOWN, u"Sleep": endofday.SLEEP}.get(pick, endofday.HIBERNATE)
    if mode == endofday.SHUTDOWN and active:
        if not forms.alert(u"Bạn đang có %d lịch hẹn mở file. Shut down thì máy KHÔNG tự bật lại được, "
                           u"lịch sẽ không chạy đúng giờ.\n\nVẫn Shut down?" % len(active),
                           title=TITLE, yes=True, no=True):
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
                forms.alert(u"Không tạo được lịch mở lại: " + str(ex) + u"\n\nApp sẽ không Sync. Hãy thử lại.",
                            title=TITLE)
                return
            if morning is None or left_out:
                forms.alert(u"Các file này không hẹn mở lại được (file chưa lưu, hoặc quá 4 file):\n" +
                            u"\n".join(u"  - " + n for n in left_out), title=TITLE)

    note = u""
    if morning is not None:
        note += (u"\n\nMở lại lúc %02d:%02d ngày %s: " % (morning["hour"], morning["minute"], storage.once_at(morning).strftime("%d/%m/%Y")) +
                 u", ".join(clean_name(m) for m in storage.models(morning)) + u".")
    if missed.other_revit_running():
        note += (u"\n\nLưu ý: đang có cửa sổ Revit KHÁC mở. App chỉ Sync các file của cửa sổ này; "
                u"hãy Sync / đóng cửa sổ kia trước, nếu không máy vẫn nghỉ khi cửa sổ này đóng.")
    if not forms.alert(u"Bắt đầu?\n\n" + u"\n".join(u"  - " + it["name"] for it in picked) +
                       u"\n\nSync xong: Revit tự đóng, rồi máy " +
                       (u"tắt hẳn (Shut down)" if mode == endofday.SHUTDOWN else mode) +
                       u" sau 60 giây đếm ngược (có nút Hủy).\nNếu Sync lỗi: app lưu bản local, Revit để nguyên (không đóng), máy vẫn nghỉ (" + (endofday.HIBERNATE if mode == endofday.SHUTDOWN else mode) + u")." +
                       note, title=TITLE, yes=True, no=True):
        if morning is not None:
            waketask.remove_schedule(morning["id"])  # cancelled: no morning schedule either
        return

    # 4. sync, then close Revit and rest
    ok, err = endofday.run(__revit__, list(picked))  # noqa: F821
    if not ok:
        # approved 14/12: save local (done in run), keep Revit open, still Sleep (never Shut down)
        endofday.launch_rest(mode, 60, failed=True)
        forms.alert(u"Có file Sync LỖI:\n\n" + err +
                    u"\n\nApp đã lưu bản local, Revit để nguyên. Máy sẽ nghỉ sau 60 giây "
                    u"(bấm Hủy ở cửa sổ đếm ngược nếu bạn còn ngồi đây).\n"
                    u"Lần tới máy dậy sẽ mở báo cáo, hãy Sync lại file lỗi.", title=TITLE)
        return
    endofday.launch_rest(mode, 60)
    endofday.exit_revit(__revit__)  # noqa: F821


if __name__ == "__main__":
    main()
