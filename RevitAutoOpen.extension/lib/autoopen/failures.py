# -*- coding: utf-8 -*-
"""Revit errors met while the app opens a file (Revit's own error list,
the dialog with 'Expand >>').

Approved by the person (11/12/2026): for "One or more dimension references
are or have become invalid", write every dimension (ID, view, type) to the
report, then choose 'Delete Dimension(s)'. Warning "hatch regions ... with
unconnected boundaries" -> OK. Every other error is left alone.
Author: Nguyen Sy Khai"""
import traceback

from autoopen import storage, report

DIM_TEXT = "dimension references are or have become invalid"
TITLE = u"One or more dimension references are or have become invalid"
BUTTON = u"Expand, record the dimensions, then Delete Dimension(s)"

_state = {"handler": None, "app": None}


def _describe(doc, eid):
    """'ID 123 · Linear Dimension Style: 2.5mm · view: Level 1'"""
    from Autodesk.Revit.DB import ElementId
    parts = [u"ID " + str(eid)]
    try:
        el = doc.GetElement(eid)
        if el is not None:
            try:
                t = doc.GetElement(el.GetTypeId())
                tname = (t.FamilyName + u": " + t.Name) if t is not None else el.Name
            except Exception:
                tname = el.Name
            parts.append(tname or u"?")
            vid = el.OwnerViewId
            if vid is not None and vid != ElementId.InvalidElementId:
                v = doc.GetElement(vid)
                if v is not None:
                    parts.append(u"view: " + v.Name)
    except Exception:
        pass
    return u" · ".join(parts)


def is_dim_invalid(fm):
    try:
        return DIM_TEXT in (fm.GetDescriptionText() or "").lower()
    except Exception:
        return False


HATCH_TEXT = "hatch regions were found in the imported file with unconnected boundaries"
HATCH_TITLE = (u"One or more hatch regions were found in the imported file with unconnected boundaries. "
               u"These hatch regions will be ignored")


def is_hatch_warning(fm):
    try:
        from Autodesk.Revit.DB import FailureSeverity
        return (fm.GetSeverity() == FailureSeverity.Warning and
                HATCH_TEXT in (fm.GetDescriptionText() or "").lower())
    except Exception:
        return False


def handle(failures_accessor):
    """Resolves the approved failure. Returns True if something was resolved."""
    from Autodesk.Revit.DB import FailureResolutionType
    doc = failures_accessor.GetDocument()
    done = False
    for fm in list(failures_accessor.GetFailureMessages()):
        if is_hatch_warning(fm):
            # Same as pressing OK: the open hatch regions are skipped, nothing else changes.
            failures_accessor.DeleteWarning(fm)
            storage.log("Warning closed with OK: " + HATCH_TITLE)
            report.add(u"Warning", HATCH_TITLE + u".", report.AUTO, u"OK")
            done = True
            continue
        if not is_dim_invalid(fm):
            continue
        ids = list(fm.GetFailingElementIds())
        lines = [_describe(doc, i) for i in ids]
        text = (u"Deleted %d dimension(s):\n" % len(ids)) + u"\n".join(lines)
        if fm.HasResolutionOfType(FailureResolutionType.DeleteElements):
            fm.SetCurrentResolutionType(FailureResolutionType.DeleteElements)
            failures_accessor.ResolveFailure(fm)
            storage.log("Dimension error: deleted %d dim(s): %s" % (len(ids), "; ".join(lines)))
            report.add(TITLE, text, report.AUTO, BUTTON)
            done = True
        else:
            storage.log("Dimension error without 'Delete' choice, left for the person.")
            report.add(TITLE, u"There was no Delete Dimension(s) option, left for you.\n" + u"\n".join(lines),
                       report.LEFT, None)
    return done


def _on_failures(sender, args):
    try:
        from Autodesk.Revit.DB import FailureProcessingResult
        if handle(args.GetFailuresAccessor()):
            args.SetProcessingResult(FailureProcessingResult.ProceedWithCommit)
    except Exception:
        storage.log("Failure handler error:\n" + traceback.format_exc())


def start(app):
    """Only while the app is opening files."""
    stop()
    from System import EventHandler
    from Autodesk.Revit.DB.Events import FailuresProcessingEventArgs
    h = EventHandler[FailuresProcessingEventArgs](_on_failures)
    app.FailuresProcessing += h
    _state.update(handler=h, app=app)


def stop():
    if _state["handler"] is not None:
        try:
            _state["app"].FailuresProcessing -= _state["handler"]
        except Exception:
            pass
    _state.update(handler=None, app=None)
