# -*- coding: utf-8 -*-
"""Updates the app from its latest GitHub release.

Only the app's own files are written. The tab keeps its name, and other panels
or buttons that someone added to this extension stay untouched. Schedules and
logs live in %APPDATA%\\RevitAutoOpen-pyRevit, so an update never touches them."""
import os
import re
import json

import clr
for _asm in ("System.Net.Http", "System.Net.Primitives", "System.Net.ServicePoint", "System.IO.Compression"):
    try:
        clr.AddReference(_asm)
    except Exception:
        pass  # part of another assembly in this .NET version

from System import Environment, TimeSpan
from System.IO import File, MemoryStream
from System.IO.Compression import ZipArchive
from System.Net import CredentialCache
from System.Net.Http import HttpClient, HttpClientHandler

import autoopen

REPO = "khai65kdec-art/revit-auto-open"
API_URL = "https://api.github.com/repos/" + REPO + "/releases/latest"
ZIP_URL = "https://codeload.github.com/" + REPO + "/zip/refs/tags/"
PAGE_URL = "https://github.com/" + REPO + "/releases/latest"

EXT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_ZIP_ROOT = "RevitAutoOpen.extension/"
_ZIP_PANEL = "Auto Open.tab/Auto Open.panel/"


class UpdateError(Exception):
    """Message is ready to show to the user."""


class Cancelled(Exception):
    pass


def parse_version(text):
    """'v1.2.3' -> (1, 2, 3); None when it is not a plain version number."""
    m = re.match(r"^v?(\d+(?:\.\d+){1,3})$", (text or "").strip())
    if not m:
        return None
    v = [int(x) for x in m.group(1).split(".")]
    while len(v) > 2 and v[-1] == 0:
        v.pop()
    return tuple(v)


def find_panel(ext=None):
    """The tab may be renamed (e.g. a custom .tab): find 'Auto Open.panel' in any tab."""
    ext = ext or EXT
    for d in os.listdir(ext):
        p = os.path.join(ext, d, "Auto Open.panel")
        if d.endswith(".tab") and os.path.isdir(p):
            return p
    return os.path.join(ext, "Auto Open.tab", "Auto Open.panel")


def _get(url, seconds, tick=None):
    """Bytes of url. tick() runs about 10 times a second and may raise Cancelled."""
    try:  # .NET Framework: make sure TLS 1.2 is allowed
        from System.Net import ServicePointManager, SecurityProtocolType
        ServicePointManager.SecurityProtocol = ServicePointManager.SecurityProtocol | SecurityProtocolType.Tls12
    except Exception:
        pass
    handler = HttpClientHandler()
    try:  # office proxies that ask for the Windows sign-in
        handler.DefaultProxyCredentials = CredentialCache.DefaultCredentials
    except Exception:
        pass
    http = HttpClient(handler)
    try:
        http.Timeout = TimeSpan.FromSeconds(seconds)
        http.DefaultRequestHeaders.TryAddWithoutValidation("User-Agent", "RevitAutoOpen-Updater")
        task = http.GetByteArrayAsync(url)
        while not task.Wait(100):
            if tick:
                tick()
        return task.Result
    except Cancelled:
        raise
    except Exception as ex:
        raise UpdateError(_reason(ex))
    finally:
        http.Dispose()


def _reason(ex):
    e = getattr(ex, "clsException", None) or ex
    while getattr(e, "InnerException", None) is not None:
        e = e.InnerException
    text = getattr(e, "Message", None) or str(e)
    if "404" in text:
        return u"GitHub has no release to download."
    if "403" in text or "429" in text:
        return u"GitHub refused the request (too many checks from this network, or the network blocks it). Try again in an hour."
    if "cancel" in text.lower():
        return u"GitHub did not answer in time. Check the internet connection."
    return u"Could not reach GitHub: " + text


def latest(tick=None):
    """{'tag', 'version', 'notes'} of the latest GitHub release."""
    from System.Text import Encoding
    rel = json.loads(Encoding.UTF8.GetString(_get(API_URL, 20, tick)))
    tag = rel.get("tag_name") or ""
    if parse_version(tag) is None:
        raise UpdateError(u"The latest release on GitHub has no normal version number (%s)." % tag)
    return {"tag": tag, "version": tag.lstrip("v"), "notes": english_notes(rel.get("body"))}


def english_notes(body, max_lines=10):
    """English part of the release notes (it comes first), without Markdown marks."""
    out = []
    for line in (body or u"").replace("\r", "").split("\n"):
        t = line.strip()
        if re.match(u"^(#+\\s*|\\*\\*)?Ti\u1ebfng Vi\u1ec7t", t) or (t == "---" and out):
            break
        t = re.sub(r"^#+\s*", "", t)
        t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
        t = t.replace("**", "").replace("`", "")
        t = re.sub(r"^[-*]\s+", u"\u2022 ", t)
        if t and t != "---" and t.lower() != "english":
            out.append(t)
    return u"\n".join(out[:max_lines] + ([u"..."] if len(out) > max_lines else []))


