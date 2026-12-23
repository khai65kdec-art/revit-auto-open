# Revit Auto Open

Your heavy Revit models, already open when you arrive. / Tới nơi là file Revit nặng đã mở sẵn.

<a href="https://github.com/khai65kdec-art/revit-auto-open/archive/refs/heads/download.zip"><img src=".github/download.png" alt="Download Revit Auto Open" width="340"></a>

1. Click **Download** and unzip (right-click > **Extract All**).
2. Double-click **Install-RevitAutoOpen**. That's it, no admin rights needed.
3. Start Revit (if it is open: pyRevit tab > Reload), open the **Auto Open** tab, click **PC Check**.

Needs Revit 2022–2027 and [pyRevit](https://github.com/pyrevitlabs/pyRevit). Windows may say the publisher is unknown, because the file is not signed: click **Run**, or **More info** > **Run anyway**. On a company PC, IT may block it.

> **Tiếng Việt:** Bấm **Download**, giải nén (chuột phải > **Extract All**), rồi bấm đúp **Install-RevitAutoOpen** là xong, không cần quyền admin. Mở Revit (đang mở thì tab pyRevit > Reload), tab **Auto Open** > **PC Check**. Cần Revit 2022–2027 và pyRevit. Windows có thể báo không rõ nhà phát hành vì file chưa ký số: bấm **Run**, hoặc **More info** > **Run anyway**. Máy công ty có thể bị IT chặn.

**Version 1.4** · [Releases](../../releases) · [Changelog](docs/CHANGELOG.md) · [English](#english) · [Tiếng Việt](#tiếng-việt)

![Before and after](.github/demo.gif)

pyRevit extension that wakes your Windows PC from Sleep or Hibernate at a chosen time, starts Revit and opens your heavy models before you arrive. At the end of the day it can Sync with Central, close Revit and your other apps, then Hibernate, Sleep or Shut down.

Limits: works from Sleep/Hibernate only (after Shut down it catches up at sign-in), needs *Allow wake timers*, max 4 models per schedule.

---

## English

Large Revit projects can take an hour to open. Revit Auto Open schedules the PC to wake itself, start Revit and open your models, so they are ready when you sit down.

### Features
- **Set Timer**: wake the PC (from Sleep or Hibernate) at a chosen time and open the models that are open now, in the same Revit version. One-time or weekly, any number of schedules, up to 4 models each, one Revit window per model.
- **My Schedule**: list and delete schedules, view reports and logs.
- **PC Check**: checks Sleep / Hibernate support and *Allow wake timers*, with a fix button that needs no admin rights.
- **Updates** (new in 1.3): installs the latest [release](../../releases) and reloads pyRevit, with Revit and your models open.
- **Sync & Sleep**: Sync with Central all open models, schedule them to reopen, close Revit and the other open apps (it presses Save if they ask), count down 60 seconds (with Cancel), then Hibernate, Sleep or Shut down. If an app cannot be closed, the PC stays on and a PDF report says why. It can also close Revit **without syncing** (new in 1.4): your changes are saved on this PC only.
- **Shut down on a locked PC** (new in 1.0.1): Windows refuses a normal shutdown while the screen is locked, for example on an office PC after a TeamViewer session ends. The app then forces it, but only if no Revit is still open.
- Works with Revit Server / central files (reuses the local copy + Reload Latest), ACC / BIM 360 and normal files. Always opens all worksets.
- Catch-up open when a schedule was missed (within 12 hours, when you sign in or unlock), handles a few known dialogs (Communication Error, Unresolved References...) and writes a **PDF report** for each auto-open: which dialogs appeared, when, and what the app pressed.

### Requirements
- Windows 10/11.
- Autodesk Revit 2022 or later (used in production on Revit 2026).
- [pyRevit](https://github.com/pyrevitlabs/pyRevit) installed.
- The PC must allow Sleep or Hibernate with *Allow wake timers* enabled (**PC Check** tells you).

### Install
Use the [Download button](#revit-auto-open) at the top. The installer copies the app to `%APPDATA%\pyRevit\Extensions`. If the app is already installed, also in a custom extension folder, it updates it there and keeps your schedules, a renamed tab and your own extra buttons. From 1.3 on you can also update with the **Updates** button.

If the installer can't run: pyRevit tab > Settings > Custom Extension Directories > add the folder that contains `RevitAutoOpen.extension` > Save Settings and Reload.

Uninstall: double-click **Uninstall** in the `data` folder (removes all schedules and the extension).

### Usage
1. Open the model, click **Set Timer** and pick a date and time (earlier than your arrival by the time the model takes to open).
2. At the end of the day click **Sync & Sleep**, or sync, close Revit and put the PC to Sleep / Hibernate yourself. Don't Shut down, Sign out or Restart, or the schedule won't run on time.
3. In the morning your models are open. PDF reports are saved in `Documents\Revit Auto Open - Bao cao`.

Detailed guide: [HUONG-DAN.md](docs/HUONG-DAN.md). Version history: [CHANGELOG.md](docs/CHANGELOG.md).

---

## Tiếng Việt

Dự án nặng có khi mở file mất cả tiếng. Revit Auto Open hẹn giờ cho máy tự thức dậy, mở Revit và mở sẵn file, tới nơi là làm luôn.

### Tính năng
- **Set Timer (Hẹn giờ)**: hẹn giờ máy tự thức (từ Sleep hoặc Hibernate) và mở các file đang mở bằng đúng phiên bản Revit đó. Hẹn một lần hoặc lặp lại hằng tuần, nhiều lịch cùng lúc, tối đa 4 file mỗi lịch, mỗi file một cửa sổ Revit.
- **My Schedule (Lịch của tôi)**: xem, xóa lịch, xem báo cáo và nhật ký.
- **PC Check (Kiểm tra máy)**: kiểm tra máy có Sleep / Hibernate được và có cho phép *wake timers* không, có nút sửa giúp, không cần quyền admin.
- **Updates (Cập nhật)** (mới ở 1.3): cài [bản phát hành](../../releases) mới nhất rồi Reload pyRevit, Revit và model vẫn mở.
- **Sync & Sleep**: Sync with Central các file đang mở, hẹn giờ mở lại, đóng Revit và các app khác đang mở (app nào hỏi lưu thì bấm Lưu), đếm ngược 60 giây (có nút Hủy) rồi cho máy Hibernate, Sleep hoặc Shut down. App nào không đóng được thì máy vẫn bật và có báo cáo PDF ghi lý do. Cũng có thể đóng Revit **không Sync** (mới ở 1.4): thay đổi chỉ lưu trên máy này.
- **Shut down khi máy đang khóa màn hình** (mới ở 1.0.1): Windows không cho tắt máy bình thường khi đang khóa, ví dụ máy công ty sau khi ngắt TeamViewer. App sẽ ép tắt, nhưng chỉ khi không còn Revit nào đang mở.
- Hỗ trợ Revit Server / file central (dùng lại bản local + Reload Latest), ACC / BIM 360 và file thường. Luôn mở tất cả workset.
- Mở bù khi máy lỡ giờ hẹn (trong 12 tiếng, khi bạn đăng nhập hoặc mở khóa), tự xử lý một số hộp thoại đã biết (Communication Error, Unresolved References...) và ghi **báo cáo PDF** mỗi lần tự mở: hộp thoại nào đã hiện, lúc mấy giờ, app đã bấm gì.

### Yêu cầu
- Windows 10/11.
- Autodesk Revit 2022 trở lên (đã dùng thực tế trên Revit 2026).
- [pyRevit](https://github.com/pyrevitlabs/pyRevit) đã cài.
- Máy cho phép Sleep hoặc Hibernate và bật *Allow wake timers* (nút **PC Check** sẽ kiểm tra).

### Cài đặt
Dùng [nút Download](#revit-auto-open) ở đầu trang. Bộ cài chép app vào `%APPDATA%\pyRevit\Extensions`. Nếu máy đã có app, kể cả ở thư mục extension riêng, bộ cài cập nhật ngay tại đó và giữ nguyên lịch hẹn, tab đã đổi tên và các nút riêng của bạn. Từ bản 1.3 cũng có thể cập nhật bằng nút **Updates**.

Không chạy được file cài: tab pyRevit > Settings > Custom Extension Directories > thêm thư mục chứa `RevitAutoOpen.extension` > Save Settings and Reload.

Gỡ: bấm đúp **Uninstall** trong thư mục `data` (xóa hết lịch hẹn và extension).

### Cách dùng
1. Mở file cần mở sẵn, bấm **Set Timer**, chọn ngày giờ (sớm hơn giờ bạn tới bằng thời gian mở file).
2. Cuối ngày bấm **Sync & Sleep**, hoặc tự Sync, đóng Revit rồi cho máy Sleep / Hibernate. Đừng Shut down, Sign out hay Restart, vì như vậy lịch sẽ không chạy đúng giờ.
3. Sáng tới, file đã mở sẵn. Báo cáo PDF nằm ở `Documents\Revit Auto Open - Bao cao`.

Hướng dẫn chi tiết: [HUONG-DAN.md](docs/HUONG-DAN.md). Các phiên bản: [CHANGELOG.md](docs/CHANGELOG.md).

---

## Contributing / Đóng góp
See [CONTRIBUTING.md](.github/CONTRIBUTING.md).

## Support / Ủng hộ
If this tool saves you time, you can support the author by bank transfer:

Nếu công cụ này giúp ích cho bạn, bạn có thể ủng hộ tác giả qua chuyển khoản:

- **Bank Name:** Military Commercial Joint Stock Bank (MB Bank)
- **Account Holder:** NGUYEN SY KHAI
- **Account Number:** 999262002
- **SWIFT Code:** MSCBVNVX
- **Receiving Currency:** VND

Note: If sending via Wise, please select VND as the receiving currency.

Lưu ý: Nếu chuyển qua Wise, hãy chọn VND làm loại tiền nhận.

VietQR (scan with any Vietnamese banking app / quét bằng app ngân hàng Việt Nam):

<img src=".github/vietqr.jpg" alt="VietQR NGUYEN SY KHAI 999262002" width="220">

## License
[MIT](LICENSE) © 2026 Nguyen Sy Khai
