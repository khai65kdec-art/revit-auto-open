# -*- coding: utf-8 -*-
"""Checks GitHub for a newer version and installs it."""
__title__ = "Check for\nUpdates"
__author__ = "Nguyen Sy Khai"

import traceback

import autoopen  # first: loads the .NET assemblies the app needs
from autoopen import storage, updater

from pyrevit import forms

TITLE = "Revit Auto Open - Updates"
FOOTER = u"v" + autoopen.VERSION + u" · " + autoopen.AUTHOR


def with_bar(title, work):
    """Runs work(tick) with a progress bar that has a Cancel button."""
    with forms.ProgressBar(title=title, indeterminate=True, cancellable=True) as pb:
        def tick():
            pb.update_progress(0, 1)
            if pb.cancelled:
                raise updater.Cancelled()
        return work(tick)


def main():
    rel = with_bar(u"Checking GitHub...", updater.latest)
    if not updater.is_newer(rel["version"]):
        forms.alert(u"You have the latest version.\n\nInstalled: v%s\nOn GitHub: v%s" % (autoopen.VERSION, rel["version"]),
                    title=TITLE, footer=FOOTER, warn_icon=False)
        return
    text = u"Version %s is available. You have %s." % (rel["version"], autoopen.VERSION)
    if rel["notes"]:
        text += u"\n\n" + rel["notes"]
    text += u"\n\nRevit and your models stay open. Your schedules are kept."
    pick = forms.alert(text, title=TITLE, options=[u"Update now", u"Not now"], footer=FOOTER, warn_icon=False)
    if pick != u"Update now":
        return
    files = with_bar(u"Downloading v%s..." % rel["version"], lambda tick: updater.download(rel, tick))
    backup = updater.install(files)
    storage.log("Updated v%s -> v%s. Old files: %s" % (autoopen.VERSION, rel["version"], backup))
    forms.alert(u"Version %s is installed.\n\nWhen you close this message, pyRevit reloads. It takes a few seconds." % rel["version"],
                title=TITLE, warn_icon=False)
    from pyrevit.loader import sessionmgr
    sessionmgr.reload_pyrevit()


if __name__ == "__main__":
    try:
        main()
    except updater.Cancelled:
        pass
    except updater.UpdateError as ex:
        storage.log(u"Update failed: " + ex.args[0])
        forms.alert(u"No update was installed.\n\n" + ex.args[0] + u"\n\nManual download: " + updater.PAGE_URL,
                    title=TITLE, footer=FOOTER)
    except Exception:
        storage.log("Update error:\n" + traceback.format_exc())
        forms.alert(u"The update stopped because of an error. Details are in My Schedule > View log.", title=TITLE, footer=FOOTER)
