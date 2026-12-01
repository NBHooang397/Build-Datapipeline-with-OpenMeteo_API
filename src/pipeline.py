from src.extract import fetch_weather
import logging

logging.basicConfig(
    level = logging.INFO,
    format = "[%(levelname)s %(asctime)s] %(message)s"
)

from pathlib import Path
DB_PATH = Path ("data/weather.db")
SQL_FILE = Path ("sql/analytics.sql")

from src.extract import fetch_weather, save_raw_json
from src.transform import load_raw_json, save_csv, transform_and_filter
from src.load import build_daily_mart, load_hourly_weather, read_clean_csv

import sqlite3
def run_pipeline (run_date: str ) ->None :
    logging.info ("Bắt đầu Weather pipeline cho ngày %s", run_date)

    # 1.Extract
    raw_data = fetch_weather(latitude=21.0285, longitude=105.8542, run_date=run_date)
    raw_path = save_raw_json(raw_data, run_date)
    logging.info ("[1/3] Extract xong: Đường dẫn đến kết quả %s",raw_path)

    # 2. Transform and filter
    loaded_raw = load_raw_json(raw_path)
    clean_rows,quarantine_rows = transform_and_filter(loaded_raw)

    clean_path = Path(f"data/clean/dt={run_date}/weather_clean.csv")
    quarantine_path = Path(f"data/quarantine/dt={run_date}/weather_quarantine.csv")
    clean_fields = [
        "time", "temperature_c", "humidity_pct",
        "precipitation_mm", "wind_speed_kmh", "weather_alert",
    ]
    save_csv(clean_rows, clean_path, clean_fields)
    save_csv(quarantine_rows, quarantine_path, ["time", "reason"])
    logging.info("[2/3] Transform xong: %d sạch, %d lỗi", len(clean_rows), len(quarantine_rows))

    # 3. Load
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(SQL_FILE.read_text(encoding = "utf-8"))
        hourly_rows = read_clean_csv(clean_path)
        load_hourly_weather(conn, hourly_rows, run_date)
        build_daily_mart(conn,run_date)
        mart_row = conn.execute(
            "SELECT * FROM mart_daily_weather WHERE weather_date = ?", (run_date,)
        ).fetchone()
        logging.info("Kết quả Mart ngày %s: %s", run_date, mart_row)
        logging.info("Hoàn tất Weather Pipeline ")   
import argparse
from datetime import date
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Chạy Weather Data Pipeline theo ngày")
    parser.add_argument(
        "--date",
        default=date.today().isoformat(),
        help="Ngày chạy theo định dạng YYYY-MM-DD (mặc định: hôm nay)",
    )
    args = parser.parse_args()
    run_pipeline(args.date)     
    