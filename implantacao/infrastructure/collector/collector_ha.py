import os
from datetime import datetime, timezone, timedelta

import psycopg
from collector import main as executar_coleta

INTERVALO = timedelta(hours=1)
LOCK_ID = (42051, 1)
INSTANCIA = os.getenv("HOSTNAME", "ec2-principal")


def main():
    with psycopg.connect(
        host=os.environ["RDS_ENDPOINT"],
        dbname="hidropoa",
        user="postgres",
        password=os.environ["POSTGRES_PASSWORD"],
        sslmode="require",
        connect_timeout=10,
        autocommit=True,
    ) as conn:

        bloqueio = conn.execute(
            "SELECT pg_try_advisory_lock(%s, %s)",
            LOCK_ID,
        ).fetchone()[0]

        if not bloqueio:
            print("COLETOR_HA_AGUARDANDO: outra instancia executando")
            return

        try:
            ultima = conn.execute(
                "SELECT last_success FROM collector_ha_control WHERE id = 1"
            ).fetchone()[0]

            agora = datetime.now(timezone.utc)

            if ultima and agora - ultima < INTERVALO:
                print("COLETOR_HA_AGUARDANDO: intervalo nao atingido")
                return

            print("COLETOR_HA_INICIANDO")
            executar_coleta()

            conn.execute(
                """
                UPDATE collector_ha_control
                SET last_success = NOW(),
                    last_instance = %s,
                    updated_at = NOW()
                WHERE id = 1
                """,
                (INSTANCIA,),
            )

            print("COLETOR_HA_SUCESSO")

        finally:
            conn.execute(
                "SELECT pg_advisory_unlock(%s, %s)",
                LOCK_ID,
            )


if __name__ == "__main__":
    main()
