import logging

from app.database import get_connection
from app.models import AlertSubscription
from app.sns_subscriptions import (
    CIDADES,
    CATEGORIAS,
    solicitar_assinatura_sns,
)

logger = logging.getLogger(__name__)


def save_subscription(subscription: AlertSubscription):
    city = subscription.city.strip()
    category = subscription.condition.strip()
    email = (subscription.email or "").strip() or None
    phone = (subscription.phone or "").strip() or None

    if city not in CIDADES or category not in CATEGORIAS:
        return {
            "subscribed": False,
            "message": "Cidade ou categoria não suportada.",
        }

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT id
                FROM alert_subscriptions
                WHERE city = %s
                  AND category = %s
                  AND email IS NOT DISTINCT FROM %s
                  AND phone IS NOT DISTINCT FROM %s
                  AND active = TRUE
                LIMIT 1
                """,
                (city, category, email, phone),
            )

            existing = cursor.fetchone() is not None

            if not existing:
                cursor.execute(
                    """
                    INSERT INTO alert_subscriptions
                    (city, category, latitude, longitude, email, phone)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (
                        city,
                        category,
                        subscription.latitude,
                        subscription.longitude,
                        email,
                        phone,
                    ),
                )

    if not email:
        return {
            "subscribed": True,
            "sns_status": "not_applicable",
            "message": "Cadastro salvo no RDS. Envio por SMS ainda não configurado.",
        }

    try:
        result = solicitar_assinatura_sns(city, category, email)
        subscription_arn = result.get("SubscriptionArn", "")
        pending = "pending" in subscription_arn.lower()

        return {
            "subscribed": True,
            "sns_status": "pending_confirmation" if pending else "confirmed",
            "message": (
                "Cadastro salvo. Verifique seu e-mail para confirmar os alertas."
                if pending
                else "Cadastro salvo. Assinatura SNS existente."
            ),
        }

    except Exception:
        logger.exception("Falha ao solicitar assinatura no Amazon SNS")

        return {
            "subscribed": True,
            "sns_status": "error",
            "message": (
                "Cadastro salvo no RDS, mas a confirmação SNS não foi solicitada. "
                "Tente novamente."
            ),
        }
