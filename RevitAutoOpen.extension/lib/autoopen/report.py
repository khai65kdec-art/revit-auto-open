# -*- coding: utf-8 -*-
"""Report of one auto-open: every pop-up that appeared, its text, and what
the app pressed (or that it was left for the user). Saved as HTML at once and
turned into a PDF with Microsoft Edge / Chrome (headless, already on the PC).

Saved in Documents\\Revit Auto Open - Bao cao\\."""
import os
import datetime
import threading

from System import Environment
from System.IO import File
from System.Text import Encoding

import autoopen
from autoopen import storage

_r = {"info": None, "events": [], "results": [], "current": None, "result": None,
      "html": None, "pdf": None, "lock": threading.Lock()}

# what the app did
AUTO = "auto"      # pressed a button by itself (approved list)
LEFT = "left"      # not pressed, waiting for the user
INFO = "info"      # nothing to press (just noted)


def folder():
    d = os.path.join(Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments), "Revit Auto Open - Bao cao")
    if not os.path.isdir(d):
        os.makedirs(d)
    return d


def begin(s, is_test, models=None, slot=(1, 1), late=None):
    """models: files this Revit opens; slot: (this Revit, how many Revit);
    late: missed.analyze() result when this is a late (catch-up) run."""
    now = datetime.datetime.now()
    models = models if models is not None else storage.models(s)
    _r["info"] = {
        "start": now,
        "models": [m.get("display_name") or u"?" for m in models],
        "paths": [m.get("path") or u"(ACC / BIM 360)" for m in models],
        "revit": storage.revit_version(),
        "pc": Environment.MachineName,
        "user": Environment.UserName,
        "test": is_test,
        "slot": slot,
        "late": late,
        "missed_only": False,
    }
    _r["events"] = []
    _r["results"] = []
    _r["current"] = None
    _r["result"] = None
    name = "BaoCao_" + now.strftime("%Y-%m-%d_%H%M") + ("_chay-thu" if is_test else "") + \
           ("_mo-bu" if late else "") + ("_Revit%d" % slot[0] if slot[1] > 1 else "")
    base = os.path.join(folder(), name)
    _r["html"] = base + ".html"
    _r["pdf"] = base + ".pdf"
    write_html()


def write_missed(s, analysis):
    """Report for a schedule that did not run at all (PC did not wake)."""
    due = analysis["due"]
    models = storage.models(s)
    _r["info"] = {
        "start": datetime.datetime.now(),
        "models": [m.get("display_name") or u"?" for m in models],
        "paths": [m.get("path") or u"(ACC / BIM 360)" for m in models],
        "revit": storage.revit_version(), "pc": Environment.MachineName, "user": Environment.UserName,
        "test": False, "slot": (1, 1), "late": analysis, "missed_only": True,
    }
    _r["events"] = []
    _r["results"] = []
    _r["current"] = None
    _r["result"] = {"ok": False, "duration": u"", "error": None, "end": datetime.datetime.now()}
    base = os.path.join(folder(), "BaoCao_" + due.strftime("%Y-%m-%d_%H%M") + "_KHONG-THUC")
    _r["html"] = base + ".html"
    _r["pdf"] = base + ".pdf"
    write_html()
    return make_pdf()


def set_current(name):
    _r["current"] = name


def model_done(name, ok, duration, error=None, done_text=None):
    if not active():
        return
    with _r["lock"]:
        _r["results"].append({"name": name, "ok": ok, "duration": duration, "error": error, "done_text": done_text,
                              "end": datetime.datetime.now()})
    write_html()


def active():
    return _r["info"] is not None


def add(title, text, action, button=None, when=None):
    """title: dialog title or id; text: full message; action: AUTO/LEFT/INFO."""
    if not active():
        return
    with _r["lock"]:
        _r["events"].append({"time": when or datetime.datetime.now(), "title": title or "", "text": text or "",
                             "action": action, "button": button or "", "model": _r["current"] or ""})
    write_html()


def finish(ok, duration, error=None, wait_pdf=False):
    if not active():
        return
    _r["result"] = {"ok": ok, "duration": duration, "error": error, "end": datetime.datetime.now()}
    write_html()
    if wait_pdf:
        make_pdf()
    else:
        make_pdf_async()


