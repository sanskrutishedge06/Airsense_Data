import os
import requests
import pandas as pd
import numpy as np
from datetime import datetime

LATITUDE = 18.7327
LONGITUDE = 73.6752

URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
PARAMS = {
    "latitude": LATITUDE,
    "longitude": LONGITUDE,
    "hourly": "pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,ozone",
    "timezone": "auto",
}

CSV_FILE = "aqi_live_log.csv"


def collect_once():
    try:
        response = requests.get(URL, params=PARAMS, timeout=30)
        response.raise_for_status()
        data = response.json()

        times = pd.to_datetime(data["hourly"]["time"])
        now = pd.Timestamp.now().floor("h")
        diffs = np.abs((times - now).total_seconds())
        idx = int(np.argmin(diffs))

        row = {
            "timestamp": data["hourly"]["time"][idx],
            "pm2_5": data["hourly"]["pm2_5"][idx],
            "pm10": data["hourly"]["pm10"][idx],
            "co": data["hourly"]["carbon_monoxide"][idx],
            "no2": data["hourly"]["nitrogen_dioxide"][idx],
            "o3": data["hourly"]["ozone"][idx],
            "logged_at": datetime.now().isoformat(),
        }

        df_new = pd.DataFrame([row])

        if os.path.exists(CSV_FILE):
            existing = pd.read_csv(CSV_FILE)
            if row["timestamp"] in existing["timestamp"].values:
                print("Already logged this hour, skipping:", row["timestamp"])
                return
            df_new = pd.concat([existing, df_new], ignore_index=True)

        df_new.to_csv(CSV_FILE, index=False)
        print("Logged:", row)

    except Exception as e:
        print("Error during collection:", e)


if __name__ == "__main__":
    collect_once()