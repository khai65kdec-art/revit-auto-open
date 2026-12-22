# Revit Auto Open – Hướng dẫn nhanh
_v1.0.1 · Nguyen Sy Khai_

Trước khi về, hẹn giờ rồi cho máy **Hibernate** hoặc **Sleep**. Tới giờ máy tự thức, mở Revit và mở sẵn file.

## Cài (1 lần, không cần admin)
1. Máy phải có **pyRevit**.
2. Giải nén zip, bấm đúp **cai-dat.bat**.
3. Mở Revit (nếu đang mở: tab **pyRevit > Reload**). Sẽ có tab **Auto Open** với 4 nút: Set Timer, My Schedule, Sync & Sleep, PC Check.
4. Bấm **PC Check**. Cần dấu ✔ ở *Allow wake timers*; thiếu thì bấm **Sửa giúp tôi**, máy chặn thì nhờ IT bật.

> Nếu cai-dat.bat không chạy được: tab pyRevit > Settings > **Custom Extension Directories** > thêm thư mục chứa `RevitAutoOpen.extension` > Save Settings and Reload.

## Set Timer (hẹn giờ)
1. Mở file cần mở sẵn (Revit Server, ổ mạng, ACC / BIM 360 hoặc file thường) bằng **đúng bản Revit** sẽ dùng.
2. Bấm **Set Timer**, chọn *Chỉ một lần* hoặc *Lặp lại hằng tuần*, rồi **Lưu lịch**. Mỗi lịch tối đa 4 file, mỗi file một cửa sổ Revit. Hẹn được nhiều lịch.
3. Hẹn sớm hơn giờ tới bằng thời gian mở file (file mở 1 tiếng thì hẹn trước 1 tiếng).
4. Lần đầu nên bấm **Chạy thử sau 3 phút**: đóng Revit, cho máy Sleep, đợi máy tự thức và mở file.

## Cuối ngày: Sync & Sleep
1. Chọn file cần Sync / Lưu.
2. Chọn **Hibernate** (nên chọn), **Sleep** hoặc **Shut down**. Shut down thì lịch hẹn không chạy được.
3. Chọn ngày giờ mở lại các file đó (không có bước này nếu chọn Shut down).

App Sync, đóng Revit, đóng các app khác (app nào hỏi lưu thì bấm Lưu), đếm ngược 60 giây có nút **Hủy**, rồi máy nghỉ.
- **Sync lỗi**: app lưu bản local, để nguyên Revit, máy vẫn nghỉ nhưng không Shut down. Lần sau máy thức, báo cáo tự mở để bạn Sync lại.
- **App khác không đóng được**: máy vẫn bật, báo cáo PDF ghi tên app.
- **Shut down khi máy đang khóa màn hình**: app ép tắt, trừ khi còn một Revit khác đang mở.

Không dùng nút này thì tự Sync, đóng Revit rồi cho máy Hibernate / Sleep. Laptop thì cắm sạc.

## My Schedule (lịch và báo cáo)
- Xem lịch, tích ô rồi **Xóa lịch đã chọn**, hoặc **Tắt tất cả**.
- **Xem báo cáo**: mỗi lần tự mở có 1 file PDF trong `Documents\Revit Auto Open - Bao cao`, ghi hộp thoại nào đã hiện, lúc mấy giờ, app đã bấm gì.
- **Xem nhật ký**: file `%APPDATA%\RevitAutoOpen-pyRevit\<bản Revit>\log.txt`.

## Hộp thoại app tự bấm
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

## Khi mở file
- File central: dùng lại bản local cũ + **Reload Latest**, hoặc tạo local mới (bản cũ chuyển vào `RevitAutoOpen_backup`, không xóa).
- Luôn mở tất cả workset.
- Giữ máy thức tối đa 4 tiếng cho tới khi bạn dùng máy.

## Lưu ý
- Lịch chạy khi bạn **vẫn đăng nhập** (khóa màn hình được). Shut down, Sign out, Restart thì lịch không chạy đúng giờ.
- Lỡ giờ: trong vòng 12 tiếng, khi bạn đăng nhập hoặc mở khóa máy, app tự mở bù và ghi lý do vào báo cáo.

## Gỡ
1. **My Schedule > Tắt tất cả** để xóa lịch.
2. Bấm đúp **go-cai-dat.bat**.
