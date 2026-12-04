import os
import re
import unicodedata

import boto3

CIDADES = {
    "Porto Alegre", "Guaíba", "Canoas",
    "São Leopoldo", "Campo Bom", "Novo Hamburgo",
    "Caxias do Sul", "Santa Maria", "Pelotas"
}

CATEGORIAS = {
    "chuva intensa",
    "tempestade",
    "variação climática"
}


def slug(texto):
    texto = unicodedata.normalize("NFKD", texto)
    texto = texto.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "-", texto.lower()).strip("-")


def solicitar_assinatura_sns(city, category, email):
    if city not in CIDADES or category not in CATEGORIAS:
        raise ValueError("Cidade ou categoria inválida")

    region = os.getenv("AWS_REGION", "us-east-1")

    sts = boto3.client("sts", region_name=region)
    account_id = sts.get_caller_identity()["Account"]

    topic_name = f"hidropoa-{slug(city)}-{slug(category)}"
    topic_arn = f"arn:aws:sns:{region}:{account_id}:{topic_name}"

    sns = boto3.client("sns", region_name=region)

    return sns.subscribe(
        TopicArn=topic_arn,
        Protocol="email",
        Endpoint=email,
        ReturnSubscriptionArn=False,
    )
