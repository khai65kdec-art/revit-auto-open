# Revit Auto Open (pyRevit) – Nhật ký phiên bản
_Tác giả: Nguyen Sy Khai_

## v1.1 (23/12/2026)
- Icon mới cho 4 nút: một màu, nét mảnh, đơn giản. Có bản riêng cho nền sáng và nền tối của Revit.

## v1.0.2 (22/12/2026)
- Sửa lỗi: go-cai-dat.bat nay xóa hết lịch hẹn. Trước đây các lịch tạo từ v0.9 trở đi vẫn còn sau khi gỡ, máy vẫn tự thức và mở Revit.

## v1.0.1 (22/12/2026)
- Sửa lỗi: chọn Shut down trong Sync & Sleep mà máy đang khóa màn hình (ví dụ máy công ty, TeamViewer tự khóa máy khi ngắt kết nối) thì Windows từ chối lệnh tắt (mã 1271) và máy vẫn bật. Nay app gửi lại lệnh tắt có ép (/f), chỉ trong trường hợp này và chỉ khi không còn Revit nào đang mở.
- Thông báo "Máy KHÔNG tắt được" ghi rõ lý do thay vì "không rõ".
- Viết lại README và HUONG-DAN cho đúng với app hiện tại.

## v1.0 (19/12/2026)
- Bản ổn định đầu tiên, phát hành trên GitHub. Tính năng giống v0.25: Set Timer, My Schedule, PC Check, Sync & Sleep.
- Tab trên Revit đổi tên thành "Auto Open" (trước là "K8Lab"). Tên tác giả không còn "(ARC)".
- Thêm README (tiếng Anh và tiếng Việt), CONTRIBUTING và giấy phép MIT.

## v0.25 (18/12/2026)
- Sync & Sleep / Shut down: cửa sổ Claude được thu nhỏ xuống taskbar (vẫn chạy ngầm), không bị đóng.

## v0.24 (18/12/2026)
- Shut down: trước khi tắt máy, app đóng Autodesk Desktop Connector (lần trước nó chặn tắt máy). Không ép tắt. Nếu Windows vẫn bị chặn thì ghi tên app chặn vào log, giữ máy bật và hiện thông báo.

## v0.23 (16/12/2026)
- Bỏ hết chữ "sáng mai" trong Sync & Sleep (câu chọn Hibernate / Shut down, thông báo sync lỗi, chú thích nút).

## v0.22 (16/12/2026)
- Sync & Sleep, bảng "Bắt đầu?": bỏ chữ "Sáng mai", chỉ ghi "Mở lại lúc HH:MM ngày dd/mm/yyyy: <file>" (bỏ "(ACC / BIM 360)").

## v0.21 (16/12/2026)
- Lịch của tôi: dạng bảng (Chọn, Giờ, Ngày, File, Cách mở, Trạng thái) với dòng tóm tắt lịch sắp tới; tích ô rồi bấm "Xóa lịch đã chọn" để xóa ngay; bỏ phần nhật ký khỏi màn hình chính.
- Lịch một lần đã qua giờ không còn hiện. App vẫn giữ ngầm 1 ngày để mở bù, rồi tự xóa cả lịch và tác vụ Windows.

## v0.20 (16/12/2026)
- Sync & Sleep: trước khi đóng Revit, app tắt máy chủ T3Lab MCP của Revit đó (lệnh dừng có sẵn của T3Lab), để T3Lab không làm Revit bị đóng đột ngột lúc đang tắt. Không tắt được thì ghi log và làm tiếp như cũ. Lần mở Revit sau T3Lab vẫn chạy bình thường.

## v0.19 (16/12/2026)
- Sync & Sleep: thứ tự mới: Sync xong -> bảng "Đang chờ Revit tắt hẳn... đã chờ X phút Y giây" (có nút Hủy) -> đóng các app khác -> đếm ngược 60 giây (có nút Hủy) -> máy nghỉ.
- App ẩn xuống khay khi bấm X (Teams, WhatsApp, Zalo...) được coi là đã đóng, máy vẫn nghỉ.

