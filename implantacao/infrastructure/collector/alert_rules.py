CATEGORIES = (
    "chuva intensa",
    "tempestade",
    "variação climática",
)


def evaluate(category, records, previous_state="normal"):
    if not records:
        return None

    rain = [r["precipitation_mm"] for r in records
            if r["precipitation_mm"] is not None]
    temp = [r["temperature_c"] for r in records
            if r["temperature_c"] is not None]

    if category == "chuva intensa":
        if not rain:
            return None
        total = sum(rain)
        limit = 35 if previous_state == "alerta" else 50
        return "alerta" if total >= limit else "normal"

    if category == "tempestade":
        valid = [
            r for r in records
            if r["precipitation_mm"] is not None
            and r["precipitation_probability_percent"] is not None
        ]
        if not valid:
            return None

        rain_limit = 10 if previous_state == "alerta" else 15
        prob_limit = 60 if previous_state == "alerta" else 80

        risk = any(
            r["precipitation_mm"] >= rain_limit
            and r["precipitation_probability_percent"] >= prob_limit
            for r in valid
        )
        return "alerta" if risk else "normal"

    if category == "variação climática":
        if not temp:
            return None
        variation = max(temp) - min(temp)
        limit = 6 if previous_state == "alerta" else 8
        return "alerta" if variation >= limit else "normal"

    raise ValueError(f"Categoria desconhecida: {category}")
