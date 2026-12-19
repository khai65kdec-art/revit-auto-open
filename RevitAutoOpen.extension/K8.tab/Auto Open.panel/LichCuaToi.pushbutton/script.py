# -*- coding: utf-8 -*-
"""Xem các lịch đã hẹn, xóa lịch, tắt tất cả, hoặc xem báo cáo / nhật ký."""
__title__ = "Lịch\ncủa tôi"
__author__ = "Nguyen Sy Khai (ARC)"

import os

import autoopen  # first: loads the .NET assemblies the app needs
from autoopen import storage, waketask, model, report

from pyrevit import forms, script

TITLE = "Revit Auto Open - Lịch của tôi"


def last_log_lines(n=5):
    p = storage.log_path()
    if not os.path.isfile(p):
        return u"(chưa có)"
    import io
    with io.open(p, "r", encoding="utf-8-sig", errors="replace") as f:
        lines = [l.rstrip() for l in f.readlines() if l.strip()]
    return u"\n".join(lines[-n:])


def schedules():
    """Real schedules (not the test runs), soonest first."""
    return [s for s in storage.list_all() if not s.get("test_only")]


def state_text(s):
    if storage.is_active(s) and waketask.exists(s["id"]):
        return u"Đang bật" + (u"" if s.get("repeat") else u" · tự tắt sau khi chạy")
    if storage.is_active(s):
        return u"Lỗi: không thấy lịch trong Windows, hãy xóa và hẹn lại"
    if s.get("enabled") is False and s.get("last_run_date"):
        return u"Đã chạy xong"
    return u"Đã tắt / đã qua"


def short(s):
    """'07:30 ngày 15/12/2026 (một lần) · Model_A, B' for the delete list."""
    return storage.when_text(s) + u"  ·  " + storage.names_text(s)


def describe(i, s):
    files = u"\n".join(u"      - %s (%s)" % (m.get("display_name") or u"?", model.kind_text(m.get("kind")))
                       for m in storage.models(s))
    k = storage.instances(s)
    return (u"%d. %s\n" % (i + 1, storage.when_text(s)) + files + u"\n" +
            (u"      Cách mở: %d Revit song song\n" % k if k > 1 else u"") +
            u"      Trạng thái: " + state_text(s))


def delete_some(items):
    labels = [u"%d. %s" % (i + 1, short(s)) for i, s in enumerate(items)]
    picked = forms.SelectFromList.show(labels, title=u"Chọn lịch muốn xóa", multiselect=True,
                                       button_name=u"Xóa lịch đã chọn")
    if not picked:
        return
    chosen = [s for s, l in zip(items, labels) if l in picked]
    if not chosen:
        return
    if not forms.alert(u"Xóa %d lịch này?\n\n" % len(chosen) + u"\n".join(short(s) for s in chosen),
                       title=TITLE, yes=True, no=True):
        return
    for s in chosen:
        waketask.remove_schedule(s["id"])
    forms.alert(u"Đã xóa %d lịch." % len(chosen), title=TITLE)


WEEKDAYS = [u"T2", u"T3", u"T4", u"T5", u"T6", u"T7", u"CN"]  # Python weekday() order


def clean_name(m):
    """'Model_A (ACC / BIM 360)' once, without the kind repeated."""
    n = m.get("display_name") or u"?"
    for tail in (u" (ACC / BIM 360)", u" (ACC)"):
        while n.endswith(tail):
            n = n[:-len(tail)]
    return n


def day_text(s):
    if s.get("repeat"):
        days = s.get("days") or []  # 0 = Sunday
        names = [WEEKDAYS[(d - 1) % 7] for d in sorted(days, key=lambda d: (d - 1) % 7)]
        txt = names[0] + u"–" + names[-1] if days == [1, 2, 3, 4, 5] else u", ".join(names)
        n = storage.next_due(s)
        return txt + (u"\n(tới: %s %s)" % (WEEKDAYS[n.weekday()], n.strftime("%d/%m")) if n else u"")
    d = storage.once_at(s)
    return u"%s %s" % (WEEKDAYS[d.weekday()], d.strftime("%d/%m/%Y"))


def row_state(s):
    if storage.is_active(s) and waketask.exists(s["id"]):
        return u"Đang bật"
    if storage.is_active(s):
        return u"Lỗi: không thấy trong Windows, hãy xóa và hẹn lại"
    return u"Đã tắt"


def summary(shown):
    nxt = [n for n in (storage.next_due(s) for s in shown) if n]
    if not shown:
        return (u"Chưa có lịch nào sắp tới cho Revit " + storage.revit_version() +
                u".\nMở file cần hẹn, rồi bấm 'Hẹn giờ mở file này' (hoặc dùng Sync & Sleep).")
    txt = u"Lịch sắp tới: %d" % len(shown)
    if nxt:
        n = min(nxt)
        txt += u"   ·   Lần mở tới: %s %s %s" % (n.strftime("%H:%M"), WEEKDAYS[n.weekday()], n.strftime("%d/%m"))
    else:
        txt += u"   ·   Tất cả đang tắt"
    return txt


