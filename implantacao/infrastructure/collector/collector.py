import os
import uuid
from datetime import datetime, timezone

import httpx
import psycopg
from cities import CITIES

API_URL = "https://api.open-meteo.com/v1/forecast"

def main():
    collection_id = uuid.uuid4()
    collected_at = datetime.now(timezone.utc)
    total = 0

    with httpx.Client(timeout=30) as client:
        with psycopg.connect(
            host=os.environ["RDS_ENDPOINT"],
            dbname="hidropoa",
            user="postgres",
            password=os.environ["POSTGRES_PASSWORD"],
            sslmode="require",
            connect_timeout=10,
        ) as conn:
            for city, (lat, lon) in CITIES.items():
                response = client.get(API_URL, params={
                    "latitude": lat,
                    "longitude": lon,
                    "hourly": "temperature_2m,precipitation,precipitation_probability",
                    "forecast_days": 2,
                    "timezone": "UTC",
                })
                response.raise_for_status()
                hourly = response.json()["hourly"]

                records = []
                for i, value in enumerate(hourly["time"]):
                    forecast_at = datetime.fromisoformat(value).replace(
                        tzinfo=timezone.utc
                    )
                    if forecast_at < collected_at:
                        continue
                    if len(records) >= 24:
                        break

                    records.append((
                        collection_id, "open-meteo", city,
                        lat, lon, collected_at, forecast_at,
                        hourly["temperature_2m"][i],
                        hourly["precipitation"][i],
                        hourly["precipitation_probability"][i],
                    ))

                with conn.cursor() as cursor:
                    cursor.executemany("""
                        INSERT INTO monitoring_snapshots (
                            collection_id, source, city,
                            latitude, longitude, collected_at,
                            forecast_at, temperature_c,
                            precipitation_mm,
                            precipitation_probability_percent
                        )
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                    """, records)

                total += len(records)
                print(f"{city}: {len(records)} registros")

    print(f"COLETA_CONCLUIDA: {total} registros")

if __name__ == "__main__":
    main()
