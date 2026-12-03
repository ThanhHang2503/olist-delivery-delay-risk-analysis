# 00 — KIỂM TRA TASK PRE-00 VÀ REPOSITORY GIT

## 1. Kiểm tra thư mục dự án

| Hạng mục | Kết quả kiểm tra thực tế |
|---|---|
| Đường dẫn mục tiêu | `D:\olist-delivery-delay-risk-analysis` |
| Trạng thái tồn tại | **Tồn tại** |
| Nội dung ban đầu trước khi khởi tạo TASK 00 | Chỉ có thư mục ẩn `.git\` |
| Dữ liệu Olist hiện có | Chưa có tệp dữ liệu nào |
| Tài liệu đăng ký đề tài có sẵn | Chưa có tệp nào trong thư mục (đặc tả V1.1 được cung cấp trực tiếp qua yêu cầu TASK 00) |
| Tệp cần bảo toàn | Thư mục `.git\` và cấu hình `.git\HEAD`, `.git\config` hiện có |
| Dung lượng ban đầu (không tính file tạo mới của TASK 00) | Thư mục `.git\` khởi tạo rỗng (~vài chục KB metadata Git mặc định) |

## 2. Kiểm tra cài đặt Git và công cụ liên quan

- **Git CLI:** Có cài đặt qua WinGet (`Git.MinGit_Microsoft.Winget.Source_8wekyb3d8bbwe`), đường dẫn thực tế:
  `C:\Users\PC\AppData\Local\Microsoft\WinGet\Packages\Git.MinGit_Microsoft.Winget.Source_8wekyb3d8bbwe\cmd\git.exe`
- **Phiên bản Git:** `git version 2.56.1.windows.2`
- **Lưu ý PATH:** Thư mục chứa `git.exe` hiện chưa được thêm vào biến môi trường `PATH` của hệ thống nên lệnh `git` trần chưa gọi trực tiếp được trong PowerShell nếu không dùng đường dẫn đầy đủ.
- **GitHub CLI (`gh`):** Chưa cài đặt trên máy (`gh` không tồn tại trong `PATH` và `C:\Program Files\GitHub CLI\`).

## 3. Kiểm tra trạng thái Git local

- **Đã khởi tạo Git hay chưa:** **Đã khởi tạo** (`D:\olist-delivery-delay-risk-analysis\.git`).
- **Repository root:** `D:/olist-delivery-delay-risk-analysis` (`git rev-parse --show-toplevel`).
- **Nhánh hiện tại:** `main` (đọc từ `.git/HEAD`: `ref: refs/heads/main`).
- **Lịch sử commit:** Chưa có commit nào (`No commits yet` — `fatal: your current branch 'main' does not have any commits yet`).
- **Remote `origin`:**
  - `fetch`: `https://github.com/ThanhHang2503/olist-delivery-delay-risk-analysis`
  - `push`: `https://github.com/ThanhHang2503/olist-delivery-delay-risk-analysis`
- **Cấu hình tracking nhánh:** `[branch "main"] remote = origin, merge = refs/heads/main`.
- **Thao tác Git đã thực hiện trong TASK 00:** Chỉ sử dụng các lệnh kiểm tra (`status`, `remote -v`, `branch -a`, `log`, `config --list`, `rev-parse`). Không thực hiện `commit`, `push`, `merge`, `reset`, `revert` hay sửa cấu hình remote.

## 4. Kiểm chứng Repository GitHub

Kiểm chứng không xác thực qua GitHub REST API (`https://api.github.com/repos/ThanhHang2503/olist-delivery-delay-risk-analysis`):

- `full_name`: `ThanhHang2503/olist-delivery-delay-risk-analysis` (**Đúng tên repository**)
- `default_branch`: `main` (**Đúng nhánh chính**)
- `private`: **`False`**
- `visibility`: **`public`** (**KHÔNG ĐÚNG YÊU CẦU PRIVATE**)
- `html_url`: `https://github.com/ThanhHang2503/olist-delivery-delay-risk-analysis`

## 5. Các vấn đề cần lưu ý / xử lý

1. **[CẢNH BÁO QUAN TRỌNG — Quyền hiển thị Repository]:** Yêu cầu đặc tả quy định `Repository visibility: Private`, nhưng kết quả kiểm tra thực tế từ GitHub API cho thấy repository `ThanhHang2503/olist-delivery-delay-risk-analysis` hiện đang ở trạng thái **`public`** (`private: False`). Theo quy định TASK 00, hệ thống không tự ý sửa đổi remote hay cài đặt repository; người dùng cần tự chuyển quyền repository sang **Private** trên GitHub Settings trước khi push mã nguồn.
2. **[LƯU Ý NHỎ — `git` chưa có trong `PATH`]:** `git.exe` nằm trong gói WinGet `Git.MinGit` nhưng chưa có trong `PATH` mặc định. Người dùng có thể giữ nguyên hoặc thêm đường dẫn `cmd` của Git vào `PATH` nếu muốn gõ `git` trực tiếp trong terminal.
3. **[LƯU Ý — Chưa có commit đầu tiên]:** Local repository chưa có commit nào trên nhánh `main` (trạng thái bình thường ngay sau khi `git init`). Chưa tạo commit theo đúng quy tắc TASK 00.
