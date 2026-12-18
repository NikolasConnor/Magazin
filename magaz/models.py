from pydantic import BaseModel, Field
from typing import Optional

class ProductOffer(BaseModel):
    marketplace: str
    title: str
    url: str
    price: Optional[float] = None
    currency: str = "RUB"
    brand: Optional[str] = None
    seller_name: Optional[str] = None
    seller_rating: Optional[float] = None
    seller_reviews: Optional[int] = None
    product_rating: Optional[float] = None
    review_count: Optional[int] = None
    orders_count: Optional[int] = None
    official_seller: Optional[bool] = None
    has_warranty_info: Optional[bool] = None
    review_risk_flags: list[str] = Field(default_factory=list)
    authenticity_evidence: list[str] = Field(default_factory=list)
    data_completeness: float = 0.0
    score: Optional[float] = None
    confidence: Optional[str] = None
    score_explanation: list[str] = Field(default_factory=list)

class ReviewSummary(BaseModel):
    total_analyzed: int = 0
    positive_themes: list[str] = Field(default_factory=list)
    negative_themes: list[str] = Field(default_factory=list)
    suspicious_patterns: list[str] = Field(default_factory=list)
    source_note: str = "Анализ возможен только по фактически полученным отзывам."
