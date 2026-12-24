# Revit Auto Open – Quick guide
_v1.4 · Nguyen Sy Khai_

## English

### Install
1. Install **pyRevit** first (once).
2. Download the [zip](https://github.com/khai65kdec-art/revit-auto-open/archive/refs/heads/download.zip), right-click > **Extract All**.
3. Double-click **Install-RevitAutoOpen**.
4. Start Revit (if it is open: pyRevit tab > **Reload**), tab **Auto Open** > **PC Check**.

### Use
1. Open your files, click **Set Timer**, pick a time, **Save**.
2. When you leave, click **Sync & Sleep** and choose **Hibernate** or **Sleep**. Don't Shut down, Sign out or Restart, or the schedule won't run on time.
3. In the morning the files are open. Reports: **My Schedule** > **View reports**.

New version: click **Updates**. Uninstall: double-click **Uninstall** in the `data` folder.

### Careful
- Cloud files (ACC / BIM 360): sync before you leave. Auto-open takes the latest cloud version and **drops unsynced changes**.
- **Close Revit without syncing** saves on this PC only. Central does not get your changes.
- Invalid dimensions are deleted when a file opens. Each one is listed in the report.

---

## Tiếng Việt

### Cài
1. Máy phải có **pyRevit** (cài 1 lần).
2. Tải [file zip](https://github.com/khai65kdec-art/revit-auto-open/archive/refs/heads/download.zip), chuột phải > **Extract All**.
3. Bấm đúp **Install-RevitAutoOpen**.
4. Mở Revit (đang mở thì tab pyRevit > **Reload**), tab **Auto Open** > **PC Check**.

### Dùng
1. Mở file cần dùng, bấm **Set Timer**, chọn giờ, **Save**.
2. Khi về bấm **Sync & Sleep**, chọn **Hibernate** hoặc **Sleep**. Đừng Shut down, Sign out hay Restart, lịch sẽ không chạy đúng giờ.
3. Sáng tới file đã mở sẵn. Báo cáo: **My Schedule** > **View reports**.

Có bản mới: bấm **Updates**. Gỡ: bấm đúp **Uninstall** trong thư mục `data`.

### Cẩn thận
- File cloud (ACC / BIM 360): Sync trước khi về. App tự mở bản mới nhất trên cloud và **bỏ thay đổi chưa Sync**.
- **Close Revit without syncing** chỉ lưu trên máy này, Central không nhận thay đổi.
- Dim bị lỗi sẽ bị xóa khi mở file, từng dim được ghi trong báo cáo.
