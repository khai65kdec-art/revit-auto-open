# Contributing / Đóng góp

Thanks for your interest in Revit Auto Open! / Cảm ơn bạn quan tâm tới Revit Auto Open!

## Reporting bugs / Báo lỗi
Open an [Issue](https://github.com/khai65kdec-art/revit-auto-open/issues) with: / Mở một [Issue](https://github.com/khai65kdec-art/revit-auto-open/issues) và ghi:
- Revit, pyRevit and Windows versions, and the app version (see `docs/CHANGELOG.md`). / Phiên bản Revit, pyRevit, Windows và phiên bản app (xem `docs/CHANGELOG.md`).
- What you did, what you expected, what happened. / Bạn đã làm gì, mong đợi gì, thực tế ra sao.
- The log `%APPDATA%\RevitAutoOpen-pyRevit\<Revit version>\log.txt` and, if any, the PDF report. / Nhật ký ở đường dẫn trên và, nếu có, báo cáo PDF.

**Before attaching, remove project names, file names, server paths and any company information.** / **Trước khi đính kèm, xóa tên dự án, tên file, đường dẫn máy chủ và mọi thông tin của công ty.**

Feature ideas are welcome as Issues too. / Đề xuất tính năng cũng gửi qua Issues.

## Pull requests / Gửi thay đổi
1. Fork, then create a branch from `main` (for example `fix/dialog-close`). / Fork repo, tạo nhánh mới từ `main` (ví dụ `fix/dialog-close`).
2. One change per pull request, with what and why. / Mỗi pull request chỉ làm một việc, mô tả rõ thay đổi và lý do.
3. Code runs on pyRevit's IronPython 2.7: no Python 3-only syntax (f-strings etc.). / Code chạy trên IronPython 2.7 của pyRevit: không dùng cú pháp Python 3 (f-string...).
4. Test in a real Revit first and say which version. Don't commit Revit files, reports or project data. / Thử trên Revit thật trước khi gửi, ghi rõ phiên bản Revit đã thử. Không đưa file Revit, báo cáo hay dữ liệu dự án vào repo.
5. Update `docs/CHANGELOG.md` for user-facing changes, English first, then Vietnamese. / Cập nhật `docs/CHANGELOG.md` nếu thay đổi ảnh hưởng tới người dùng, tiếng Anh trước, tiếng Việt sau.

By contributing you agree to license your work under the [MIT License](../LICENSE). / Gửi thay đổi nghĩa là bạn đồng ý phát hành nó theo [giấy phép MIT](../LICENSE).