def is_newer(version, installed=None):
    return parse_version(version) > parse_version(installed or autoopen.VERSION)


def download(rel, tick=None):
    """Checked app files of the release: list of (path inside the extension, bytes)."""
    data = _get(ZIP_URL + rel["tag"], 180, tick)
    return read_zip(data, rel["version"])


def read_zip(data, version):
    files = []
    try:
        z = ZipArchive(MemoryStream(data))
        for entry in z.Entries:
            name = entry.FullName.partition("/")[2]  # drop "revit-auto-open-1.3/"
            if not name.startswith(_ZIP_ROOT) or name.endswith("/"):
                continue
            rel = name[len(_ZIP_ROOT):]
            if "\\" in rel or ":" in rel or ".." in rel.split("/"):
                raise UpdateError(u"The downloaded file is not valid. Nothing was changed.")
            stream, mem = entry.Open(), MemoryStream()
            stream.CopyTo(mem)
            stream.Dispose()
            files.append((rel, mem.ToArray()))
        z.Dispose()
    except UpdateError:
        raise
    except Exception:
        raise UpdateError(u"The downloaded file is damaged. Nothing was changed.")
    from System.Text import Encoding
    byname = dict(files)
    init = byname.get("lib/autoopen/__init__.py")
    m = re.search(r'^VERSION = "([^"]+)"', Encoding.UTF8.GetString(init) if init is not None else "", re.M)
    if "startup.py" not in byname or not m or parse_version(m.group(1)) != parse_version(version):
        raise UpdateError(u"The files on GitHub do not match version %s. Nothing was changed." % version)
    return files


def _layout(text):
    return re.findall(r"^\s*-\s*(\S.*?)\s*$", text, re.M)


def merge_layout(new, old, panel):
    """New button order + the buttons this PC has on top of it (e.g. a personal one)."""
    have = _layout(new)
    extra = [b for b in _layout(old) if b not in have and
             any(os.path.isdir(os.path.join(panel, b + k)) for k in (".pushbutton", ".pulldown", ".stack"))]
    if not extra:
        return new
    return new.rstrip() + "\n" + "".join("  - " + b + "\n" for b in extra)


def plan(files, ext):
    """Where each file goes on this PC: list of (target path, bytes)."""
    from System.Text import Encoding, UTF8Encoding
    panel = find_panel(ext)
    out = []
    for rel, data in files:
        if rel.startswith(_ZIP_PANEL):
            sub = rel[len(_ZIP_PANEL):]
            target = os.path.join(panel, *sub.split("/"))
            if sub == "bundle.yaml" and os.path.isfile(target):
                text = merge_layout(Encoding.UTF8.GetString(data), File.ReadAllText(target), panel)
                data = UTF8Encoding(False).GetBytes(text)
        elif ".tab/" in rel:
            target = os.path.join(os.path.dirname(panel), *rel.split("/")[1:])
            if os.path.isfile(target):
                continue  # keep the tab's own name and order
        else:
            target = os.path.join(ext, *rel.split("/"))
        out.append((target, data))
    return out


def backup_folder():
    return os.path.join(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData),
                        "RevitAutoOpen-pyRevit", "backup", "v" + autoopen.VERSION)


def install(files, ext=None, backup=None):
    """Backs up the files it replaces, then writes. Puts everything back on an error."""
    ext, backup = ext or EXT, backup or backup_folder()
    todo = plan(files, ext)
    old, done = {}, []
    try:
        for target, _ in todo:
            if os.path.isfile(target):
                old[target] = File.ReadAllBytes(target)
                copy = os.path.join(backup, os.path.relpath(target, ext))
                _makedirs(os.path.dirname(copy))
                File.WriteAllBytes(copy, old[target])
        for target, data in todo:
            _makedirs(os.path.dirname(target))
            done.append(target)
            File.WriteAllBytes(target, data)
    except Exception as ex:
        failed = False
        for target in done:
            try:
                if target in old:
                    File.WriteAllBytes(target, old[target])
                elif os.path.isfile(target):
                    File.Delete(target)
            except Exception:
                failed = True
        raise UpdateError(u"Could not write the new files: %s\n%s" % (
            ex, u"Some old files could not be put back. They are in:\n" + backup if failed
            else u"The old version was put back."))
    return backup


def _makedirs(d):
    if not os.path.isdir(d):
        os.makedirs(d)