def begin_sync(names):
    """Report of an end-of-day Sync (button 'Sync & Sleep')."""
    now = datetime.datetime.now()
    _r["info"] = {
        "start": now, "models": list(names), "paths": [u"" for _ in names],
        "revit": storage.revit_version(), "pc": Environment.MachineName, "user": Environment.UserName,
        "test": False, "slot": (1, 1), "late": None, "missed_only": False, "sync": True,
    }
    _r["events"] = []
    _r["results"] = []
    _r["current"] = None
    _r["result"] = None
    base = os.path.join(folder(), "BaoCao_" + now.strftime("%Y-%m-%d_%H%M") + "_sync-cuoi-ngay")
    _r["html"] = base + ".html"
    _r["pdf"] = base + ".pdf"
    write_html()


def latest_pdf():
    return _r["pdf"] if _r["pdf"] and os.path.isfile(_r["pdf"]) else None


def latest_file():
    """Newest report in the folder (PDF, else HTML), for the 'Xem báo cáo' button."""
    try:
        d = folder()
        files = [os.path.join(d, f) for f in os.listdir(d) if f.startswith("BaoCao_")]
        if not files:
            return None
        files.sort(key=os.path.getmtime, reverse=True)
        newest = os.path.splitext(files[0])[0]
        return newest + ".pdf" if os.path.isfile(newest + ".pdf") else newest + ".html"
    except Exception:
        return None


# ---------------- HTML ----------------

def _e(t):
    return (u"%s" % t).replace(u"&", u"&amp;").replace(u"<", u"&lt;").replace(u">", u"&gt;").replace(u"\n", u"<br>")


_ACTION_TEXT = {AUTO: u"App tự bấm", LEFT: u"KHÔNG bấm – để bạn tự xử lý", INFO: u"Ghi nhận"}


def _late_block(i):
    a = i.get("late")
    if not a:
        return u""
    due = a["due"]
    if i.get("missed_only"):
        head = (u"Lịch hẹn lúc <b>" + due.strftime("%H:%M %d/%m/%Y") + u"</b> đã KHÔNG chạy, file chưa được mở.")
    else:
        head = (u"Lịch hẹn lúc <b>" + due.strftime("%H:%M %d/%m/%Y") + u"</b> không chạy đúng giờ. "
                u"App <b>mở bù</b> lúc " + i["start"].strftime("%H:%M") + u" (sau khi bạn đăng nhập).")
    # mark the planned time inside the timeline
    tl = [(t, _e(txt), False) for t, txt in a.get("timeline", [])]
    tl.append((due, u"<b>Giờ hẹn mở file</b>", True))
    tl.sort(key=lambda r: r[0])
    rows = u"".join(u"<tr%s><td>%s</td><td>%s</td></tr>" % (
        u" class='due'" if d else u"", t.strftime("%d/%m %H:%M:%S"), txt) for t, txt, d in tl)
    return (u"<div class='late'><div class='lh'>" + head + u"</div>"
            u"<div><b>Nguyên nhân:</b> " + _e(a.get("cause") or u"?") + u"</div>"
            u"<div><b>Cần làm:</b> " + _e(a.get("hint") or u"") + u"</div></div>"
            u"<h3>Máy đã làm gì (nhật ký Windows)</h3>"
            u"<table class='ev tl'><tr><th style='width:120px'>Lúc</th><th>Sự kiện</th></tr>" +
            (rows or u"<tr><td colspan='2' class='none'>Không có sự kiện nào.</td></tr>") + u"</table>")


