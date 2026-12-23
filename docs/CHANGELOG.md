# Revit Auto Open (pyRevit) – Changelog
_Author: Nguyen Sy Khai_

[English](#english) · [Tiếng Việt](#tiếng-việt)

## English

### v1.4 (24 Dec 2026)
- Sync & Sleep: new choice **Close Revit without syncing**. It saves your files on this PC only, closes Revit and the other apps, then Hibernate, Sleep or Shut down. If a file cannot be saved, nothing is closed.
- Simpler download: unzip and double-click **Install-RevitAutoOpen**, everything else is in the `data` folder. It installs or updates and keeps your schedules, a renamed tab and your own buttons. It replaces cai-dat.bat and Install-RevitAutoOpen.exe; go-cai-dat.bat is now `data/Uninstall.bat`.

### v1.3 (23 Dec 2026)
- New button **Updates**: compares your version with the latest GitHub release, then downloads, installs and reloads pyRevit in one go. Revit and your models stay open.
- The update backs up the old files first and puts them back if something fails. Schedules, a renamed tab and your own extra buttons or panels are not touched.

### v1.2 (23 Dec 2026)
- The whole app is now in English: windows, button tooltips, messages, PDF reports and the install / uninstall files. No feature changes.
- Set Timer: the warning now says schedules run from Sleep or Hibernate (it only mentioned Sleep).

### v1.1 (23 Dec 2026)
- New icons for the 4 buttons: single color, thin lines, simple. Separate versions for Revit's light and dark themes.

### v1.0.2 (22 Dec 2026)
- Fix: go-cai-dat.bat now removes every schedule. Before, schedules created since v0.9 stayed behind after an uninstall, so the PC kept waking up and opening Revit.

### v1.0.1 (22 Dec 2026)
- Fix: when Shut down was chosen in Sync & Sleep and the screen was locked (for example an office PC, which TeamViewer locks when it disconnects), Windows refused the shutdown (code 1271) and the PC stayed on. The app now sends the command again with force (/f), only in this case and only if no Revit is still open.
- The "PC could NOT shut down" message now gives the reason instead of "unknown".
- Rewrote README and HUONG-DAN to match the current app.

### v1.0 (19 Dec 2026)
- First stable version, released on GitHub. Same features as v0.25: Set Timer, My Schedule, PC Check, Sync & Sleep.
- The Revit tab is now named "Auto Open" (was "K8Lab"). The author name no longer includes "(ARC)".
- Added README (English and Vietnamese), CONTRIBUTING and the MIT license.

### v0.25 (18 Dec 2026)
- Sync & Sleep / Shut down: the Claude window is minimized to the taskbar (still running) instead of being closed.

### v0.24 (18 Dec 2026)
- Shut down: the app closes Autodesk Desktop Connector first (it had blocked a shutdown). No forced shutdown. If something still blocks Windows, the app logs its name, keeps the PC on and shows a message.

### v0.23 (16 Dec 2026)
- Removed the words "tomorrow morning" everywhere in Sync & Sleep (the Hibernate / Shut down choice, the sync error message, the button tooltip).

### v0.22 (16 Dec 2026)
- Sync & Sleep, "Start?" window: no more "Tomorrow morning", it only says "Reopen at HH:MM on dd/mm/yyyy: <file>" ("(ACC / BIM 360)" removed).

### v0.21 (16 Dec 2026)
- My Schedule: now a table (Select, Time, Date, File, How to open, Status) with a summary line for the next schedule. Tick rows and click "Delete selected" to delete them at once. The log is no longer on the main screen.
- One-time schedules that have passed are no longer shown. The app keeps them hidden for 1 day for catch-up opening, then deletes the schedule and its Windows task.

### v0.20 (16 Dec 2026)
- Sync & Sleep: before closing Revit, the app stops that Revit's T3Lab MCP server (with T3Lab's own stop command), so T3Lab does not crash Revit while it closes. If that fails, it is logged and the app goes on as before. T3Lab works normally the next time Revit starts.

### v0.19 (16 Dec 2026)
- Sync & Sleep, new order: Sync done -> "Waiting for Revit to close fully... X min Y s" window (with Cancel) -> close the other apps -> 60-second countdown (with Cancel) -> the PC rests.
- Apps that hide in the tray when you click X (Teams, WhatsApp, Zalo...) count as closed, so the PC still rests.

