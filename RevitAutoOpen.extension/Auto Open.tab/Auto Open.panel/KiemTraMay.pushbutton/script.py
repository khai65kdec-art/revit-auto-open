# -*- coding: utf-8 -*-
"""Checks whether this PC can wake from Sleep on a timer."""
__title__ = "PC\nCheck"
__author__ = "Nguyen Sy Khai"

import autoopen  # first: loads the .NET assemblies the app needs
from autoopen import machine, waketask, storage

from pyrevit import forms

TITLE = "Revit Auto Open - PC Check"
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
        mark(s3) + u"  This PC supports Sleep (S3)" +
        (u"" if s3 is not False else u"\n     → This PC has no normal Sleep. Ask IT to check (Modern Standby cannot be woken by a timer)."),
        mark(wt) + u"  Allow wake timers" +
        (u"" if wt is not False else u"\n     → Click 'Fix it for me'. If that does not work, ask IT to set: Power Options > Sleep > Allow wake timers = Enable."),
        (OK if task else u"–") + u"  Revit " + storage.revit_version() + u" schedules: " + (u"%d on" % task if task else u"none"),
    ]
    btn = machine.power_button_action()
    if btn is not None:
        name = machine.BUTTON_TEXT.get(btn, str(btn))
        lines.append((OK if btn in (1, 2) else u"⚠") + u"  PC power button: " + name +
                     (u"" if btn in (1, 2, 0, 4) else
                      u"\n     → Pressing it shuts the PC down, so schedules will not run. Set it to Hibernate or Sleep."))
    fs = machine.fast_startup_on()
    if fs:
        lines.append(u"ℹ  Fast Startup is on: Shut down = fully off (the PC cannot turn itself back on).")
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
        return u"Windows log, last 24 hours:\n\n" + (u"\n".join(rows[-25:]) or u"(no events)")
    except Exception as ex:
        return u"Could not read the Windows log: " + str(ex)


def main():
    s3, wt, text = report()
    options = ([u"Fix it for me"] if wt is False else []) + [u"What did the PC do last night?", u"Last wake-up", u"Close"]
    pick = forms.alert(text, title=TITLE, options=options,
                       footer=u"v" + autoopen.VERSION + u" · " + autoopen.AUTHOR)
    if pick == u"Fix it for me":
        if machine.fix_wake_timers():
            forms.alert(u"'Allow wake timers' is now on. This PC is ready.", title=TITLE)
        else:
            forms.alert(u"This PC blocks the change.\nAsk IT to set: Power Options > Change advanced power settings > "
                        u"Sleep > Allow wake timers = Enable (Plugged in).", title=TITLE)
    elif pick == u"What did the PC do last night?":
        forms.alert(last_night_text(), title=TITLE)
    elif pick == u"Last wake-up":
        forms.alert(machine.last_wake() or u"(no information)", title=TITLE)


if __name__ == "__main__":
    main()
