# -*- coding: utf-8 -*-
"""Kiểm tra máy có tự thức dậy từ Sleep bằng hẹn giờ được không."""
__title__ = "Kiểm tra\nmáy"
__author__ = "Nguyen Sy Khai (ARC)"

import autoopen  # first: loads the .NET assemblies the app needs
from autoopen import machine, waketask, storage

from pyrevit import forms

TITLE = "Revit Auto Open - Kiểm tra máy"
OK, BAD, UNKNOWN = u"✔", u"✘", u"?"


def mark(v):
    return OK if v is True else (BAD if v is False else UNKNOWN)


def report():
    s3 = machine.can_sleep_s3()
    wt = machine.wake_timers_on()
    waketask.migrate()
    active = [s for s in storage.list_all() if storage.is_active(s) and waketask.exists(s["id"])]
    task = len(active)
    lines = [
        mark(s3) + u"  Máy hỗ trợ Sleep (S3)" +
        (u"" if s3 is not False else u"\n     → Máy này không có Sleep thường. Nhờ IT kiểm tra (Modern Standby không hẹn giờ đánh thức được)."),
        mark(wt) + u"  Cho phép hẹn giờ đánh thức (Allow wake timers)" +
        (u"" if wt is not False else u"\n     → Bấm 'Sửa giúp tôi'. Nếu vẫn không được, nhờ IT bật: Power Options > Sleep > Allow wake timers = Enable."),
        (OK if task else u"–") + u"  Lịch Revit " + storage.revit_version() + u": " + (u"%d lịch đang bật" % task if task else u"chưa hẹn"),
    ]
    btn = machine.power_button_action()
    if btn is not None:
        name = machine.BUTTON_TEXT.get(btn, str(btn))
        lines.append((OK if btn in (1, 2) else u"⚠") + u"  Nút nguồn trên thùng máy: " + name +
                     (u"" if btn in (1, 2, 0, 4) else
                      u"\n     → Bấm nút nguồn là máy tắt hẳn, lịch không chạy. Hãy đặt nút nguồn = Hibernate hoặc Sleep."))
    fs = machine.fast_startup_on()
    if fs:
        lines.append(u"ℹ  Fast Startup đang bật: Shut down = tắt hẳn (không tự bật lại được).")
    return s3, wt, u"\n".join(lines)


def last_night_text():
    """Power events of the last 24 h, newest last."""
    import datetime
    from autoopen import missed
    try:
        rows = []
        for e in missed.read_events(24):
            d = missed.describe(e)
            if d:
                rows.append(e["time"].strftime("%d/%m %H:%M") + u"   " + d[1])
        return u"Nhật ký Windows 24 giờ qua:\n\n" + (u"\n".join(rows[-25:]) or u"(không có sự kiện nào)")
    except Exception as ex:
        return u"Không đọc được nhật ký Windows: " + str(ex)


def main():
    s3, wt, text = report()
    options = ([u"Sửa giúp tôi"] if wt is False else []) + [u"Đêm qua máy làm gì?", u"Lần thức gần nhất", u"Đóng"]
    pick = forms.alert(text, title=TITLE, options=options,
                       footer=u"v" + autoopen.VERSION + u" · " + autoopen.AUTHOR + u" (" + autoopen.AUTHOR_SHORT + u")")
    if pick == u"Sửa giúp tôi":
        if machine.fix_wake_timers():
            forms.alert(u"Đã bật 'Allow wake timers'. Máy đã sẵn sàng.", title=TITLE)
        else:
            forms.alert(u"Máy công ty chặn thay đổi này.\nNhờ IT bật giúp: Power Options > Change advanced power settings > "
                        u"Sleep > Allow wake timers = Enable (Plugged in).", title=TITLE)
    elif pick == u"Đêm qua máy làm gì?":
        forms.alert(last_night_text(), title=TITLE)
    elif pick == u"Lần thức gần nhất":
        forms.alert(machine.last_wake() or u"(không có thông tin)", title=TITLE)


if __name__ == "__main__":
    main()
