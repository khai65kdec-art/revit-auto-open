# Revit Auto Open – Quick guide
_v1.4 · Nguyen Sy Khai_

[English](#english) · [Tiếng Việt](#tiếng-việt)

## English

Before you leave, set a timer and put the PC into **Hibernate** or **Sleep**. At the chosen time it wakes up, starts Revit and opens your files.

### Install (once, no admin rights)
1. The PC must have **pyRevit**.
2. Download the [zip](https://github.com/khai65kdec-art/revit-auto-open/archive/refs/heads/download.zip), right-click it > **Extract All**, then double-click **Install-RevitAutoOpen**. If Windows says the publisher is unknown: **Run**, or **More info** > **Run anyway**.
3. Start Revit (if it is open: **pyRevit tab > Reload**). You get an **Auto Open** tab with 5 buttons: Set Timer, My Schedule, Sync & Sleep, PC Check, Updates.
4. Click **PC Check**. *Allow wake timers* needs a ✔. If it is missing, click **Fix it for me**. If the PC blocks it, ask IT to turn it on.

> If the installer can't run: pyRevit tab > Settings > **Custom Extension Directories** > add the folder that contains `RevitAutoOpen.extension` > Save Settings and Reload.

### Set Timer
1. Open the files you want (Revit Server, network drive, ACC / BIM 360 or normal files) in **the Revit version** you will use.
2. Click **Set Timer**, choose *One time* or *Repeat weekly*, then **Save**. Up to 4 files per schedule, one Revit window per file. You can set several schedules.
3. Set it earlier than your arrival by the time the file takes to open (1 hour to open: set it 1 hour earlier).
4. The first time, click **Test run in 3 minutes**: close Revit, put the PC to Sleep and wait for it to wake up and open the file.

### End of the day: Sync & Sleep
1. Choose the files to Sync / Save.
2. Choose **Hibernate** (recommended), **Sleep** or **Shut down**. Schedules can't run after Shut down.
3. Choose the date and time to reopen those files (this step is skipped if you choose Shut down).

The app syncs, closes Revit, closes the other apps (it presses Save if they ask), counts down 60 seconds with a **Cancel** button, then the PC rests.
- **Sync failed**: the app saves the local copy and leaves Revit open. The PC still rests but does not shut down. The next time it wakes, the report opens so you can sync again.
- **Another app can't be closed**: the PC stays on and the PDF report names the app.
- **Shut down while the screen is locked**: the app forces the shutdown, unless another Revit is still open.

If you don't use this button, sync, close Revit and put the PC into Hibernate / Sleep yourself. Keep a laptop plugged in.

**Close without syncing**: at the first question choose **Close Revit without syncing**, then Hibernate, Sleep or Shut down. The app saves your files on this PC only, closes Revit and the other apps, then the PC rests. Central does not get your changes, and the elements you borrowed stay yours until you sync. No reopening time is set. If a schedule opens the same cloud model (ACC / BIM 360), the app warns you, because opening it discards unsynced changes.

### My Schedule (schedules and reports)
- See your schedules, tick them and click **Delete selected**, or **Turn all off**.
- **View reports**: each auto-open writes one PDF to `Documents\Revit Auto Open - Bao cao`: which dialogs appeared, when, and what the app pressed.
- **View log**: the file `%APPDATA%\RevitAutoOpen-pyRevit\<Revit version>\log.txt`.

### Dialogs the app handles
| Dialog | The app presses |
|---|---|
| Communication Error | Close |
| Unresolved References | Ignore and continue |
| DWG larger than 20 miles | Cancel |
| Saved Changes Not Synchronized (cloud files) | Discard, opens the latest version. **Unsynced changes are lost**, so sync before you leave |
| Dimension references are invalid | Records each dimension, then Delete Dimension(s) |
| Security - Unsigned Add-In | Load Once |
| Hatch boundary not closed | OK |
| Elements Lost on Import | Close |

The app does **not** press any other dialog. It leaves them for you and records them in the report.

### When files open
- Central files: reuses the existing local copy + **Reload Latest**, or creates a new one (the old copy moves to `RevitAutoOpen_backup`, it is not deleted).
- All worksets are always opened.
- The PC is kept awake for up to 4 hours, until you use it.

### Notes
- Schedules run while you are **still signed in** (a locked screen is fine). After Shut down, Sign out or Restart they do not run on time.
- Missed schedule: within 12 hours, when you sign in or unlock the PC, the app opens the files and writes the reason in the report.

### Updates
Click it to compare your version with the latest release on GitHub. If there is a newer one, click **Update now**: the app downloads it, backs up the old files, installs and reloads pyRevit. Revit and your models stay open, your schedules are kept. The old files are in `%APPDATA%\RevitAutoOpen-pyRevit\backup`.

### Uninstall
Double-click **Uninstall** in the `data` folder (removes all schedules and the extension).

---

## Tiếng Việt

Trước khi về, hẹn giờ rồi cho máy **Hibernate** hoặc **Sleep**. Tới giờ máy tự thức, mở Revit và mở sẵn file.

### Cài (1 lần, không cần admin)
1. Máy phải có **pyRevit**.
2. Tải [file zip](https://github.com/khai65kdec-art/revit-auto-open/archive/refs/heads/download.zip), chuột phải > **Extract All**, rồi bấm đúp **Install-RevitAutoOpen**. Windows báo không rõ nhà phát hành thì bấm **Run**, hoặc **More info** > **Run anyway**.
3. Mở Revit (nếu đang mở: tab **pyRevit > Reload**). Sẽ có tab **Auto Open** với 5 nút: Set Timer, My Schedule, Sync & Sleep, PC Check, Updates.
4. Bấm **PC Check**. Cần dấu ✔ ở *Allow wake timers*; thiếu thì bấm **Fix it for me**, máy chặn thì nhờ IT bật.

> Nếu file cài không chạy được: tab pyRevit > Settings > **Custom Extension Directories** > thêm thư mục chứa `RevitAutoOpen.extension` > Save Settings and Reload.

### Set Timer (hẹn giờ)
1. Mở file cần mở sẵn (Revit Server, ổ mạng, ACC / BIM 360 hoặc file thường) bằng **đúng bản Revit** sẽ dùng.
2. Bấm **Set Timer**, chọn *One time* (một lần) hoặc *Repeat weekly* (lặp lại hằng tuần), rồi **Save**. Mỗi lịch tối đa 4 file, mỗi file một cửa sổ Revit. Hẹn được nhiều lịch.
3. Hẹn sớm hơn giờ tới bằng thời gian mở file (file mở 1 tiếng thì hẹn trước 1 tiếng).
4. Lần đầu nên bấm **Test run in 3 minutes**: đóng Revit, cho máy Sleep, đợi máy tự thức và mở file.

### Cuối ngày: Sync & Sleep
1. Chọn file cần Sync / Lưu.
2. Chọn **Hibernate** (nên chọn), **Sleep** hoặc **Shut down**. Shut down thì lịch hẹn không chạy được.
3. Chọn ngày giờ mở lại các file đó (không có bước này nếu chọn Shut down).

App Sync, đóng Revit, đóng các app khác (app nào hỏi lưu thì bấm Lưu), đếm ngược 60 giây có nút **Cancel**, rồi máy nghỉ.
- **Sync lỗi**: app lưu bản local, để nguyên Revit, máy vẫn nghỉ nhưng không Shut down. Lần sau máy thức, báo cáo tự mở để bạn Sync lại.
- **App khác không đóng được**: máy vẫn bật, báo cáo PDF ghi tên app.
- **Shut down khi máy đang khóa màn hình**: app ép tắt, trừ khi còn một Revit khác đang mở.

Không dùng nút này thì tự Sync, đóng Revit rồi cho máy Hibernate / Sleep. Laptop thì cắm sạc.

**Đóng không Sync**: ở câu hỏi đầu chọn **Close Revit without syncing**, rồi chọn Hibernate, Sleep hoặc Shut down. App chỉ lưu file trên máy này, đóng Revit và các app khác, rồi máy nghỉ. Central không nhận thay đổi của bạn, và các phần bạn đang mượn vẫn do bạn giữ tới khi Sync. Không hẹn giờ mở lại. Nếu có lịch mở đúng model cloud đó (ACC / BIM 360) thì app sẽ cảnh báo, vì khi mở, thay đổi chưa Sync sẽ bị bỏ.

### My Schedule (lịch và báo cáo)
- Xem lịch, tích ô rồi **Delete selected**, hoặc **Turn all off**.
- **View reports** (xem báo cáo): mỗi lần tự mở có 1 file PDF trong `Documents\Revit Auto Open - Bao cao`, ghi hộp thoại nào đã hiện, lúc mấy giờ, app đã bấm gì.
- **View log** (xem nhật ký): file `%APPDATA%\RevitAutoOpen-pyRevit\<bản Revit>\log.txt`.

### Hộp thoại app tự bấm
| Hộp thoại | App bấm |
|---|---|
| Communication Error | Close |
| Unresolved References | Ignore and continue |
| DWG lớn hơn 20 miles | Cancel |
| Saved Changes Not Synchronized (file cloud) | Discard, mở bản mới nhất. **Thay đổi chưa Sync sẽ mất**, nên hãy Sync trước khi về |
| Dimension references are invalid | Ghi lại từng dim, rồi Delete Dimension(s) |
| Security - Unsigned Add-In | Load Once |
| Hatch chưa khép kín | OK |
| Elements Lost on Import | Close |

Hộp thoại khác app **không bấm**, để bạn tự xem, và được ghi trong báo cáo.

### Khi mở file
- File central: dùng lại bản local cũ + **Reload Latest**, hoặc tạo local mới (bản cũ chuyển vào `RevitAutoOpen_backup`, không xóa).
- Luôn mở tất cả workset.
- Giữ máy thức tối đa 4 tiếng cho tới khi bạn dùng máy.

### Lưu ý
- Lịch chạy khi bạn **vẫn đăng nhập** (khóa màn hình được). Shut down, Sign out, Restart thì lịch không chạy đúng giờ.
- Lỡ giờ: trong vòng 12 tiếng, khi bạn đăng nhập hoặc mở khóa máy, app tự mở bù và ghi lý do vào báo cáo.

### Updates (cập nhật)
Bấm để so bản đang cài với bản phát hành mới nhất trên GitHub. Có bản mới thì bấm **Update now**: app tải về, sao lưu file cũ, cài rồi Reload pyRevit. Revit và model vẫn mở, lịch đã hẹn giữ nguyên. File cũ nằm ở `%APPDATA%\RevitAutoOpen-pyRevit\backup`.

### Gỡ
Bấm đúp **Uninstall** trong thư mục `data` (xóa hết lịch hẹn và extension).
