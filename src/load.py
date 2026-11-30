import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

from pathlib import Path

DB_PATH = Path ("data/weather.db")

import csv

def read_clean_csv(csv_path: Path) -> list[tuple]:
    rows =[]
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append (
                (
                    row["time"],
                    float( row["temperature_c"]),
                    int (row["humidity_pct"]),
                    float ( row ["precipitation_mm"]),
                    float ( row ["wind_speed_kmh"]),
                    row["weather_alert"]
                )
            )
    return rows
import sqlite3

def load_hourly_weather (conn: sqlite3.Connection, rows: list [tuple],run_date: str) -> None:
    cursor = conn. cursor()
    cursor.execute(
        "DELETE FROM fct_hourly_weather WHERE substr (time,1,10) = ?",  (run_date,)
    )
    cursor.executemany ("INSERT INTO fct_hourly_weather VALUES (?,?,?,?,?,?)",rows
    )
    conn.commit()

def build_daily_mart(conn: sqlite3.Connection, run_date: str) -> None:
    cursor = conn.cursor ()
    cursor.execute("DELETE FROM mart_daily_weather WHERE weather_date = ?",(run_date,))
    cursor.execute(
        """
        INSERT INTO mart_daily_weather (
            weather_date, avg_temp_c, max_temp_c, min_temp_c, total_precip_mm, alert_hours
        )
        SELECT 
            substr(time,1 ,10) as weather_date,
            ROUND (AVG(temperature_c),2) as avg_temp_c,
            MAX (temperature_c) as max_temp_c,
            MIN (temperature_c) as min_temp_c,
            SUM(precipitation_mm) as total_precip_mm,
            SUM(case when weather_alert !='normal' THEN 1 ELSE 0 END) as alert_hours
            FROM fct_hourly_weather
            WHERE substr(time,1,10) = ?
            GROUP BY substr(time,1 ,10)
        """,
        (run_date,)

    )
    conn.commit ()

if __name__ == "__main__":
    run_date = "2026-11-28"
    csv_file = Path(f"data/clean/dt={run_date}/weather_clean.csv")
    sql_file = Path("sql/analytics.sql")

    with sqlite3.connect(DB_PATH) as conn:
        # Tạo bảng từ file sql/analytics.sql
        conn.executescript(sql_file.read_text(encoding="utf-8"))

        hourly_rows = read_clean_csv(csv_file)
        load_hourly_weather(conn, hourly_rows, run_date)
        build_daily_mart(conn,run_date)

        # Kiểm tra kết quả ngay sau khi nạp
        mart_row = conn.execute(
            "SELECT * FROM mart_daily_weather WHERE weather_date = ?", (run_date,)
        ).fetchone()
        logging.info("Kết quả Mart ngày %s: %s", run_date, mart_row)