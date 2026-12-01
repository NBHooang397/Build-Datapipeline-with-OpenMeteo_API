from src.transform import classify_alert, transform_and_filter

def test_classify_alert ():
    assert classify_alert(25.0,0.0) == "normal"
    assert classify_alert(36.0,10.0) == "hot, heavy_rain"
    assert classify_alert(30.0,15.0) == "heavy_rain"
    assert classify_alert(40.0,5.0) == "hot"

from pathlib import Path
def test_transform_and_filter_handles_float_and_bad_rows():
    fake_raw = {
        "hourly": {
            "time": ["2026-11-28T00:00", "2026-11-28T01:00", "2026-11-28T02:00"],
            "temperature_2m": [17.8, None, 99.0],       # 1 hợp lệ (số thực), 1 thiếu, 1 ngoài khoảng
            "relative_humidity_2m": [80, 75, 50],
            "precipitation": [0.0, 0.0, 0.0],
            "wind_speed_10m": [5.0, 4.0, 3.0],
        }
    }
    clean_rows, quarantine_rows = transform_and_filter(fake_raw)
    assert len(clean_rows) == 1
    assert len(quarantine_rows) == 2
    assert clean_rows[0]["temperature_c"] == 17.8

import sqlite3
from src.load import load_hourly_weather

def test_load_hourly_weather_is_idempotent():
    # Tạo DB tạm trong RAM, tự mất sau khi test xong
    conn = sqlite3.connect(":memory:")
    conn.executescript(Path("sql/analytics.sql").read_text(encoding="utf-8"))

    sample_rows = [
        ("2026-11-28T00:00", 17.8, 80, 0.0, 5.0, "normal"),
        ("2026-11-28T01:00", 18.2, 78, 0.0, 4.5, "normal"),
    ]

    load_hourly_weather(conn, sample_rows, "2026-11-28")
    load_hourly_weather(conn, sample_rows, "2026-11-28")

    count = conn.execute("SELECT COUNT(*) FROM fct_hourly_weather").fetchone()[0]
    assert count == 2
    conn.close()
