# -*- coding: utf-8 -*-
"""Works out where the open model lives, so it can be opened again later."""
import os

from Autodesk.Revit.DB import ModelPathUtils

from autoopen import storage


def describe(doc, s):
    """Fills s with the model location. Returns None if OK, else a message."""
    s["region"] = s["project_guid"] = s["model_guid"] = None

    if doc.IsModelInCloud:
        cp = doc.GetCloudModelPath()
        s["kind"] = storage.CLOUD
        s["region"] = cp.Region
        s["project_guid"] = str(cp.GetProjectGUID())
        s["model_guid"] = str(cp.GetModelGUID())
        s["path"] = None
        s["display_name"] = doc.Title + u" (ACC / BIM 360)"
        return None

    if doc.IsWorkshared:
        central = ModelPathUtils.ConvertModelPathToUserVisiblePath(doc.GetWorksharingCentralModelPath())
        if not central:
            return u"Could not find the central file path of this model."
        s["kind"] = storage.SERVER if central.upper().startswith("RSN://") else storage.CENTRAL
        s["path"] = central
        s["display_name"] = central.replace("/", "\\").split("\\")[-1]
        return None

    if not doc.PathName:
        return u"This file has not been saved yet. Save it first, then set the timer."
    s["kind"] = storage.FILE
    s["path"] = doc.PathName
    s["display_name"] = os.path.basename(doc.PathName)
    return None


def kind_text(kind):
    return {
        storage.SERVER: u"Revit Server",
        storage.CENTRAL: u"Central file (network drive)",
        storage.CLOUD: u"ACC / BIM 360",
        storage.FILE: u"Normal file",
    }.get(kind, u"?")


def entry(doc):
    """(file dict for the schedule, None) or (None, message)."""
    d = {}
    problem = describe(doc, d)
    if problem:
        return None, problem
    return dict((k, d.get(k)) for k in storage.MODEL_KEYS), None


def open_project_entries(app):
    """All project files open in this Revit that can be scheduled."""
    out = []
    try:
        for doc in app.Documents:
            if doc.IsFamilyDocument or doc.IsLinked:
                continue
            m, problem = entry(doc)
            if m and storage.model_key(m) not in [storage.model_key(x) for x in out]:
                out.append(m)
    except Exception as ex:
        storage.log("Listing open files failed: " + str(ex))
    return out
