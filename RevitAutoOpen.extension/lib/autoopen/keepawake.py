# -*- coding: utf-8 -*-
"""When Windows wakes for a timer and nobody touches the PC, it goes back to
Sleep after about 2 minutes. This asks Windows to stay awake while the model
opens, and afterwards until someone uses the PC (or a time limit passes)."""
import datetime

from autoopen import storage

_POWER_REQUEST_CONTEXT_SIMPLE_STRING = 0x1
_SYSTEM_REQUIRED = 1
_EXECUTION_REQUIRED = 3

_state = {"handle": None, "until": None, "timer": None, "tick": None, "ctx": None}


def _api():
    import ctypes
    from ctypes import wintypes

    class REASON_CONTEXT(ctypes.Structure):
        # ULONG Version; DWORD Flags; union { struct {...} Detailed; LPWSTR SimpleReasonString; }
        _fields_ = [("Version", ctypes.c_ulong),
                    ("Flags", ctypes.c_ulong),
                    ("SimpleReasonString", ctypes.c_wchar_p),
                    ("Pad1", ctypes.c_void_p),   # pad to the size of the native union
                    ("Pad2", ctypes.c_void_p)]

    class LASTINPUTINFO(ctypes.Structure):
        _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]

    k32 = ctypes.windll.kernel32
    k32.PowerCreateRequest.restype = ctypes.c_void_p
    k32.PowerCreateRequest.argtypes = [ctypes.POINTER(REASON_CONTEXT)]
    k32.PowerSetRequest.argtypes = [ctypes.c_void_p, ctypes.c_int]
    k32.PowerClearRequest.argtypes = [ctypes.c_void_p, ctypes.c_int]
    k32.CloseHandle.argtypes = [ctypes.c_void_p]
    return ctypes, k32, ctypes.windll.user32, REASON_CONTEXT, LASTINPUTINFO


def _last_input_tick():
    try:
        ctypes, _, user32, _, LASTINPUTINFO = _api()
        info = LASTINPUTINFO()
        info.cbSize = ctypes.sizeof(LASTINPUTINFO)
        if user32.GetLastInputInfo(ctypes.byref(info)):
            return info.dwTime
    except Exception:
        pass
    return 0


def start(hours=4):
    try:
        if _state["handle"] is None:
            ctypes, k32, _, REASON_CONTEXT, _ = _api()
            ctx = REASON_CONTEXT()
            ctx.Version = 0
            ctx.Flags = _POWER_REQUEST_CONTEXT_SIMPLE_STRING
            ctx.SimpleReasonString = u"Revit Auto Open is opening a Revit model"
            h = k32.PowerCreateRequest(ctypes.byref(ctx))
            if not h or h == -1 or h == 0xFFFFFFFFFFFFFFFF:
                storage.log("KeepAwake: PowerCreateRequest failed.")
                return
            k32.PowerSetRequest(h, _SYSTEM_REQUIRED)
            k32.PowerSetRequest(h, _EXECUTION_REQUIRED)
            _state["handle"] = h
            _state["ctx"] = ctx  # keep the string alive
        _state["until"] = datetime.datetime.now() + datetime.timedelta(hours=hours)
        storage.log("KeepAwake: on (max until " + _state["until"].strftime("%H:%M") + ").")
    except Exception as ex:
        storage.log("KeepAwake error: " + str(ex))


def release_when_user_returns():
    """After the model is open: keep awake until the user is back, or until the limit.
    When the person is back, the report of this auto-open is shown."""
    if _state["until"] is None:
        _state["until"] = datetime.datetime.now() + datetime.timedelta(hours=4)
    from System import TimeSpan
    from System.Threading import Timer, TimerCallback
    _state["tick"] = _last_input_tick()

    def check(_):
        try:
            back = _last_input_tick() != _state["tick"]
            if back or datetime.datetime.now() > _state["until"]:
                stop()
                if back:
                    from autoopen import report
                    report.open_latest()
        except Exception:
            pass

    _state["timer"] = Timer(TimerCallback(check), None, TimeSpan.FromMinutes(1), TimeSpan.FromMinutes(1))


def stop():
    try:
        t = _state["timer"]
        _state["timer"] = None
        if t is not None:
            t.Dispose()
        h = _state["handle"]
        if h is not None:
            _, k32, _, _, _ = _api()
            k32.PowerClearRequest(h, _SYSTEM_REQUIRED)
            k32.PowerClearRequest(h, _EXECUTION_REQUIRED)
            k32.CloseHandle(h)
            _state["handle"] = None
            storage.log("KeepAwake: off.")
    except Exception:
        pass
