# -*- coding: utf-8 -*-
"""Revit Auto Open (pyRevit edition).

Wakes the PC from Sleep at a chosen time, starts Revit and opens the chosen
model (Revit Server / file central: reuse local + Reload Latest; ACC / BIM 360;
normal file). Personal use, Sleep only, no admin rights needed.
"""
APP_NAME = "Revit Auto Open"
VERSION = "0.25"
AUTHOR = "Nguyen Sy Khai"
AUTHOR_SHORT = "ARC"

# pyRevit's startup engine on Revit 2025+ (.NET 8/10) does not load every
# .NET assembly by default; e.g. System.Diagnostics.Process lives in its own
# assembly there. Load what this app uses, so imports work in every engine.
try:
    import clr
    for _asm in ("System", "System.Diagnostics.Process", "System.ComponentModel.Primitives",
                 "System.Threading", "System.Threading.Timer",
                 "WindowsBase", "PresentationCore", "PresentationFramework", "System.Xaml"):
        try:
            clr.AddReference(_asm)
        except Exception:
            pass
except Exception:
    pass


def revit_exe():
    """Full path of the Revit.exe that is running now."""
    import os
    try:
        from System import AppDomain
        p = os.path.join(AppDomain.CurrentDomain.BaseDirectory, "Revit.exe")
        if os.path.isfile(p):
            return p
    except Exception:
        pass
    from System.Diagnostics import Process
    return Process.GetCurrentProcess().MainModule.FileName
