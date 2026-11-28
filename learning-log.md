# Learning Log — Dự án Weather Data Pipeline

## Hồ sơ người học
- **Trình độ hiện tại:** Python cơ bản, SQL cơ bản; chưa quen đọc/ghi các định dạng file cụ thể (JSON, CSV) và chưa dùng `numpy`/`pandas`; Git biết `git pull`/`git push` trên Codespace.
- **Mục tiêu:** Vừa học vừa làm đồ án Data Pipeline xử lý dữ liệu thô từ API dự báo thời tiết (**Open-Meteo**).
- **Thời gian học:** 10–15 giờ/tuần.
- **Môi trường:** macOS, `Python 3.14.2`, `git 2.39.5`.

---

## Nhật ký tiến độ

### 2026-11-28 — Khởi động dự án & Chặng 0
- **Chủ đề:** Thiết kế kiến trúc tổng thể (ETL 3 tầng: Raw → Clean → Mart), chọn nguồn Open-Meteo, chuẩn bị cấu trúc thư mục, Git local và môi trường ảo (`venv`).
- **Điểm cần chú ý:** Bắt đầu bằng Python chuẩn (`json`, `csv`, `sqlite3`, `pathlib`) + `requests` để nắm chắc cách đọc/ghi file trước khi mở rộng sang `pandas`.
- **Bài kế tiếp:** Hoàn thành Chặng 0 (khởi tạo thư mục, `venv`, `git commit` đầu tiên) → sang Chặng 1: viết `src/extract.py` gọi Open-Meteo API và lưu file JSON thô.