def build_html():
    i = _r["info"]
    res = _r["result"]
    with _r["lock"]:
        events = list(_r["events"])
        results = list(_r["results"])
    n_auto = len([e for e in events if e["action"] == AUTO])
    n_left = len([e for e in events if e["action"] == LEFT])
    n_files = len(i["models"])
    n_ok = len([r for r in results if r["ok"]])
    multi = n_files > 1

    sync = bool(i.get("sync"))
    verb = u"Sync" if sync else u"Mở"
    if i.get("missed_only"):
        status, scls = u"KHÔNG tự mở file: máy không thức đúng giờ", "bad"
    elif res is None:
        status, scls = u"Đang %s… (%d/%d file xong)" % (u"sync" if sync else u"mở", len(results), n_files), "run"
    elif res["ok"]:
        status, scls = u"%s xong %d/%d file sau %s" % (verb, n_ok, n_files, res["duration"]), "ok"
        if sync:
            status += u". Revit đóng, máy nghỉ sau 60 giây đếm ngược"
    else:
        status, scls = u"Có file KHÔNG %s được (%d/%d file OK, sau %s)" % (
            u"sync" if sync else u"mở", n_ok, n_files, res["duration"]), "bad"

    # files table
    done = dict((r["name"], r) for r in results)
    frows = []
    for k, name in enumerate(i["models"]):
        r = done.get(name)
        if i.get("missed_only"):
            st = u"<span class='bad'>Chưa mở</span>"
        elif r is None:
            st = u"Đang chờ / đang mở…"
        elif r["ok"]:
            st = (u"<span class='good'>" + (r.get("done_text") or (u"Đã sync" if sync else u"Đã mở")) +
                  u"</span> sau " + _e(r["duration"]))
        else:
            st = u"<span class='bad'>Lỗi</span> sau " + _e(r["duration"]) + u"<div class='msg'>" + _e(r["error"] or u"") + u"</div>"
        frows.append(u"<tr><td>%d</td><td><b>%s</b><div class='msg'>%s</div></td><td>%s</td></tr>"
                     % (k + 1, _e(name), _e(i["paths"][k] if k < len(i["paths"]) else u""), st))

    rows = []
    for k, e in enumerate(events):
        act = _ACTION_TEXT.get(e["action"], e["action"])
        if e["button"]:
            act += u": <b>" + _e(e["button"]) + u"</b>"
        f = (u"<div class='file'>File: " + _e(e.get("model")) + u"</div>") if multi and e.get("model") else u""
        rows.append(
            u"<tr class='%s'><td>%d</td><td>%s</td><td><b>%s</b>%s<div class='msg'>%s</div></td><td>%s</td></tr>"
            % (e["action"], k + 1, e["time"].strftime("%H:%M:%S"), _e(e["title"]), f,
               _e(e["text"]).replace(u"\n", u"<br>") or u"<i>(không đọc được nội dung)</i>", act))
    if not rows:
        rows.append(u"<tr><td colspan='4' class='none'>Không có hộp thoại nào xuất hiện.</td></tr>")

    warn = u""
    if n_left:
        warn = (u"<div class='alert'>Có <b>%d</b> hộp thoại app <b>không tự bấm</b> (không nằm trong danh sách an toàn). "
                u"Hãy xem lại trong Revit trước khi làm tiếp.</div>" % n_left)
    if res is not None and not res["ok"] and res.get("error"):
        warn += u"<div class='alert'>Lỗi: " + _e(res["error"]) + u"</div>"

    slot = i.get("slot") or (1, 1)
    sub = u"Revit Auto Open · " + i["start"].strftime("%d/%m/%Y %H:%M")
    if slot[1] > 1:
        sub += u" · Revit %d/%d (mở song song)" % (slot[0], slot[1])

    dialogs = u""
    if not i.get("missed_only"):
        dialogs = ((u"<h3>Hộp thoại khi sync</h3>" if sync else u"<h3>Hộp thoại khi mở file</h3>") +
                   u"<div class='sum'>Hộp thoại xuất hiện: <b>%d</b> · App tự bấm: <b>%d</b> · Để bạn xử lý: <b>%d</b></div>%s"
                   u"<table class='ev'><tr><th style='width:24px'>#</th><th style='width:62px'>Giờ</th><th>Hộp thoại và nội dung</th>"
                   u"<th style='width:30%%'>App đã làm gì</th></tr>%s</table>" % (len(events), n_auto, n_left, warn, u"\n".join(rows)))

    return u"""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8">
<title>Báo cáo tự mở file</title>
<style>
@page { size: A4; margin: 14mm 12mm 16mm 12mm; }
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 10.5pt; color: #222; margin: 0; }
.head { background: linear-gradient(90deg,#7B4FE0,#D475CE); color: #fff; padding: 14px 18px; border-radius: 8px; }
.head h1 { margin: 0; font-size: 17pt; font-weight: 600; }
.head div { opacity: .92; margin-top: 2px; }
h3 { font-size: 11.5pt; color: #4B3A86; margin: 14px 0 6px; page-break-after: avoid; }
.status { margin: 12px 0; padding: 10px 14px; border-radius: 8px; font-weight: 600; font-size: 12pt; }
.status.ok { background: #E7F7EE; color: #17794A; } .status.bad { background: #FDECEC; color: #B3261E; }
.status.run { background: #FFF6E5; color: #8A5A00; }
.good { color: #17794A; font-weight: 600; } .bad { color: #B3261E; font-weight: 600; }
table.meta { border-collapse: collapse; margin-bottom: 6px; } table.meta td { padding: 2px 12px 2px 0; vertical-align: top; }
table.meta td:first-child { color: #6B6480; white-space: nowrap; }
.sum { margin: 6px 0 10px; color: #444; }
.alert { background: #FFF1D6; border-left: 4px solid #E59A00; padding: 8px 12px; margin: 8px 0; border-radius: 4px; }
.late { background: #FDECEC; border-left: 4px solid #B3261E; padding: 10px 12px; margin: 8px 0; border-radius: 4px; }
.late div { margin: 3px 0; } .late .lh { font-size: 11pt; }
table.ev { width: 100%%; border-collapse: collapse; } table.ev th { background: #F1EDFA; text-align: left; padding: 6px; font-size: 9.5pt; }
table.ev td { border-bottom: 1px solid #E6E1F2; padding: 5px 6px; vertical-align: top; }
table.ev tr { page-break-inside: avoid; }
table.tl td { font-size: 9.5pt; } tr.due td { background: #FFF1D6; }
tr.left td { background: #FFF8EC; } .msg { color: #555; margin-top: 2px; white-space: normal; font-size: 9.5pt; }
.file { color: #7B4FE0; font-size: 9pt; }
td.none { color: #6B6480; text-align: center; padding: 14px; }
.rules { margin-top: 14px; font-size: 9pt; color: #555; page-break-inside: avoid; } .rules li { margin: 2px 0; }
.foot { margin-top: 16px; font-size: 8.5pt; color: #9A93AE; border-top: 1px solid #E6E1F2; padding-top: 6px; }
</style></head><body>
<div class="head"><h1>%(title)s</h1><div>%(sub)s</div></div>
<div class="status %(scls)s">%(status)s</div>
%(late)s
<table class="meta">
<tr><td>Revit</td><td>%(revit)s</td></tr>
<tr><td>Máy / người dùng</td><td>%(pc)s / %(user)s</td></tr>
<tr><td>Bắt đầu</td><td>%(start)s</td></tr>
<tr><td>Kết thúc</td><td>%(end)s</td></tr>
</table>
<h3>File</h3>
<table class="ev"><tr><th style="width:24px">#</th><th>File</th><th style="width:34%%">Kết quả</th></tr>
%(frows)s
</table>
%(dialogs)s
<div class="rules"><b>App chỉ tự bấm những hộp thoại sau</b> (mọi hộp thoại khác đều để nguyên cho bạn):
<ul>
<li>Communication Error – “You do not have sufficient privileges…”: bấm <b>Close</b> (lặp lại nhiều lần cũng đóng).</li>
<li>Unresolved References (thiếu file link): chọn <b>Ignore and continue opening the project</b>.</li>
<li>File DWG có kích thước lớn hơn 20 miles (33 km): bấm <b>Cancel</b> (bỏ qua file DWG đó).</li>
<li>"One or more dimension references are or have become invalid": ghi lại từng dim (ID, view, kiểu) vào báo cáo, rồi chọn <b>Delete Dimension(s)</b>.</li>
<li>Security – Unsigned Add-In (add-in chưa ký, ví dụ Model Compare): bấm <b>Load Once</b> (add-in vẫn chạy, lần sau Revit vẫn hỏi lại).</li>
<li>Warning “hatch regions … unconnected boundaries” (DWG có hatch hở): bấm <b>OK</b>.</li>
<li>Elements Lost on Import (DWG có phần không import được): bấm <b>Close</b>.</li>
<li>Saved Changes Not Synchronized (file cloud có thay đổi chưa sync): chọn <b>Discard my changes and open the latest version of the model</b> (bỏ thay đổi chưa sync, mở bản mới nhất trên cloud).</li>
<li>Revit bị lỗi nặng (fatal error): app <b>không bấm gì</b>, để bạn tự chọn có lưu file khôi phục hay không; báo cáo ghi lại.</li>
</ul>
%(scope)s<br>
Lịch chỉ chạy khi máy <b>Hibernate</b> hoặc <b>Sleep</b>. Shut down, Sign out, Restart = lịch không chạy (app sẽ mở bù khi bạn đăng nhập lại và ghi báo cáo).</div>
<div class="foot">Revit Auto Open v%(ver)s · %(author)s (%(short)s)</div>
</body></html>""" % {
        "title": (u"Báo cáo lỡ lịch" if i.get("missed_only") else
                  u"Báo cáo Sync cuối ngày" if sync else u"Báo cáo tự mở file" +
                  (u" (chạy thử)" if i["test"] else u"") + (u" (mở bù)" if i.get("late") else u"")),
        "sub": _e(sub),
        "start": i["start"].strftime("%d/%m/%Y %H:%M:%S"),
        "end": res["end"].strftime("%d/%m/%Y %H:%M:%S") if res else u"–",
        "scls": scls, "status": _e(status),
        "late": _late_block(i),
        "revit": _e(i["revit"]), "pc": _e(i["pc"]), "user": _e(i["user"]),
        "frows": u"\n".join(frows), "dialogs": dialogs,
        "scope": (u"Nút Sync &amp; Sleep chỉ Sync / Lưu các file bạn đã chọn (trả lại workset, lưu bản local), "
                  u"không sửa gì khác. File nào Sync lỗi thì app lưu bản local của file đó, Revit để nguyên (không đóng), "
                  u"máy vẫn nghỉ (Hibernate / Sleep, không bao giờ Shut down trong trường hợp này)." if sync else
                  u"App không Sync, không sửa gì khác; chỉ xóa các dim bị lỗi như trên (trong bản local của bạn). "
                  u"Các cảnh báo (warning) khác trong mô hình không bị app xử lý."),
        "ver": autoopen.VERSION, "author": autoopen.AUTHOR, "short": autoopen.AUTHOR_SHORT,
    }


