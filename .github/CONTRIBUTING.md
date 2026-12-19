# Contributing / Đóng góp

Cảm ơn bạn quan tâm tới Revit Auto Open! / Thanks for your interest in Revit Auto Open!

## Báo lỗi / Reporting bugs
Mở một [Issue](https://github.com/khai65kdec-art/revit-auto-open/issues) và ghi / Open an [Issue](https://github.com/khai65kdec-art/revit-auto-open/issues) with:
- Phiên bản Revit, pyRevit, Windows và phiên bản app (xem `CHANGELOG.md`). / Revit, pyRevit and Windows versions, and the app version.
- Bạn đã làm gì, mong đợi gì, thực tế ra sao. / What you did, what you expected, what happened.
- Nhật ký `%APPDATA%\RevitAutoOpen-pyRevit\<Revit version>\log.txt` và, nếu có, báo cáo PDF. / The log file above and, if any, the PDF report.

**Trước khi đính kèm, xóa tên dự án, tên file, đường dẫn máy chủ và mọi thông tin của công ty.** / **Before attaching, remove project names, file names, server paths and any company information.**

Đề xuất tính năng cũng gửi qua Issues. / Feature ideas are welcome as Issues too.

## Gửi thay đổi / Pull requests
1. Fork repo, tạo nhánh mới từ `main` (ví dụ `fix/dialog-close`). / Fork, then branch from `main`.
2. Mỗi pull request chỉ làm một việc, mô tả rõ thay đổi và lý do. / One change per pull request, with what and why.
3. Code chạy trên IronPython 2.7 của pyRevit: không dùng cú pháp Python 3 (f-string...). / Code runs on pyRevit's IronPython 2.7: no Python 3-only syntax (f-strings etc.).
4. Thử trên Revit thật trước khi gửi, ghi rõ phiên bản Revit đã thử. Không đưa file Revit, báo cáo hay dữ liệu dự án vào repo. / Test in a real Revit first and say which version. Don't commit Revit files, reports or project data.
5. Cập nhật `CHANGELOG.md` nếu thay đổi ảnh hưởng tới người dùng. / Update `CHANGELOG.md` for user-facing changes.

Gửi thay đổi nghĩa là bạn đồng ý phát hành nó theo [giấy phép MIT](../LICENSE). / By contributing you agree to license your work under the [MIT License](../LICENSE).
