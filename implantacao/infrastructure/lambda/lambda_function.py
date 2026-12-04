import json
import os
import re
import unicodedata

import boto3

sns = boto3.client("sns")


def slug(texto):
    texto = unicodedata.normalize("NFKD", texto)
    texto = texto.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "-", texto.lower()).strip("-")


def lambda_handler(event, context):
    processados = 0

    for record in event.get("Records", []):
        alerta = json.loads(record["body"])

        cidade = alerta["city"]
        categoria = alerta["category"]
        estado = alerta["new_state"]
        anterior = alerta["previous_state"]

        if estado not in ("normal", "alerta") or anterior == estado:
            raise ValueError("Transicao de alerta invalida")

        topico = f"hidropoa-{slug(cidade)}-{slug(categoria)}"
        arn = f"{os.environ['SNS_TOPIC_ARN_PREFIX']}{topico}"

        mensagem = (
            f"HidroPOA - Monitoramento meteorologico\n"
            f"Cidade: {cidade}\n"
            f"Categoria: {categoria}\n"
            f"Estado anterior: {anterior}\n"
            f"Estado atual: {estado}\n\n"
            f"Aviso demonstrativo, nao oficial."
        )

        sns.publish(
            TopicArn=arn,
            Subject=f"HidroPOA - {estado.upper()}",
            Message=mensagem,
        )

        print(f"ALERTA_PROCESSADO: {cidade} | {categoria} | {estado}")
        processados += 1

    return {"processados": processados}