### v0.18 (16 Dec 2026)
- Sync & Sleep: after the 60-second countdown, the app closes all other open apps (Chrome, Teams, AutoCAD...). If an app asks to save, it presses Save (or Yes). If an app asks for a file name (Save As) or does not close within 45 seconds, it is left open, the PC does NOT rest, and a PDF report is written.
- Never closed: Revit, Claude, Windows, command-line windows and remote-control software (AnyDesk, TeamViewer, UltraViewer...).

### v0.17 (16 Dec 2026)
- Step 3/3 of Sync & Sleep is now one window where you pick the reopening date and time directly (no more fixed-time buttons or "Don't reopen" button). To skip reopening, choose Shut down in step 2.

### v0.16 (16 Dec 2026)
- Sync & Sleep has a new step 3/3: "What time should these files reopen tomorrow morning?". Once you pick a time, the app creates a schedule that wakes the PC and reopens the files just synced, one Revit per file (up to 4 files). "Don't reopen" is available. Clicking Cancel in the last step also deletes the new schedule.

### v0.15 (15 Dec 2026)
- Hibernate support: Sync & Sleep now offers Hibernate (recommended, same as the PC's power button) next to Sleep and Shut down. If a sync fails and Shut down was chosen, the PC hibernates instead (Revit stays open).
- Schedules wake the PC from Hibernate or Sleep. Missed-schedule reports treat Hibernate as normal rest, not as a shutdown.

### v0.14 (15 Dec 2026)
- There is always a PDF report: if Revit is closed while it is opening a file, the app (running outside Revit) adds the line "Revit was closed unexpectedly" and exports the PDF right away. Older reports still in HTML are exported to PDF the next time Revit starts.

### v0.13 (15 Dec 2026)
- Each file always opens in its own Revit window (up to 4), started 30 seconds apart. Reason: opening a second file in the same Revit made Revit close (a Revit bug, seen on the morning of 15 Dec).

### v0.12 (15 Dec 2026)
- When a cloud file shows "Saved Changes Not Synchronized", the app chooses "Discard my changes and open the latest version of the model" (unsynced changes are dropped and the latest version opens). The PDF report records the file name and time.

### v0.11 (14 Dec 2026)
- Sync & Sleep: if a file fails to sync, the app saves its local copy (no work lost), goes on syncing the other files, leaves Revit open, then still counts down 60 seconds (with Cancel) and puts the PC to Sleep. In this case the PC always sleeps and never shuts down. When it wakes, a report opens and lists the failed files so you can sync them again.

### v0.10 (14 Dec 2026)
- New "Sync & Sleep" button: choose the files to sync (by default every central / ACC file and every file with unsaved changes), then Sleep (recommended) or Shut down. The app runs Sync with Central on each file (relinquishes worksets, saves the local copy), saves normal files, writes a PDF report, closes Revit, then counts down 60 seconds (with Cancel) before Sleep / Shut down.
- If a sync fails (no network, missing central file...): the app stops at once, Revit stays open, the PC does not rest and the report records the error.
- Choosing Shut down while a schedule is set shows a warning, because a schedule cannot run the next morning on a PC that is off.

### v0.9 (14 Dec 2026)
- Unlimited schedules: each time you use "Set a timer for this file" > Save, a new schedule is added (with its own time and files) and the existing ones are kept. Example: open file A at 7:30 and file B at 13:00.
- "My Schedule" lists every schedule. "Delete schedule" deletes one or more of them. "Turn all off" disables all of them.
- Each schedule has its own Windows task and catch-up opening. Schedules from v0.8 are converted automatically.

### v0.8 (10 Dec 2026)
- "Add open files" in Set Timer now finds files open in EVERY Revit window of the same version, not only the current one. For Revit windows opened before v0.8 was installed, click pyRevit > Reload in that window once.
- Set Timer also works from a Revit window with no open file, as long as another window has one.
- Fix: when two Revits exported a report at the same time, one PDF was missing.
- Catch-up opening also runs when the PC wakes from Sleep (before, only at sign-in / unlock), for example when it woke late or not because of the schedule.
- Fix: when Windows tried to run a schedule and failed, the app thought it had run and did not catch up.
- ALL worksets are always opened (before, "same as last time", which could open ACC files with worksets missing).
- "One or more dimension references are or have become invalid" dialog: the app clicks Expand, records each broken dimension (ID, type, view) in the report, then clicks Delete Dimension(s) so the file can go on opening.
- More dialogs handled (approved 11 Dec): "Security - Unsigned Add-In" (unsigned add-ins such as Model Compare, WH-Harness): Load Once, even when it appears before pyRevit starts; "hatch regions ... unconnected boundaries" warning: OK; "Elements Lost on Import": Close. All are recorded in the report.
- If Revit has a fatal error while auto-opening, the app presses nothing. The next time you start Revit, the app writes a report about the error.
- Missed-schedule reports are more accurate: "did not wake at 7:30, woke at 7:35 (not because of the schedule)".

### v0.7 (09 Dec 2026)
- Up to 4 files per schedule: opened one after another in one Revit, or in parallel (the files are split between at most 2 Revits).
- Missed schedule (the PC was shut down, signed out or did not wake): when you sign in or unlock the PC within 12 hours of the scheduled time, the app opens the files and the report says "catch-up" with the reason. Each schedule catches up only once, and files that opened on time are not opened again.
- A PDF report is written even for a missed schedule: it reads the Windows logs to show what the PC did overnight (Sleep, Sign out, Shut down...) and what to do about it.
- The timer window warns that Shut down, Sign out, Restart or the power button (if set to Shut down) stops a schedule from running on time.
- PC Check also shows what the power button does and the Fast Startup state.

### v0.6 (08 Dec 2026)
- Fix: on Revit 2025 and later, auto-open did not run ("Cannot import name Process" error at Revit startup).
- PDF report after each auto-open: lists every dialog that appeared (time, text) and what the app pressed. It opens when you come back to the PC; see it again with "My Schedule" > "View reports". Saved in Documents\Revit Auto Open - Bao cao.
- The app only presses 3 approved dialogs: Communication Error (Close, even if it comes back several times), Unresolved References (Ignore and continue), DWG larger than 20 miles (Cancel). Every other dialog is left for you and recorded in the report.

### v0.5 (08 Dec 2026)
- Rebuilt the app as a pyRevit extension (the company already has pyRevit): no .exe, no SmartScreen warning, no admin rights.
- The "Auto Open" tab has 3 buttons: Set a timer for this file, My Schedule, PC Check (replacing the RevitAutoOpen-CaiDat.exe setup window).
- Works the same as v0.4: Sleep only; "One time" (default) or "Repeat weekly"; Revit Server / central files (reuses the local copy + Reload Latest), ACC / BIM 360 and normal files; a test run after 3 minutes.
- One package for every Revit 2022–2027 that has pyRevit.
- Install with cai-dat.bat, uninstall with go-cai-dat.bat.

---

## Tiếng Việt

### v1.4 (24/12/2026)
- Sync & Sleep: thêm lựa chọn **Close Revit without syncing** (đóng Revit không Sync). App chỉ lưu file trên máy này, đóng Revit và các app khác, rồi Hibernate, Sleep hoặc Shut down. File nào không lưu được thì không đóng gì cả.
- Gói tải gọn hơn: giải nén rồi bấm đúp **Install-RevitAutoOpen**, mọi thứ khác nằm trong thư mục `data`. Cài mới hoặc cập nhật đều được, lịch hẹn, tab đã đổi tên và các nút riêng của bạn được giữ nguyên. Thay cho cai-dat.bat và Install-RevitAutoOpen.exe; go-cai-dat.bat giờ là `data/Uninstall.bat`.

### v1.3 (23/12/2026)
- Nút mới **Updates**: so bản đang cài với bản phát hành mới nhất trên GitHub, rồi tải, cài và Reload pyRevit trong một lần. Revit và model vẫn mở.
- Trước khi cập nhật app sao lưu file cũ, có lỗi thì trả lại như cũ. Lịch hẹn, tab đã đổi tên và các nút, panel riêng của bạn không bị đụng tới.

### v1.2 (23/12/2026)
- Toàn bộ app chuyển sang tiếng Anh: cửa sổ, chú thích nút, thông báo, báo cáo PDF và file cài / gỡ. Tính năng không đổi.
- Set Timer: dòng cảnh báo nay ghi lịch chạy được từ Sleep hoặc Hibernate (trước chỉ ghi Sleep).

### v1.1 (23/12/2026)
- Icon mới cho 4 nút: một màu, nét mảnh, đơn giản. Có bản riêng cho nền sáng và nền tối của Revit.

### v1.0.2 (22/12/2026)
- Sửa lỗi: go-cai-dat.bat nay xóa hết lịch hẹn. Trước đây các lịch tạo từ v0.9 trở đi vẫn còn sau khi gỡ, máy vẫn tự thức và mở Revit.

### v1.0.1 (22/12/2026)
- Sửa lỗi: chọn Shut down trong Sync & Sleep mà máy đang khóa màn hình (ví dụ máy công ty, TeamViewer tự khóa máy khi ngắt kết nối) thì Windows từ chối lệnh tắt (mã 1271) và máy vẫn bật. Nay app gửi lại lệnh tắt có ép (/f), chỉ trong trường hợp này và chỉ khi không còn Revit nào đang mở.
- Thông báo "Máy KHÔNG tắt được" ghi rõ lý do thay vì "không rõ".
- Viết lại README và HUONG-DAN cho đúng với app hiện tại.

### v1.0 (19/12/2026)
- Bản ổn định đầu tiên, phát hành trên GitHub. Tính năng giống v0.25: Set Timer, My Schedule, PC Check, Sync & Sleep.
- Tab trên Revit đổi tên thành "Auto Open" (trước là "K8Lab"). Tên tác giả không còn "(ARC)".
- Thêm README (tiếng Anh và tiếng Việt), CONTRIBUTING và giấy phép MIT.

### v0.25 (18/12/2026)
- Sync & Sleep / Shut down: cửa sổ Claude được thu nhỏ xuống taskbar (vẫn chạy ngầm), không bị đóng.

### v0.24 (18/12/2026)
- Shut down: trước khi tắt máy, app đóng Autodesk Desktop Connector (lần trước nó chặn tắt máy). Không ép tắt. Nếu Windows vẫn bị chặn thì ghi tên app chặn vào log, giữ máy bật và hiện thông báo.

### v0.23 (16/12/2026)
- Bỏ hết chữ "sáng mai" trong Sync & Sleep (câu chọn Hibernate / Shut down, thông báo sync lỗi, chú thích nút).

### v0.22 (16/12/2026)
- Sync & Sleep, bảng "Bắt đầu?": bỏ chữ "Sáng mai", chỉ ghi "Mở lại lúc HH:MM ngày dd/mm/yyyy: <file>" (bỏ "(ACC / BIM 360)").

### v0.21 (16/12/2026)
- Lịch của tôi: dạng bảng (Chọn, Giờ, Ngày, File, Cách mở, Trạng thái) với dòng tóm tắt lịch sắp tới; tích ô rồi bấm "Xóa lịch đã chọn" để xóa ngay; bỏ phần nhật ký khỏi màn hình chính.
- Lịch một lần đã qua giờ không còn hiện. App vẫn giữ ngầm 1 ngày để mở bù, rồi tự xóa cả lịch và tác vụ Windows.

### v0.20 (16/12/2026)
- Sync & Sleep: trước khi đóng Revit, app tắt máy chủ T3Lab MCP của Revit đó (lệnh dừng có sẵn của T3Lab), để T3Lab không làm Revit bị đóng đột ngột lúc đang tắt. Không tắt được thì ghi log và làm tiếp như cũ. Lần mở Revit sau T3Lab vẫn chạy bình thường.

### v0.19 (16/12/2026)
- Sync & Sleep: thứ tự mới: Sync xong -> bảng "Đang chờ Revit tắt hẳn... đã chờ X phút Y giây" (có nút Hủy) -> đóng các app khác -> đếm ngược 60 giây (có nút Hủy) -> máy nghỉ.
- App ẩn xuống khay khi bấm X (Teams, WhatsApp, Zalo...) được coi là đã đóng, máy vẫn nghỉ.

### v0.18 (16/12/2026)
- Sync & Sleep: sau 60 giây đếm ngược, app đóng tất cả các app khác đang mở (Chrome, Teams, AutoCAD...). App nào hỏi lưu thì bấm Lưu (hoặc Yes). App hỏi tên file (Save As) hoặc không đóng được sau 45 giây thì để nguyên, máy KHÔNG nghỉ, có báo cáo PDF.
- Không đóng: Revit, Claude, Windows, cửa sổ dòng lệnh, phần mềm điều khiển từ xa (AnyDesk, TeamViewer, UltraViewer...).

### v0.17 (16/12/2026)
- Bước 3/3 của Sync & Sleep thành một cửa sổ chọn ngày và giờ mở lại trực tiếp (không còn nút giờ cố định, không còn nút "Không cần mở lại"). Muốn không hẹn mở lại thì chọn Shut down ở bước 2.

### v0.16 (16/12/2026)
- Nút Sync & Sleep thêm bước 3/3: "Sáng mai mở lại các file này lúc mấy giờ?". Chọn giờ xong, app tự tạo lịch đánh thức máy và mở lại đúng các file vừa sync, mỗi file một Revit (tối đa 4 file). Có thể chọn "Không cần mở lại". Bấm Hủy ở bước cuối thì lịch vừa tạo cũng bị xóa.

### v0.15 (15/12/2026)
- Dùng Hibernate: nút Sync & Sleep có thêm lựa chọn Hibernate (nên chọn, giống nút nguồn của máy), vẫn giữ Sleep và Shut down. Sync lỗi mà đã chọn Shut down thì máy Hibernate (Revit vẫn giữ nguyên).
- Lịch hẹn đánh thức máy từ Hibernate hoặc Sleep. Báo cáo lỡ lịch coi Hibernate là máy nghỉ bình thường (không phải tắt máy).

### v0.14 (15/12/2026)
- Báo cáo luôn có PDF: nếu Revit bị đóng giữa chừng khi đang mở file, app (chạy bên ngoài Revit) ghi thêm dòng "Revit đã bị đóng đột ngột" vào báo cáo và xuất PDF ngay. Báo cáo cũ còn ở dạng HTML cũng được xuất PDF ở lần mở Revit sau.

### v0.13 (15/12/2026)
- Mỗi file luôn mở trong một cửa sổ Revit riêng (tối đa 4), các Revit khởi động cách nhau 30 giây. Lý do: mở file thứ 2 trong cùng một Revit làm Revit bị đóng (lỗi của Revit, gặp sáng 15/12).

### v0.12 (15/12/2026)
- Khi mở file cloud mà gặp hộp thoại "Saved Changes Not Synchronized", app tự chọn "Discard my changes and open the latest version of the model" (bỏ thay đổi chưa sync, mở bản mới nhất). Báo cáo PDF ghi tên file và giờ.

### v0.11 (14/12/2026)
- Sync & Sleep: nếu có file Sync lỗi, app lưu bản local của file đó (không mất việc), các file khác vẫn Sync tiếp, Revit để nguyên (không đóng), rồi vẫn đếm ngược 60 giây có nút Hủy và cho máy Sleep. Trường hợp này máy luôn Sleep, không bao giờ Shut down. Sáng máy dậy tự mở báo cáo ghi rõ file nào lỗi để Sync lại.

### v0.10 (14/12/2026)
- Nút mới "Sync & Sleep": chọn file cần Sync (mặc định mọi file central / ACC và file có thay đổi chưa lưu), chọn Sleep (nên chọn) hay Shut down. App Sync with Central từng file (trả lại workset, lưu bản local), lưu các file thường, ghi báo cáo PDF, đóng Revit, rồi đếm ngược 60 giây có nút Hủy trước khi máy Sleep / Shut down.
- Sync lỗi (mất mạng, mất file central...): app dừng ngay, Revit vẫn mở, máy không nghỉ, báo cáo ghi lỗi.
- Chọn Shut down khi đang có lịch hẹn: app cảnh báo vì máy tắt hẳn thì sáng mai lịch không chạy.

### v0.9 (14/12/2026)
- Hẹn được NHIỀU lịch, không giới hạn: mỗi lần bấm "Hẹn giờ mở file này" > Lưu là thêm một lịch mới (giờ và file riêng), các lịch cũ vẫn giữ nguyên. Ví dụ: 7:30 sáng mở file A, 13:00 mở file B.
- "Lịch của tôi" liệt kê tất cả lịch. Nút "Xóa lịch": chọn một hay nhiều lịch để xóa (lỡ hẹn nhầm). Nút "Tắt tất cả": tắt hết các lịch.
- Mỗi lịch có tác vụ Windows và phần mở bù riêng. Lịch cũ (bản 0.8) được tự chuyển sang dạng mới.

### v0.8 (10/12/2026)
- Nút "Thêm các file đang mở" trong Hẹn giờ lấy được file đang mở ở MỌI cửa sổ Revit cùng phiên bản, không chỉ cửa sổ hiện tại. Cửa sổ Revit mở trước khi cài v0.8: bấm pyRevit > Reload trong cửa sổ đó một lần.
- Bấm Hẹn giờ ở cửa sổ Revit chưa mở file nào vẫn được, nếu cửa sổ khác đang mở file.
- Sửa lỗi: hai Revit xuất báo cáo cùng lúc thì một bản không ra PDF.
- Mở bù cả khi máy thức dậy từ Sleep (trước đây chỉ khi đăng nhập / mở khóa), ví dụ máy thức trễ hoặc không do lịch.
- Sửa lỗi: Windows thử chạy lịch nhưng thất bại thì app tưởng đã chạy và không mở bù.
- Luôn mở TẤT CẢ workset (trước đây "giống lần trước", với file ACC có thể mở ra thiếu workset).
- Hộp thoại "One or more dimension references are or have become invalid": app bấm Expand, ghi lại từng dim bị lỗi (ID, loại, view) vào báo cáo, rồi bấm Delete Dimension(s) để file mở tiếp.
- Tự bấm thêm (đã duyệt 11/12): "Security - Unsigned Add-In" (add-in chưa ký như Model Compare, WH-Harness) bấm Load Once, kể cả khi hộp này hiện trước lúc pyRevit chạy; Warning "hatch regions ... unconnected boundaries" bấm OK; "Elements Lost on Import" bấm Close. Tất cả được ghi vào báo cáo.
- Revit bị lỗi nặng (fatal error) khi đang tự mở file: app không bấm gì; lần sau bạn mở Revit, app làm báo cáo ghi lại lỗi này.
- Báo cáo lỡ lịch ghi đúng hơn: "không tự thức lúc 7:30, máy thức lúc 7:35 (không phải do lịch)".

### v0.7 (09/12/2026)
- Hẹn tối đa 4 file cho một lịch: mở lần lượt trong một Revit, hoặc mở song song (mỗi Revit mở một phần, tối đa 2 Revit cùng lúc).
- Lỡ giờ (máy Shut down / Sign out / không thức dậy): khi bạn đăng nhập lại hoặc mở khóa máy (trong vòng 12 tiếng sau giờ hẹn), app tự mở file bù, báo cáo ghi "mở bù" kèm nguyên nhân. Mỗi lịch chỉ mở bù 1 lần; nếu file đã mở đúng giờ thì không mở lại.
- Báo cáo PDF cả khi lịch bị lỡ: đọc nhật ký Windows để chỉ ra máy đã làm gì đêm qua (Sleep, Sign out, Shut down...) và cần làm gì.
- Cửa sổ hẹn giờ có cảnh báo: Shut down, Sign out, Restart hay nút nguồn (nếu đặt là Shut down) làm lịch không chạy đúng giờ.
- Nút "Kiểm tra máy" cho biết thêm nút nguồn đang đặt là gì và Fast Startup.

### v0.6 (08/12/2026)
- Sửa lỗi: trên Revit 2025 trở lên, phần tự mở file không chạy (lỗi "Cannot import name Process" khi Revit khởi động).
- Báo cáo PDF sau mỗi lần tự mở file: liệt kê mọi hộp thoại đã hiện (giờ, nội dung) và app đã bấm gì. Báo cáo tự hiện khi bạn quay lại dùng máy; xem lại bằng nút "Lịch của tôi" > "Xem báo cáo". Lưu ở Documents\Revit Auto Open - Bao cao.
- App chỉ tự bấm 3 hộp thoại đã duyệt: Communication Error (Close, kể cả hiện lại nhiều lần), Unresolved References (Ignore and continue), DWG lớn hơn 20 miles (Cancel). Mọi hộp thoại khác để nguyên cho bạn và được ghi vào báo cáo.

### v0.5 (08/12/2026)
- Làm lại app thành extension pyRevit (công ty đã cài pyRevit): không cần file .exe, không còn cảnh báo SmartScreen, không cần quyền admin.
- Tab "Auto Open" có 3 nút: Hẹn giờ mở file này, Lịch của tôi, Kiểm tra máy (thay cho cửa sổ cài đặt RevitAutoOpen-CaiDat.exe).
- Giữ nguyên cách hoạt động của v0.4: chỉ dùng Sleep; "Chỉ một lần" (mặc định) hoặc "Lặp lại hằng tuần"; Revit Server / file central (dùng lại bản local + Reload Latest), ACC / BIM 360, file thường; nút chạy thử sau 3 phút.
- Một bộ cài dùng cho mọi bản Revit 2022–2027 có pyRevit.
- Cài bằng cai-dat.bat, gỡ bằng go-cai-dat.bat.
