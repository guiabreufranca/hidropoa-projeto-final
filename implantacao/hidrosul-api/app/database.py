import os
import psycopg


def get_connection():
    return psycopg.connect(
        host=os.environ["RDS_ENDPOINT"],
        port=5432,
        dbname="hidropoa",
        user="postgres",
        password=os.environ["POSTGRES_PASSWORD"],
        sslmode="require",
        connect_timeout=10,
    )
