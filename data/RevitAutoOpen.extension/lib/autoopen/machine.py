# -*- coding: utf-8 -*-
"""Checks whether this PC can wake itself on a timer. Works on any Windows language."""
import re

from autoopen import waketask


def can_sleep_s3():
    """True / False, or None if unknown."""
    try:
        import ctypes
        buf = ctypes.create_string_buffer(128)
        if ctypes.windll.powrprof.GetPwrCapabilities(buf):
            b = buf.raw[5]
            return (b if isinstance(b, int) else ord(b)) != 0  # SystemS3
    except Exception:
        pass
    return None


def wake_timers_on():
    """Allow wake timers (plugged in). True / False, or None if unknown."""
    try:
        # The last two hex numbers are the AC and DC values (labels are translated, numbers are not).
        _, out = waketask.run("powercfg.exe", "/q SCHEME_CURRENT SUB_SLEEP RTCWAKE", 10000)
        m = re.findall(r"0x[0-9a-fA-F]{8}", out)
        if len(m) >= 2:
            return int(m[-2], 16) == 1
    except Exception:
        pass
    return None


def fix_wake_timers():
    """Turns on wake timers for the current power plan as the normal user
    (no admin prompt). Returns True if wake timers are on afterwards."""
    try:
        waketask.run("powercfg.exe", "/SETACVALUEINDEX SCHEME_CURRENT SUB_SLEEP RTCWAKE 1", 10000)
        waketask.run("powercfg.exe", "/SETACTIVE SCHEME_CURRENT", 10000)
    except Exception:
        pass
    return wake_timers_on() is True


def last_wake():
    try:
        _, out = waketask.run("powercfg.exe", "/lastwake", 10000)
        return out.strip()
    except Exception as ex:
        return str(ex)


BUTTON_TEXT = {0: u"Do nothing", 1: u"Sleep", 2: u"Hibernate", 3: u"Shut down", 4: u"Turn off the display"}


def power_button_action():
    """What the physical power button does when plugged in (0-4), or None."""
    try:
        _, out = waketask.run("powercfg.exe", "/q SCHEME_CURRENT SUB_BUTTONS PBUTTONACTION", 10000)
        m = re.findall(r"0x[0-9a-fA-F]{8}", out)
        if len(m) >= 2:
            return int(m[-2], 16)
    except Exception:
        pass
    return None


def fast_startup_on():
    """True / False, or None if unknown (registry HiberbootEnabled)."""
    try:
        _, out = waketask.run("reg.exe", r'query "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Power" /v HiberbootEnabled', 10000)
        m = re.search(r"HiberbootEnabled\s+REG_DWORD\s+0x([0-9a-fA-F]+)", out)
        if m:
            return int(m.group(1), 16) == 1
    except Exception:
        pass
    return None
