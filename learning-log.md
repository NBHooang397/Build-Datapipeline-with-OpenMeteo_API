# Learning Log — Dự án Weather Data Pipeline

## Hồ sơ người học
- **Trình độ hiện tại:** Python cơ bản, SQL cơ bản; chưa quen đọc/ghi các định dạng file cụ thể (JSON, CSV) và chưa dùng `numpy`/`pandas`; Git biết `git pull`/`git push` trên Codespace.
- **Mục tiêu:** Vừa học vừa làm đồ án Data Pipeline xử lý dữ liệu thô từ API dự báo thời tiết (**Open-Meteo**).
- **Thời gian học:** 10–15 giờ/tuần.
- **Môi trường:** macOS, `Python 3.14.2`, `git 2.39.5`.

---

## Nhật ký tiến độ

### 2026-11-28 — Hoàn thành Chặng 0 & Chặng 1 (Extract)
- **Đã hoàn thành:**
  - **Chặng 0:** Dựng khung thư mục chuẩn (`src/`, `data/raw/`, `data/clean/`, `data/quarantine/`, `sql/`, `tests/`), tạo `.venv`, cài `requests` và `pytest`, cấu hình `.gitignore` và tạo commit Git đầu tiên (`5bf9357`).
  - **Chặng 1:** Nắm được sự khác nhau giữa Git (local) và GitHub (remote); hiểu chức năng của `json`, `logging`, `datetime`, `pathlib`, `requests`, Type Hints, `logging.basicConfig` và `if __name__ == "__main__":`; hoàn thiện `src/extract.py` lấy dữ liệu dự báo thời tiết Open-Meteo lưu về `data/raw/dt=2026-11-28/weather_raw.json`.
- **Điểm cần ôn / lưu ý:**
  - Chú ý đặt tên file thư viện đúng chuẩn `requirements.txt` (có chữ `s`).
  - Luôn kích hoạt `source .venv/bin/activate` trước khi chạy script Python.
- **Lộ trình buổi tiếp theo (Chặng 2 — Transform & Filter):**
  1. Đọc file `weather_raw.json` và phân tích cấu trúc JSON lồng nhau của Open-Meteo (`hourly`).
  2. Viết `src/transform.py` dùng Python thuần (`json`, `csv`, `zip()`) để làm phẳng (*flatten*) dữ liệu theo từng giờ.
  3. Lọc các bản ghi thiếu giá trị/`null` hoặc bất thường sang `data/quarantine/`, thêm cột phân loại thời tiết và xuất dữ liệu sạch ra `data/clean/`.
