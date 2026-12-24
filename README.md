# Revit Auto Open

Your heavy Revit models, already open when you arrive. / Tới nơi là file Revit nặng đã mở sẵn.

<a href="https://github.com/khai65kdec-art/revit-auto-open/archive/refs/heads/download.zip"><img src=".github/download.png" alt="Download Revit Auto Open" width="340"></a>

**Version 1.4** · [Guide / Hướng dẫn](docs/HUONG-DAN.md) · [Changelog](docs/CHANGELOG.md) · [Releases](../../releases)

![Before and after](.github/demo.gif)

## English

### Install
1. Click **Download**, right-click the zip > **Extract All**.
2. Double-click **Install-RevitAutoOpen**. No admin rights needed.
3. Start Revit (if it is open: pyRevit tab > **Reload**), tab **Auto Open** > **PC Check**.

Needs Windows 10/11, Revit 2022–2027 and [pyRevit](https://github.com/pyrevitlabs/pyRevit). The file is not signed, so Windows may ask first: **Run**, or **More info** > **Run anyway**. On a company PC, IT may block it.

### Buttons
- **Set Timer**: wakes the PC at a chosen time, starts Revit and opens your models. Once or weekly, up to 4 models.
- **Sync & Sleep**: syncs, closes Revit and your other apps, then Hibernate, Sleep or Shut down. Can also close **without syncing**.
- **My Schedule**: your schedules, PDF reports and log.
- **PC Check**: checks that the PC can wake itself.
- **Updates**: installs the latest version.

### Good to know
- Leave the PC in **Hibernate** or **Sleep**. After Shut down, Sign out or Restart, files only open when you sign in again.
- Cloud models (ACC / BIM 360): sync before you leave. Auto-open takes the latest cloud version and **drops unsynced changes**.

---

## Tiếng Việt

### Cài đặt
1. Bấm **Download**, chuột phải vào file zip > **Extract All**.
2. Bấm đúp **Install-RevitAutoOpen**, không cần quyền admin.
3. Mở Revit (đang mở thì tab pyRevit > **Reload**), tab **Auto Open** > **PC Check**.

Cần Windows 10/11, Revit 2022–2027 và [pyRevit](https://github.com/pyrevitlabs/pyRevit). File chưa ký số nên Windows có thể hỏi: bấm **Run**, hoặc **More info** > **Run anyway**. Máy công ty có thể bị IT chặn.

### Các nút
- **Set Timer**: tới giờ hẹn máy tự thức, mở Revit và mở sẵn file. Hẹn một lần hoặc hằng tuần, tối đa 4 file.
- **Sync & Sleep**: Sync, đóng Revit và các app khác, rồi Hibernate, Sleep hoặc Shut down. Cũng có thể đóng **không Sync**.
- **My Schedule**: lịch đã hẹn, báo cáo PDF và nhật ký.
- **PC Check**: kiểm tra máy có tự thức được không.
- **Updates**: cài bản mới nhất.

### Cần biết
- Khi về để máy **Hibernate** hoặc **Sleep**. Nếu Shut down, Sign out hay Restart thì file chỉ mở khi bạn đăng nhập lại.
- File cloud (ACC / BIM 360): Sync trước khi về. App tự mở bản mới nhất trên cloud và **bỏ thay đổi chưa Sync**.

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
