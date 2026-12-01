# Weather Data Pipeline (Local ETL)

Pipeline xử lý dữ liệu thời tiết theo lô (**Batch ETL Pipeline**) từ API công khai [Open-Meteo](https://open-meteo.com/), thực hiện làm sạch, cách ly bản ghi lỗi (**Quarantine**), nạp vào **SQLite** và tổng hợp thành bảng phân tích theo ngày (**Mart**).

## Kiến trúc hệ thống

```mermaid
flowchart LR
    A["Open-Meteo API (JSON)"] -->|Extract| B["Raw Layer (data/raw/dt=YYYY-MM-DD/)"]
    B -->|Transform & Filter| C["Clean Layer (data/clean/*.csv)"]
    B -.->|Bản ghi lỗi / thiếu| Q["Quarantine (data/quarantine/*.csv)"]
    C -->|Load & SQL Mart| D["SQLite (data/weather.db)"]
    D --> E["fct_hourly_weather & mart_daily_weather"]
```

### Luồng dữ liệu 3 tầng
1. **Raw (`src/extract.py`):** Gọi Open-Meteo API theo tọa độ và ngày (`start_date`, `end_date`), lưu nguyên bản JSON theo phân vùng ngày `data/raw/dt=YYYY-MM-DD/weather_raw.json`.
2. **Clean & Quarantine (`src/transform.py`):**
   - Làm phẳng (*flatten*) dữ liệu mảng song song trong `hourly` thành dạng bảng theo từng giờ.
   - Lọc bản ghi thiếu giá trị (`None`) hoặc ngoài ngưỡng hợp lý (nhiệt độ ngoài `[-50, 60]` °C, độ ẩm ngoài `[0, 100]` %) sang `data/quarantine/`.
   - Gắn nhãn cảnh báo thời tiết (`normal`, `hot`, `heavy_rain`, `hot, heavy_rain`) và lưu dữ liệu sạch ra `data/clean/`.
3. **Load & Mart (`src/load.py` + `sql/analytics.sql`):**
   - Nạp dữ liệu giờ vào bảng `fct_hourly_weather` (đảm bảo **Idempotency** bằng chiến lược *Delete-then-Insert* theo ngày).
   - Tổng hợp thành bảng `mart_daily_weather` (`avg_temp_c`, `max_temp_c`, `min_temp_c`, `total_precip_mm`, `alert_hours`).

---

## Cấu trúc thư mục

```text
.
├── data/                   # Dữ liệu local (được bỏ qua bởi .gitignore)
│   ├── raw/                # JSON thô từ API theo ngày (dt=YYYY-MM-DD)
│   ├── clean/              # CSV đã làm sạch và gắn nhãn cảnh báo
│   ├── quarantine/         # CSV chứa các bản ghi bị lọc lỗi kèm lý do
│   └── weather.db          # Cơ sở dữ liệu SQLite
├── sql/
│   └── analytics.sql       # DDL tạo bảng fct_hourly_weather và mart_daily_weather
├── src/
│   ├── extract.py          # Bước 1: Gọi Open-Meteo API & lưu Raw JSON
│   ├── transform.py        # Bước 2: Làm phẳng, lọc lỗi & phân loại cảnh báo
│   ├── load.py             # Bước 3: Nạp SQLite & tổng hợp bảng Mart
│   └── pipeline.py         # CLI điều phối toàn bộ pipeline theo ngày (--date)
├── tests/
│   └── test_pipeline.py    # Unit test cho Transform, Filter và Idempotency
├── learning-log.md         # Nhật ký quá trình học và thực hành
└── requirement.txt         # Danh sách thư viện Python
```

---

## Hướng dẫn cài đặt & chạy

### 1. Chuẩn bị môi trường
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirement.txt
```

### 2. Chạy toàn bộ pipeline
Chạy cho ngày hôm nay:
```bash
PYTHONPATH=. python src/pipeline.py
```

Chạy bù dữ liệu (**Backfill**) cho một ngày cụ thể:
```bash
PYTHONPATH=. python src/pipeline.py --date 2026-11-28
```

### 3. Chạy kiểm thử tự động (`pytest`)
```bash
PYTHONPATH=. pytest -v
```

---

## Quyết định thiết kế & Đánh đổi (Design Decisions & Trade-offs)

- **Python thuần (`json`, `csv`, `sqlite3`, `pathlib`) thay vì `pandas`:**
  - *Lý do:* Phù hợp cho dữ liệu kích thước nhỏ theo ngày (24 dòng/ngày/thành phố), không phụ thuộc thư viện nặng và giúp nắm rõ bản chất cấu trúc JSON/CSV/SQL.
  - *Đánh đổi:* Khi dữ liệu mở rộng lên hàng triệu dòng hoặc nhiều thành phố cần xử lý phân tích phức tạp, có thể nâng cấp bước Transform sang `pandas`/`polars` và lưu tầng Clean ở định dạng **Parquet**.
- **Chiến lược *Delete-then-Insert* theo ngày để đảm bảo Idempotency:**
  - *Lý do:* Cho phép chạy lại pipeline nhiều lần cho cùng một `run_date` mà không làm nhân đôi dữ liệu trong SQLite.
- **Tách riêng thư mục `quarantine/`:**
  - *Lý do:* Không âm thầm xóa bỏ bản ghi lỗi và cũng không để bản ghi lỗi làm sập toàn bộ pipeline; kỹ sư dữ liệu có thể kiểm tra lại nguyên nhân trong `weather_quarantine.csv`.
