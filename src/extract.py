import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
API_URL = "https://api.open-meteo.com/v1/forecast"
import requests
def fetch_weather(latitude: float, longitude: float, run_date: str) -> dict:
    param = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
        "timezone": "Asia/Ho_Chi_Minh",
        "start_date": run_date,
        "end_date": run_date,
    }
    response= requests.get ( API_URL, params=param, timeout=10)
    response.raise_for_status()
    return response.json()
from pathlib import Path
import json
def save_raw_json (data: dict, run_date: str) -> Path:
    output_dir = Path ("data/raw") / f"dt={run_date}"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "weather_raw.json"
    with open (output_file,"w",encoding="utf-8") as file:
        json.dump(data,file,ensure_ascii=False,indent=2)
    return output_file
from datetime import date
if __name__ == "__main__":
    today = date.today().isoformat()  # Ví dụ: "2026-11-28"
    logging.info("Bắt đầu lấy dữ liệu thời tiết cho ngày %s...", today)

    raw_data = fetch_weather(latitude=21.0285, longitude=105.8542)
    saved_path = save_raw_json(raw_data, today)

    logging.info("Đã lưu dữ liệu thô tại: %s", saved_path)
