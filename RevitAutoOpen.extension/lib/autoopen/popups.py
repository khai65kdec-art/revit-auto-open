# -*- coding: utf-8 -*-
"""Closes known blocking pop-ups while nobody is at the PC.

Some pop-ups (e.g. "Communication Error - You do not have sufficient
privileges...") come back several times and are not always reported through
the Revit API. This watcher runs on a background thread, looks for top-level
windows of THIS Revit process with one of the titles below, and closes them
(same as pressing Close / X). It stops by itself after the model has opened."""
import datetime

from autoopen import storage

# Window titles to close. Only harmless error / info boxes belong here.
TITLES = [u"Communication Error", u"Elements Lost on Import"]
KNOWN_TEXT = {u"Communication Error": u"You do not have sufficient privileges to complete this action.",
              u"Elements Lost on Import": u"Some elements were lost during import. ActiveX® and some "
                                          u"proprietary components cannot be imported."}

WM_CLOSE = 0x0010
_state = {"timer": None, "until": None, "closed": 0}


def _api():
    import ctypes
    u32 = ctypes.windll.user32
    u32.FindWindowExW.restype = ctypes.c_void_p
    u32.FindWindowExW.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_wchar_p]
    u32.GetWindowThreadProcessId.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]
    u32.PostMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_void_p, ctypes.c_void_p]
    u32.IsWindowVisible.argtypes = [ctypes.c_void_p]
    return ctypes, u32


def close_known_popups():
    """One pass. Returns how many windows were closed."""
    from System.Diagnostics import Process
    ctypes, u32 = _api()
    me = Process.GetCurrentProcess().Id
    n = 0
    for title in TITLES:
        h = None
        while True:
            h = u32.FindWindowExW(None, h, None, title)
            if not h:
                break
            pid = ctypes.c_ulong(0)
            u32.GetWindowThreadProcessId(h, ctypes.byref(pid))
            if pid.value == me and u32.IsWindowVisible(h):
                u32.PostMessageW(h, WM_CLOSE, None, None)
                n += 1
                storage.log("Pop-up closed by watcher: " + title)
                try:
                    from autoopen import report
                    report.add(title, KNOWN_TEXT.get(title, u""), report.AUTO, u"Close")
                except Exception:
                    pass
    _state["closed"] += n
    return n


def start(minutes=240):
    """Check every 2 seconds, for at most `minutes`."""
    if _state["timer"] is not None:
        return
    from System import TimeSpan
    from System.Threading import Timer, TimerCallback
    _state["until"] = datetime.datetime.now() + datetime.timedelta(minutes=minutes)

    def tick(_):
        try:
            if datetime.datetime.now() > _state["until"]:
                stop()
                return
            close_known_popups()
        except Exception as ex:
            storage.log("Pop-up watcher error: " + str(ex))
            stop()

    _state["timer"] = Timer(TimerCallback(tick), None, TimeSpan.FromSeconds(2), TimeSpan.FromSeconds(2))
    storage.log("Pop-up watcher: on.")


def stop_after(minutes):
    """After the model is open: keep watching a little longer, then stop."""
    _state["until"] = datetime.datetime.now() + datetime.timedelta(minutes=minutes)


def stop():
    t = _state["timer"]
    _state["timer"] = None
    if t is not None:
        try:
            t.Dispose()
        except Exception:
            pass
        storage.log("Pop-up watcher: off (closed " + str(_state["closed"]) + " pop-up(s)).")
        try:
            from autoopen import report
            report.refresh()
        except Exception:
            pass
