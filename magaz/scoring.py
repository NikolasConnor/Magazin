from .models import ProductOffer

def _clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))

def score_offer(offer: ProductOffer) -> ProductOffer:
    """Heuristic score. Missing evidence is never treated as proof of authenticity."""
    weighted = []
    explanations = []

    if offer.seller_rating is not None:
        seller = _clamp(offer.seller_rating / 5)
        if offer.seller_reviews is not None:
            seller *= 0.65 + 0.35 * _clamp(offer.seller_reviews / 500)
        weighted.append((seller, 0.25))
        explanations.append("Учтены доступные рейтинг и история продавца.")
    else:
        explanations.append("Недостаточно данных о репутации продавца.")

    if offer.product_rating is not None:
        reviews = _clamp(offer.product_rating / 5)
        if offer.review_count is not None:
            reviews *= 0.55 + 0.45 * _clamp(offer.review_count / 300)
        reviews *= 1 - min(0.35, 0.10 * len(offer.review_risk_flags))
        weighted.append((reviews, 0.25))
        explanations.append("Учтены рейтинг, количество отзывов и известные риски.")
    else:
        explanations.append("Рейтинг товара или число отзывов недоступны.")

    if offer.official_seller is True:
        weighted.append((1.0, 0.20))
        explanations.append("Площадка указывает официальный статус продавца.")
    elif offer.official_seller is False:
        weighted.append((0.15, 0.20))
        explanations.append("Официальный статус продавца не подтверждён.")
    elif offer.authenticity_evidence:
        weighted.append((0.55, 0.20))
        explanations.append("Есть отдельные признаки происхождения, но они не доказывают оригинальность.")
    else:
        explanations.append("Подлинность не подтверждена.")

    weighted.append((_clamp(offer.data_completeness), 0.15))
    weighted.append((1.0 if offer.has_warranty_info else 0.4, 0.05))

    total_weight = sum(weight for _, weight in weighted)
    raw = sum(value * weight for value, weight in weighted) / total_weight if total_weight else 0
    confidence_factor = 0.65 + 0.35 * min(1.0, total_weight)
    offer.score = round(raw * confidence_factor * 100, 1)
    offer.confidence = "высокая" if total_weight >= 0.85 else "средняя" if total_weight >= 0.55 else "низкая"
    offer.score_explanation = explanations
    return offer
