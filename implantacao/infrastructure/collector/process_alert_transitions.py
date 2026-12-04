import json
import os

import psycopg
from psycopg.rows import dict_row

from cities import CITIES
from alert_rules import CATEGORIES, evaluate


def main():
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
            ORDER BY collected_at DESC, id DESC
            LIMIT 1
        """).fetchone()

        if not latest:
            print("SEM_DADOS: nenhuma coleta encontrada")
            return

        collection_id = latest["collection_id"]

        records = conn.execute("""
            SELECT city, temperature_c, precipitation_mm,
                   precipitation_probability_percent
            FROM monitoring_snapshots
            WHERE collection_id = %s
        """, (collection_id,)).fetchall()

        created = 0
        unchanged = 0
        initialized = 0

        for city in CITIES:
            city_records = [
                r for r in records if r["city"] == city
            ]

            if not city_records:
                print(f"SEM_DADOS: {city}")
                continue

            for category in CATEGORIES:

                conn.execute("""
                    INSERT INTO weather_alert_state
                        (city, category, state_code)
                    VALUES (%s, %s, 'unknown')
                    ON CONFLICT (city, category) DO NOTHING
                """, (city, category))

                current = conn.execute("""
                    SELECT state_code
                    FROM weather_alert_state
                    WHERE city = %s AND category = %s
                    FOR UPDATE
                """, (city, category)).fetchone()

                old_state = current["state_code"]

                new_state = evaluate(
                    category,
                    city_records,
                    "alerta" if old_state == "alerta" else "normal",
                )

                if new_state is None:
                    print(f"SEM_AVALIACAO: {city} | {category}")
                    continue

                if old_state not in ("normal", "alerta"):
                    conn.execute("""
                        UPDATE weather_alert_state
                        SET state_code = %s, updated_at = NOW()
                        WHERE city = %s AND category = %s
                    """, (new_state, city, category))

                    initialized += 1
                    continue

                if old_state == new_state:
                    unchanged += 1
                    continue

                event_key = (
                    f"{collection_id}|{city}|{category}|"
                    f"{old_state}|{new_state}"
                )

                payload = {
                    "event_key": event_key,
                    "city": city,
                    "category": category,
                    "previous_state": old_state,
                    "new_state": new_state,
                }

                inserted = conn.execute("""
                    INSERT INTO alert_outbox
                        (event_key, city, category,
                         previous_state, new_state, payload)
                    VALUES (%s, %s, %s, %s, %s, %s::jsonb)
                    ON CONFLICT (event_key) DO NOTHING
                    RETURNING id
                """, (
                    event_key,
                    city,
                    category,
                    old_state,
                    new_state,
                    json.dumps(payload, ensure_ascii=False),
                )).fetchone()

                if inserted is None:
                    print(f"EVENTO_EXISTENTE: {event_key}")
                    continue

                conn.execute("""
                    UPDATE weather_alert_state
                    SET state_code = %s,
                        last_event_key = %s,
                        last_alert_at = NOW(),
                        updated_at = NOW()
                    WHERE city = %s AND category = %s
                """, (new_state, event_key, city, category))

                created += 1

                print(
                    f"TRANSICAO_REGISTRADA: {city} | "
                    f"{category} | {old_state} -> {new_state}"
                )

        print(
            f"AVALIACAO_CONCLUIDA: "
            f"eventos={created}, "
            f"inalterados={unchanged}, "
            f"inicializados={initialized}"
        )

        if os.getenv("HIDROPOA_DRY_RUN") == "1":
            conn.rollback()
            print("DRY_RUN: alterações revertidas; nenhum evento persistido")


if __name__ == "__main__":
    main()
