CREATE TABLE IF NOT EXISTS fct_hourly_weather (
    time TEXT PRIMARY KEY,
    temperature_c REAL NOT NULL,
    humidity_pct INTEGER NOT NULL,
    precipitation_mm REAL NOT NULL,
    wind_speed_kmh REAL NOT NULL,
    weather_alert TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS mart_daily_weather (
    weather_date TEXT PRIMARY KEY,
    avg_temp_c REAL,
    max_temp_c REAL,
    min_temp_c REAL,
    total_precip_mm REAL,
    alert_hours INTEGER
);