class ScheduleTable(forms.WPFWindow):
    HEAD = [u"Chọn", u"Giờ", u"Ngày", u"File", u"Cách mở", u"Trạng thái"]
    WIDTHS = [48, 56, 120, 270, 70, 112]

    def __init__(self, xaml):
        forms.WPFWindow.__init__(self, xaml)
        self.tb_footer.Text = u"v" + autoopen.VERSION + u" · " + autoopen.AUTHOR + u" (" + autoopen.AUTHOR_SHORT + u")"
        self.refresh()

    def refresh(self):
        from System.Windows import GridLength, Thickness, FontWeights, TextWrapping, VerticalAlignment
        from System.Windows.Controls import ColumnDefinition, RowDefinition, TextBlock, CheckBox, Border, Grid
        from System.Windows.Media import SolidColorBrush, Color
        self.shown = [s for s in storage.list_all() if storage.is_shown(s)]
        self.tb_summary.Text = summary(self.shown)
        g = self.tbl
        g.Children.Clear(); g.RowDefinitions.Clear(); g.ColumnDefinitions.Clear()
        for w in self.WIDTHS:
            c = ColumnDefinition(); c.Width = GridLength(w); g.ColumnDefinitions.Add(c)
        line = SolidColorBrush(Color.FromRgb(0xEE, 0xEA, 0xF7))
        head_bg = SolidColorBrush(Color.FromRgb(0xF1, 0xED, 0xFB))

        def cell(r, c, content, bg=None):
            b = Border(); b.BorderBrush = line; b.BorderThickness = Thickness(0, 0, 0, 1)
            b.Padding = Thickness(6, 6, 6, 6)
            if bg is not None:
                b.Background = bg
            b.Child = content
            Grid.SetRow(b, r); Grid.SetColumn(b, c); g.Children.Add(b)

        def text(t, bold=False):
            tb = TextBlock(); tb.Text = t; tb.TextWrapping = TextWrapping.Wrap
            tb.VerticalAlignment = VerticalAlignment.Center
            if bold:
                tb.FontWeight = FontWeights.SemiBold
            return tb

        g.RowDefinitions.Add(RowDefinition())
        for c, h in enumerate(self.HEAD):
            cell(0, c, text(h, True), head_bg)
        self.boxes = []
        for i, s in enumerate(self.shown):
            r = i + 1
            g.RowDefinitions.Add(RowDefinition())
            cb = CheckBox(); cb.VerticalAlignment = VerticalAlignment.Center
            cb.Click += self.check_changed
            self.boxes.append(cb)
            cell(r, 0, cb)
            cell(r, 1, text(u"%02d:%02d" % (s["hour"], s["minute"]), True))
            cell(r, 2, text(day_text(s)))
            cell(r, 3, text(u"\n".join(clean_name(m) for m in storage.models(s))))
            k = storage.instances(s)
            cell(r, 4, text(u"%d Revit" % k))
            st = row_state(s)
            tb = text(st)
            if st == u"Đang bật":
                tb.Foreground = SolidColorBrush(Color.FromRgb(0x1B, 0x7F, 0x3B))
            elif st.startswith(u"Lỗi"):
                tb.Foreground = SolidColorBrush(Color.FromRgb(0xB0, 0x00, 0x20))
            cell(r, 5, tb)
        if not self.shown:
            g.RowDefinitions.Add(RowDefinition())
            cell(1, 0, text(u"(không có lịch nào sắp tới)"))
            Grid.SetColumnSpan(g.Children[g.Children.Count - 1], 6)
        self.bt_off.IsEnabled = any(storage.is_active(s) for s in self.shown)
        self.check_changed(None, None)

    def chosen(self):
        return [s for s, b in zip(self.shown, self.boxes) if b.IsChecked]

    def check_changed(self, sender, e):
        n = len(self.chosen())
        self.bt_delete.IsEnabled = n > 0
        self.bt_delete.Content = u"Xóa %d lịch đã chọn" % n if n else u"Xóa lịch đã chọn"

    def delete_click(self, sender, e):
        chosen = self.chosen()
        if not chosen or not forms.alert(u"Xóa %d lịch này?\n\n" % len(chosen) + u"\n".join(short(s) for s in chosen),
                                         title=TITLE, yes=True, no=True):
            return
        for s in chosen:
            waketask.remove_schedule(s["id"])
        self.refresh()

    def off_click(self, sender, e):
        active = [s for s in self.shown if storage.is_active(s)]
        if active and forms.alert(u"Tắt cả %d lịch đang bật? Máy sẽ không tự thức để mở file nữa." % len(active),
                                  title=TITLE, yes=True, no=True):
            for s in active:
                waketask.turn_off(s)
            self.refresh()

    def report_click(self, sender, e):
        path = report.latest_file()
        if not path:
            forms.alert(u"Chưa có báo cáo nào. Báo cáo được tạo sau mỗi lần app tự mở file.", title=TITLE)
            return
        from System.Diagnostics import Process, ProcessStartInfo
        psi = ProcessStartInfo(path)
        psi.UseShellExecute = True
        Process.Start(psi)

    def log_click(self, sender, e):
        p = storage.log_path()
        if not os.path.isfile(p):
            open(p, "a").close()
        from System.Diagnostics import Process
        Process.Start("notepad.exe", '"' + p + '"')

    def close_click(self, sender, e):
        self.Close()


def main():
    waketask.migrate()
    try:
        gone = storage.prune()
        if gone:
            storage.log("Old finished schedules removed: " + ", ".join(gone))
    except Exception:
        pass
    ScheduleTable(script.get_bundle_file("ui.xaml")).ShowDialog()


if __name__ == "__main__":
    main()
