import logging
logging.basicConfig(level=logging.INFO, format = "%(asctime)s - %(levelname)s - %(message)s")
from pathlib import Path
import json
def load_raw_json ( raw_path: Path) -> dict:
    result={}
    with open (raw_path,"r", encoding = "utf-8") as file:
        result= json.load(file)
    return result

def classify_alert(temp: float, precip: float) ->str:
    alerts = []
    if temp >=35.0:
        alerts.append("hot")
    if precip >=10.0:
        alerts.append("heavy_rain")
    return ", ".join(alerts) if alerts else "normal"
        

def transform_and_filter( raw_data: dict ) -> tuple[list[dict], list[dict]]:
    hourly = raw_data["hourly"]
    clean_rows = []
    quarantine_rows = []

    row_iter = zip(
        hourly["time"],
        hourly["temperature_2m"],
        hourly["relative_humidity_2m"],
        hourly["precipitation"],
        hourly["wind_speed_10m"],
    )
    for time_val, temp, hum, precip, wind in row_iter:
        # Kiểm tra thiếu dữ liệu
        if None in (time_val,temp, hum, precip, wind):
            quarantine_rows.append({"time": time_val, "reason": "missing_value"})
            continue
        if not (-50<=temp<=60) or not (0<=hum<=100):
            quarantine_rows.append({"time":time_val,"reason":f"out_of_range: temp= {temp}, hum= {hum}"})
            continue

        clean_rows.append({
            "time": time_val,
            "temperature_c": temp,
            "humidity_pct": hum,
            "precipitation_mm": precip,
            "wind_speed_kmh": wind,
            "weather_alert": classify_alert(temp, precip),
        })
    return clean_rows, quarantine_rows
import csv
def save_csv ( rows: list[dict], output_path: Path, fieldnames: list[str]) -> None:
    output_path.parent.mkdir(parents= True, exist_ok=True)
    with open(output_path,"w",newline="",encoding="utf-8" ) as file:
        writer = csv.DictWriter(file, fieldnames= fieldnames)
        writer.writeheader()
        writer.writerows(rows)
        
if __name__ == "__main__":
    run_date = "2026-11-28"  # Ngày của file raw bạn đã tải
    raw_file = Path(f"data/raw/dt={run_date}/weather_raw.json")

    raw_data = load_raw_json(raw_file)
    clean_rows, quarantine_rows = transform_and_filter(raw_data)

    clean_fields = [
        "time", "temperature_c", "humidity_pct",
        "precipitation_mm", "wind_speed_kmh", "weather_alert"
    ]
    save_csv(clean_rows, Path(f"data/clean/dt={run_date}/weather_clean.csv"), clean_fields)
    save_csv(quarantine_rows, Path(f"data/quarantine/dt={run_date}/weather_quarantine.csv"), ["time", "reason"])

    logging.info("Hoàn tất Transform: %d dòng sạch, %d dòng lỗi.", len(clean_rows), len(quarantine_rows))
