# Revit Auto Open

**Version 1.0** · [Releases](../../releases)

pyRevit extension that wakes your Windows PC from Sleep or Hibernate at a chosen time, starts Revit and opens your heavy models before you arrive. At the end of the day it can Sync with Central, close Revit and put the PC to rest for you.

[English](#english) · [Tiếng Việt](#tiếng-việt)

![Trước và sau khi dùng Revit Auto Open](.github/demo.gif)

*Trước: sáng tới mới mở file, ngồi chờ cả tiếng. Sau: máy tự thức dậy, mở sẵn từng file và tự xử lý các hộp thoại thường gặp.*

## Cài đặt nhanh

Cần có Windows 10/11, Autodesk Revit 2022–2027 và [pyRevit](https://github.com/pyrevitlabs/pyRevit) đã cài sẵn (đây là bản chạy trên pyRevit).

1. Vào trang [Release v1.0](https://github.com/khai65kdec-art/revit-auto-open/releases/tag/v1.0), tải **Source code (zip)** và giải nén.
2. Bấm đúp **cai-dat.bat**. Các file của app chưa được ký số, nên Windows SmartScreen có thể hiện cảnh báo "Windows protected your PC". Khi đó bạn bấm **More info** rồi bấm **Run anyway**. File này chỉ chép extension vào `%APPDATA%\pyRevit\Extensions` và không cần quyền admin.
3. Mở Revit (nếu Revit đang mở thì vào tab pyRevit và bấm Reload), vào tab **Auto Open** và bấm **PC Check** một lần để kiểm tra máy.

Giới hạn đã biết:
- Lịch chỉ chạy đúng giờ khi máy đang Sleep hoặc Hibernate và bạn vẫn đăng nhập. Nếu máy bị Shut down, Sign out hoặc Restart, app sẽ mở bù khi bạn đăng nhập lại.
- Máy phải bật *Allow wake timers*. Một số máy công ty bị IT khóa tùy chọn này, khi đó cần nhờ IT bật giúp.
- Mỗi lịch mở tối đa 4 file, mỗi file trong một cửa sổ Revit riêng.
- App chỉ tự bấm các hộp thoại đã biết. Hộp thoại lạ được để nguyên cho bạn tự xem và được ghi trong báo cáo PDF.

---

## English

Large Revit projects can take an hour to open. Revit Auto Open schedules the PC to wake itself, start Revit and open your models, so they are ready when you sit down.

### Features
- **Set Timer**: wake the PC (from Sleep or Hibernate) at a chosen time and open the models that are open now, in the same Revit version. One-time or weekly, any number of schedules, up to 4 models each, one Revit window per model.
- **My Schedule**: list and delete schedules, view reports and logs.
- **PC Check**: checks Sleep / Hibernate support and *Allow wake timers*, with a fix button that needs no admin rights.
- **Sync & Sleep**: Sync with Central all open models, schedule them to reopen, close Revit, count down 60 seconds (with Cancel), then Hibernate, Sleep or Shut down.
- Works with Revit Server / central files (reuses the local copy + Reload Latest), ACC / BIM 360 and normal files. Always opens all worksets.
- Catch-up open when a schedule was missed, handles a few known dialogs (Communication Error, Unresolved References...) and writes a **PDF report** for each auto-open: which dialogs appeared, when, and what the app pressed.

### Requirements
- Windows 10/11.
- Autodesk Revit 2022 or later (used in production on Revit 2026).
- [pyRevit](https://github.com/pyrevitlabs/pyRevit) installed.
- The PC must allow Sleep or Hibernate with *Allow wake timers* enabled (**PC Check** tells you).

### Install
1. Download the repo (Code > Download ZIP) and unzip it.
2. Double-click **cai-dat.bat**. It copies `RevitAutoOpen.extension` to `%APPDATA%\pyRevit\Extensions`; no admin rights needed.
3. Start Revit (or, if it is open: pyRevit tab > Reload). You will see the **Auto Open** tab with 4 buttons.
4. Click **PC Check** once.

If cai-dat.bat can't run: pyRevit tab > Settings > Custom Extension Directories > add the folder that contains `RevitAutoOpen.extension` > Save Settings and Reload.

Uninstall: double-click **go-cai-dat.bat** (removes schedules and the extension).

### Usage
1. Open the model, click **Set Timer** and pick a date and time (earlier than your arrival by the time the model takes to open).
2. At the end of the day click **Sync & Sleep**, or sync, close Revit and put the PC to Sleep / Hibernate yourself. Don't Shut down, Sign out or Restart, or the schedule won't run on time.
3. In the morning your models are open. PDF reports are saved in `Documents\Revit Auto Open - Bao cao`.

The detailed guide ([HUONG-DAN.md](HUONG-DAN.md)) and the changelog ([CHANGELOG.md](CHANGELOG.md)) are in Vietnamese.

---

## Tiếng Việt

Dự án nặng có khi mở file mất cả tiếng. Revit Auto Open hẹn giờ cho máy tự thức dậy, mở Revit và mở sẵn file, tới nơi là làm luôn.

### Tính năng
- **Set Timer (Hẹn giờ)**: hẹn giờ máy tự thức (từ Sleep hoặc Hibernate) và mở các file đang mở bằng đúng phiên bản Revit đó. Hẹn một lần hoặc lặp lại hằng tuần, nhiều lịch cùng lúc, tối đa 4 file mỗi lịch, mỗi file một cửa sổ Revit.
- **My Schedule (Lịch của tôi)**: xem, xóa lịch, xem báo cáo và nhật ký.
- **PC Check (Kiểm tra máy)**: kiểm tra máy có Sleep / Hibernate được và có cho phép *wake timers* không, có nút sửa giúp, không cần quyền admin.
- **Sync & Sleep**: Sync with Central các file đang mở, hẹn giờ mở lại, đóng Revit, đếm ngược 60 giây (có nút Hủy) rồi cho máy Hibernate, Sleep hoặc Shut down.
- Hỗ trợ Revit Server / file central (dùng lại bản local + Reload Latest), ACC / BIM 360 và file thường. Luôn mở tất cả workset.
- Mở bù khi máy lỡ giờ hẹn, tự xử lý một số hộp thoại đã biết (Communication Error, Unresolved References...) và ghi **báo cáo PDF** mỗi lần tự mở: hộp thoại nào đã hiện, lúc mấy giờ, app đã bấm gì.

### Yêu cầu
- Windows 10/11.
- Autodesk Revit 2022 trở lên (đã dùng thực tế trên Revit 2026).
- [pyRevit](https://github.com/pyrevitlabs/pyRevit) đã cài.
- Máy cho phép Sleep hoặc Hibernate và bật *Allow wake timers* (nút **PC Check** sẽ kiểm tra).

### Cài đặt
1. Tải repo về (Code > Download ZIP) và giải nén.
2. Bấm đúp **cai-dat.bat**. File này chép `RevitAutoOpen.extension` vào `%APPDATA%\pyRevit\Extensions`, không cần quyền admin.
3. Mở Revit (nếu đang mở: tab pyRevit > Reload). Sẽ có tab **Auto Open** với 4 nút.
4. Bấm **PC Check** một lần.

Không chạy được cai-dat.bat: tab pyRevit > Settings > Custom Extension Directories > thêm thư mục chứa `RevitAutoOpen.extension` > Save Settings and Reload.

Gỡ: bấm đúp **go-cai-dat.bat** (xóa lịch hẹn và extension).

### Cách dùng
1. Mở file cần mở sẵn, bấm **Set Timer**, chọn ngày giờ (sớm hơn giờ bạn tới bằng thời gian mở file).
2. Cuối ngày bấm **Sync & Sleep**, hoặc tự Sync, đóng Revit rồi cho máy Sleep / Hibernate. Đừng Shut down, Sign out hay Restart, vì như vậy lịch sẽ không chạy đúng giờ.
3. Sáng tới, file đã mở sẵn. Báo cáo PDF nằm ở `Documents\Revit Auto Open - Bao cao`.

Hướng dẫn chi tiết: [HUONG-DAN.md](HUONG-DAN.md). Các phiên bản: [CHANGELOG.md](CHANGELOG.md).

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