def write_html():
    try:
        File.WriteAllText(_r["html"], build_html(), Encoding.UTF8)
    except Exception as ex:
        storage.log("Report HTML error: " + str(ex))


# ---------------- PDF ----------------

def _browser():
    pf = [Environment.GetEnvironmentVariable(v) for v in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA")]
    rel = [r"Microsoft\Edge\Application\msedge.exe", r"Google\Chrome\Application\chrome.exe"]
    for r in rel:
        for p in pf:
            if p and os.path.isfile(os.path.join(p, r)):
                return os.path.join(p, r)
    return None


def make_pdf(timeout_s=90):
    """HTML -> PDF with Edge/Chrome headless. Returns the PDF path or None (HTML stays)."""
    from System.Diagnostics import Process, ProcessStartInfo
    exe = _browser()
    if not exe:
        storage.log("Report: Edge/Chrome not found, kept HTML only: " + _r["html"])
        return None
    import shutil
    import time
    from System.Diagnostics import Process as _P
    # Own browser profile per Revit (and per call): two Revit making a PDF at the
    # same time must not share one profile, or the second browser quits at once.
    profile = os.path.join(storage.folder(), "pdf-profile",
                           "%d_%d" % (_P.GetCurrentProcess().Id, int(time.time() * 1000) % 100000000))
    url = "file:///" + _r["html"].replace("\\", "/")
    args = ('--headless --disable-gpu --no-first-run --no-pdf-header-footer --user-data-dir="%s" '
            '--print-to-pdf="%s" "%s"' % (profile, _r["pdf"], url))
    try:
        for attempt in (1, 2):
            psi = ProcessStartInfo(exe, args)
            psi.UseShellExecute = False
            psi.CreateNoWindow = True
            p = Process.Start(psi)
            p.WaitForExit(timeout_s * 1000)
            if os.path.isfile(_r["pdf"]):
                storage.log("Report saved: " + _r["pdf"])
                return _r["pdf"]
            time.sleep(3)
        storage.log("Report: PDF was not created, kept HTML: " + _r["html"])
    except Exception as ex:
        storage.log("Report PDF error: " + str(ex))
    finally:
        try:
            time.sleep(1)
            shutil.rmtree(profile, True)
        except Exception:
            pass
    return None


def make_pdf_async():
    t = threading.Thread(target=make_pdf)
    t.daemon = True
    t.start()


def open_latest():
    """Shows the report (PDF, else HTML) to the person."""
    from System.Diagnostics import Process, ProcessStartInfo
    path = latest_pdf() or (_r["html"] if _r["html"] and os.path.isfile(_r["html"]) else latest_file())
    if not path:
        return False
    psi = ProcessStartInfo(path)
    psi.UseShellExecute = True
    Process.Start(psi)
    return True


def refresh():
    """Rewrites the report (e.g. pop-ups that came after the model was open)."""
    if active() and _r["result"] is not None:
        write_html()
        make_pdf_async()
