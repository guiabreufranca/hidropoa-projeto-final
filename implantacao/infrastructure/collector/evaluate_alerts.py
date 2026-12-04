import os
import psycopg
from psycopg.rows import dict_row
from cities import CITIES
from alert_rules import CATEGORIES, evaluate

with psycopg.connect(
    host=os.environ["RDS_ENDPOINT"],
    dbname="hidropoa",
    user="postgres",
    password=os.environ["POSTGRES_PASSWORD"],
    sslmode="require",
    connect_timeout=10,
    row_factory=dict_row,
) as conn:

    latest = conn.execute("""
        SELECT collection_id
        FROM monitoring_snapshots
        ORDER BY collected_at DESC
        LIMIT 1
    """).fetchone()

    if not latest:
        raise SystemExit("Nenhuma coleta encontrada no RDS")

    records = conn.execute("""
        SELECT city, temperature_c, precipitation_mm,
               precipitation_probability_percent
        FROM monitoring_snapshots
        WHERE collection_id = %s
    """, (latest["collection_id"],)).fetchall()

    for city in CITIES:
        city_records = [r for r in records if r["city"] == city]

        for category in CATEGORIES:
            previous = conn.execute("""
                SELECT state_code
                FROM weather_alert_state
                WHERE city = %s AND category = %s
            """, (city, category)).fetchone()

            old_state = previous["state_code"] if previous else "unknown"
            new_state = evaluate(
                category,
                city_records,
                "alerta" if old_state == "alerta" else "normal",
            )

            print(f"{city} | {category} | {old_state} -> {new_state}")

print("AVALIACAO_CONCLUIDA")
