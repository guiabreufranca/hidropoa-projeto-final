import json
import os

import boto3
import psycopg
from psycopg.rows import dict_row

REGION = os.getenv("AWS_REGION", "us-east-1")

QUEUE_URL = os.getenv(
    "SQS_QUEUE_URL",
    "https://sqs.us-east-1.amazonaws.com/"
    "398775700670/hidropoa-alertas",
)


def main():
    sqs = boto3.client("sqs", region_name=REGION)

    enviados = 0
    falhas = 0

    with psycopg.connect(
        host=os.environ["RDS_ENDPOINT"],
        dbname="hidropoa",
        user="postgres",
        password=os.environ["POSTGRES_PASSWORD"],
        sslmode="require",
        connect_timeout=10,
        row_factory=dict_row,
    ) as conn:

        eventos = conn.execute("""
            SELECT id, event_key, payload
            FROM alert_outbox
            WHERE status = 'pending'
            ORDER BY created_at, id
            LIMIT 20
            FOR UPDATE SKIP LOCKED
        """).fetchall()

        for evento in eventos:
            try:
                resposta = sqs.send_message(
                    QueueUrl=QUEUE_URL,
                    MessageBody=json.dumps(
                        evento["payload"],
                        ensure_ascii=False,
                    ),
                    MessageAttributes={
                        "event_key": {
                            "DataType": "String",
                            "StringValue": evento["event_key"],
                        }
                    },
                )

                conn.execute("""
                    UPDATE alert_outbox
                    SET status = 'sent',
                        attempts = attempts + 1,
                        sent_at = NOW(),
                        last_error = NULL
                    WHERE id = %s
                """, (evento["id"],))

                enviados += 1

                print(
                    "EVENTO_ENVIADO:",
                    evento["event_key"],
                    resposta["MessageId"],
                )

            except Exception as exc:
                conn.execute("""
                    UPDATE alert_outbox
                    SET attempts = attempts + 1,
                        last_error = %s
                    WHERE id = %s
                """, (str(exc)[:1000], evento["id"]))

                falhas += 1

                print(
                    "FALHA_ENVIO:",
                    evento["event_key"],
                    type(exc).__name__,
                )

    print(
        f"OUTBOX_CONCLUIDA: enviados={enviados}, "
        f"falhas={falhas}"
    )


if __name__ == "__main__":
    main()
