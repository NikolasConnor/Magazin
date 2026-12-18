from magaz.models import ProductOffer
from magaz.scoring import score_offer

def test_score_is_bounded():
    item = ProductOffer(marketplace="Ozon", title="Тест", url="https://example.org/item",
        seller_rating=4.8, seller_reviews=1000, product_rating=4.7, review_count=800,
        official_seller=True, has_warranty_info=True, data_completeness=1.0)
    result = score_offer(item)
    assert 0 <= result.score <= 100

def test_missing_data_does_not_claim_authenticity():
    item = ProductOffer(marketplace="WB", title="Неизвестный товар", url="https://example.org/item")
    result = score_offer(item)
    assert result.confidence == "низкая"
    assert any("не подтверждена" in message.lower() for message in result.score_explanation)