## v0.18 (16/12/2026)
- Sync & Sleep: sau 60 giây đếm ngược, app đóng tất cả các app khác đang mở (Chrome, Teams, AutoCAD...). App nào hỏi lưu thì bấm Lưu (hoặc Yes). App hỏi tên file (Save As) hoặc không đóng được sau 45 giây thì để nguyên, máy KHÔNG nghỉ, có báo cáo PDF.
- Không đóng: Revit, Claude, Windows, cửa sổ dòng lệnh, phần mềm điều khiển từ xa (AnyDesk, TeamViewer, UltraViewer...).

## v0.17 (16/12/2026)
- Bước 3/3 của Sync & Sleep thành một cửa sổ chọn ngày và giờ mở lại trực tiếp (không còn nút giờ cố định, không còn nút "Không cần mở lại"). Muốn không hẹn mở lại thì chọn Shut down ở bước 2.

## v0.16 (16/12/2026)
- Nút Sync & Sleep thêm bước 3/3: "Sáng mai mở lại các file này lúc mấy giờ?". Chọn giờ xong, app tự tạo lịch đánh thức máy và mở lại đúng các file vừa sync, mỗi file một Revit (tối đa 4 file). Có thể chọn "Không cần mở lại". Bấm Hủy ở bước cuối thì lịch vừa tạo cũng bị xóa.

## v0.15 (15/12/2026)
- Dùng Hibernate: nút Sync & Sleep có thêm lựa chọn Hibernate (nên chọn, giống nút nguồn của máy), vẫn giữ Sleep và Shut down. Sync lỗi mà đã chọn Shut down thì máy Hibernate (Revit vẫn giữ nguyên).
- Lịch hẹn đánh thức máy từ Hibernate hoặc Sleep. Báo cáo lỡ lịch coi Hibernate là máy nghỉ bình thường (không phải tắt máy).

## v0.14 (15/12/2026)
- Báo cáo luôn có PDF: nếu Revit bị đóng giữa chừng khi đang mở file, app (chạy bên ngoài Revit) ghi thêm dòng "Revit đã bị đóng đột ngột" vào báo cáo và xuất PDF ngay. Báo cáo cũ còn ở dạng HTML cũng được xuất PDF ở lần mở Revit sau.

## v0.13 (15/12/2026)
- Mỗi file luôn mở trong một cửa sổ Revit riêng (tối đa 4), các Revit khởi động cách nhau 30 giây. Lý do: mở file thứ 2 trong cùng một Revit làm Revit bị đóng (lỗi của Revit, gặp sáng 15/12).

## v0.12 (15/12/2026)
- Khi mở file cloud mà gặp hộp thoại "Saved Changes Not Synchronized", app tự chọn "Discard my changes and open the latest version of the model" (bỏ thay đổi chưa sync, mở bản mới nhất). Báo cáo PDF ghi tên file và giờ.

## v0.11 (14/12/2026)
- Sync & Sleep: nếu có file Sync lỗi, app lưu bản local của file đó (không mất việc), các file khác vẫn Sync tiếp, Revit để nguyên (không đóng), rồi vẫn đếm ngược 60 giây có nút Hủy và cho máy Sleep. Trường hợp này máy luôn Sleep, không bao giờ Shut down. Sáng máy dậy tự mở báo cáo ghi rõ file nào lỗi để Sync lại.

## v0.10 (14/12/2026)
- Nút mới "Sync & Sleep": chọn file cần Sync (mặc định mọi file central / ACC và file có thay đổi chưa lưu), chọn Sleep (nên chọn) hay Shut down. App Sync with Central từng file (trả lại workset, lưu bản local), lưu các file thường, ghi báo cáo PDF, đóng Revit, rồi đếm ngược 60 giây có nút Hủy trước khi máy Sleep / Shut down.
- Sync lỗi (mất mạng, mất file central...): app dừng ngay, Revit vẫn mở, máy không nghỉ, báo cáo ghi lỗi.
- Chọn Shut down khi đang có lịch hẹn: app cảnh báo vì máy tắt hẳn thì sáng mai lịch không chạy.

