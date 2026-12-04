from app.database import get_connection
from psycopg.rows import dict_row
from cities import CITIES
from alert_rules import CATEGORIES, evaluate

with get_connection() as conn:
    with conn.cursor(row_factory=dict_row) as cursor:
        cursor.execute("""
            SELECT collection_id
            FROM monitoring_snapshots
            ORDER BY collected_at DESC
            LIMIT 1
        """)
        latest = cursor.fetchone()

        if not latest:
            raise SystemExit("Nenhuma coleta encontrada")

        cursor.execute("""
            SELECT city, temperature_c, precipitation_mm,
                   precipitation_probability_percent
            FROM monitoring_snapshots
            WHERE collection_id = %s
        """, (latest["collection_id"],))
        records = cursor.fetchall()

        total = 0

        for city in CITIES:
            city_records = [
                r for r in records if r["city"] == city
            ]

            for category in CATEGORIES:
                state = evaluate(category, city_records, "normal")

                if state is None:
                    continue

                cursor.execute("""
                    INSERT INTO weather_alert_state
                        (city, category, state_code)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (city, category) DO NOTHING
                    RETURNING id
                """, (city, category, state))

                if cursor.fetchone():
                    total += 1

        print(f"ESTADOS_INICIAIS_CRIADOS: {total}")
