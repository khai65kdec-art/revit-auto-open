# Revit Auto Open (bản pyRevit) – Hướng dẫn nhanh
_v0.6 · Nguyen Sy Khai (ARC)_

Hôm nào cần vào việc sớm: hẹn giờ trước khi về, tối cho máy **Sleep**. Sáng máy tự thức, mở Revit và mở sẵn file. Tới nơi là làm luôn.

## Cài (1 lần, không cần admin)
1. Máy phải có **pyRevit** (công ty đã cài).
2. Giải nén zip, bấm đúp **cai-dat.bat**.
3. Mở Revit (nếu đang mở: tab **pyRevit > Reload**). Sẽ có tab **Auto Open** với 3 nút.
4. Bấm **Kiểm tra máy**. Cần 2 dấu ✔: *Sleep (S3)* và *Allow wake timers*. Nếu thiếu wake timers, bấm **Sửa giúp tôi**; máy chặn thì nhờ IT bật.

> Nếu cai-dat.bat không chạy được: tab pyRevit > Settings > **Custom Extension Directories** > thêm thư mục chứa `RevitAutoOpen.extension` > Save Settings and Reload.

## Hẹn giờ
1. Mở file cần mở sẵn (Revit Server, ổ mạng, ACC/BIM 360 hoặc file thường) bằng **đúng bản Revit** sẽ dùng.
2. Bấm **Hẹn giờ mở file này**, chọn *Chỉ một lần* (ngày + giờ) hoặc *Lặp lại hằng tuần* (giờ + thứ).
3. Hẹn sớm hơn giờ tới công ty bằng thời gian mở file (file mở 1 tiếng thì hẹn trước 1 tiếng).
4. Lần đầu nên bấm **Chạy thử sau 3 phút**: đóng Revit, cho máy Sleep, đợi máy tự thức và mở file.

## Cuối ngày
Lưu / Sync, đóng Revit, rồi **Start > Power > Sleep**. Không Shut down, không Sign out, không Restart. Laptop thì cắm sạc.

## Xem kết quả
Nút **Lịch của tôi**: xem lịch, tắt lịch, xem nhật ký. File nhật ký: `%APPDATA%\RevitAutoOpen-pyRevit\<bản Revit>\log.txt`.

## Báo cáo sau mỗi lần tự mở
- Mỗi lần app tự mở file sẽ có 1 file PDF trong **Documents\Revit Auto Open - Bao cao**: hộp thoại nào đã hiện, lúc mấy giờ, nội dung gì, app đã bấm gì.
- Khi bạn tới và chạm chuột / bàn phím, báo cáo tự mở ra. Xem lại: **Lịch của tôi > Xem báo cáo**.
- App chỉ tự bấm 3 hộp thoại: *Communication Error* (Close), *Unresolved References* (Ignore and continue), *DWG lớn hơn 20 miles* (Cancel). Hộp thoại khác app **không bấm**, để bạn tự xem, và đánh dấu màu cam trong báo cáo.
- Hộp thoại *Security - Unsigned Add-In* hiện trước khi app chạy: bấm **Always Load** một lần, Revit sẽ nhớ.

## App làm gì khi mở file
- Revit Server / file central: dùng lại bản local cũ + **Reload Latest** (hoặc tạo local mới; local cũ được chuyển vào `RevitAutoOpen_backup`, không xóa).
- Mở đúng các workset như lần cuối bạn đóng file.
- Không sửa, không Sync, không mượn phần tử nào.
- Giữ máy thức tới khi bạn dùng máy (tối đa 4 tiếng), rồi trả lại chế độ Sleep bình thường.

## Gỡ
Bấm đúp **go-cai-dat.bat** (xóa lịch hẹn và extension).

## Lưu ý
- Lịch chạy khi bạn **vẫn đăng nhập** (khóa màn hình được). Sign out / Restart / Shut down thì không chạy.
- Đang dùng bản v0.4 (add-in C#): gỡ v0.4 trước để không bị hai tab "Auto Open".