## v0.9 (14/12/2026)
- Hẹn được NHIỀU lịch, không giới hạn: mỗi lần bấm "Hẹn giờ mở file này" > Lưu là thêm một lịch mới (giờ và file riêng), các lịch cũ vẫn giữ nguyên. Ví dụ: 7:30 sáng mở file A, 13:00 mở file B.
- "Lịch của tôi" liệt kê tất cả lịch. Nút "Xóa lịch": chọn một hay nhiều lịch để xóa (lỡ hẹn nhầm). Nút "Tắt tất cả": tắt hết các lịch.
- Mỗi lịch có tác vụ Windows và phần mở bù riêng. Lịch cũ (bản 0.8) được tự chuyển sang dạng mới.

## v0.8 (10/12/2026)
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

## v0.7 (09/12/2026)
- Hẹn tối đa 4 file cho một lịch: mở lần lượt trong một Revit, hoặc mở song song (mỗi Revit mở một phần, tối đa 2 Revit cùng lúc).
- Lỡ giờ (máy Shut down / Sign out / không thức dậy): khi bạn đăng nhập lại hoặc mở khóa máy (trong vòng 12 tiếng sau giờ hẹn), app tự mở file bù, báo cáo ghi "mở bù" kèm nguyên nhân. Mỗi lịch chỉ mở bù 1 lần; nếu file đã mở đúng giờ thì không mở lại.
- Báo cáo PDF cả khi lịch bị lỡ: đọc nhật ký Windows để chỉ ra máy đã làm gì đêm qua (Sleep, Sign out, Shut down...) và cần làm gì.
- Cửa sổ hẹn giờ có cảnh báo: Shut down, Sign out, Restart hay nút nguồn (nếu đặt là Shut down) làm lịch không chạy đúng giờ.
- Nút "Kiểm tra máy" cho biết thêm nút nguồn đang đặt là gì và Fast Startup.

## v0.6 (08/12/2026)
- Sửa lỗi: trên Revit 2025 trở lên, phần tự mở file không chạy (lỗi "Cannot import name Process" khi Revit khởi động).
- Báo cáo PDF sau mỗi lần tự mở file: liệt kê mọi hộp thoại đã hiện (giờ, nội dung) và app đã bấm gì. Báo cáo tự hiện khi bạn quay lại dùng máy; xem lại bằng nút "Lịch của tôi" > "Xem báo cáo". Lưu ở Documents\Revit Auto Open - Bao cao.
- App chỉ tự bấm 3 hộp thoại đã duyệt: Communication Error (Close, kể cả hiện lại nhiều lần), Unresolved References (Ignore and continue), DWG lớn hơn 20 miles (Cancel). Mọi hộp thoại khác để nguyên cho bạn và được ghi vào báo cáo.

## v0.5 (08/12/2026)
- Làm lại app thành extension pyRevit (công ty đã cài pyRevit): không cần file .exe, không còn cảnh báo SmartScreen, không cần quyền admin.
- Tab "Auto Open" có 3 nút: Hẹn giờ mở file này, Lịch của tôi, Kiểm tra máy (thay cho cửa sổ cài đặt RevitAutoOpen-CaiDat.exe).
- Giữ nguyên cách hoạt động của v0.4: chỉ dùng Sleep; "Chỉ một lần" (mặc định) hoặc "Lặp lại hằng tuần"; Revit Server / file central (dùng lại bản local + Reload Latest), ACC / BIM 360, file thường; nút chạy thử sau 3 phút.
- Một bộ cài dùng cho mọi bản Revit 2022–2027 có pyRevit.
- Cài bằng cai-dat.bat, gỡ bằng go-cai-dat.bat.
