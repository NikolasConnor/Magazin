import asyncio
import os

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

from .providers.unavailable import PendingProvider
from .providers.wildberries import WildberriesProvider
from .scoring import score_offer

mcp = FastMCP(
    "MAGAZ — Найди в магазине",
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=["magaz-mcp.onrender.com", "magaz-mcp.onrender.com:*"],
    ),
)
providers = [
    WildberriesProvider(),
    PendingProvider("Ozon"),
    PendingProvider("Яндекс Маркет"),
]


@mcp.tool()
async def search_products(query: str, max_results: int = 15) -> dict:
    """Ищет товары без ключей: сейчас доступен публичный каталог Wildberries."""
    query = query.strip()
    if not query:
        return {"query": query, "offers": [], "error": "Укажите название или описание товара."}
    max_results = max(1, min(max_results, 30))
    batches = await asyncio.gather(*(provider.search(query, max_results) for provider in providers))
    offers = [score_offer(item).model_dump() for batch in batches for item in batch]
    available = [provider.name for provider, batch in zip(providers, batches) if batch]
    pending = [provider.name for provider, batch in zip(providers, batches) if not batch]
    status = "ok" if offers and not pending else "partial" if offers else "sources_unavailable"
    return {
        "query": query,
        "offers": sorted(offers, key=lambda item: item.get("score") or 0, reverse=True)[:max_results],
        "marketplaces": [provider.name for provider in providers],
        "available_sources": available,
        "unavailable_sources": pending,
        "status": status,
        "notice": (
            "Поиск выполнен не по всем площадкам. Отсутствующие данные не подменяются."
            if pending else None
        ),
    }


@mcp.tool()
async def compare_offers(offers: list[dict]) -> dict:
    """Сравнивает предложения, полученные из проверяемых источников."""
    from .models import ProductOffer

    normalized = [score_offer(ProductOffer.model_validate(item)).model_dump() for item in offers]
    return {"offers": sorted(normalized, key=lambda item: item.get("score") or 0, reverse=True)}


@mcp.tool()
async def explain_store_score() -> dict:
    """Объясняет StoreScore и ограничения проверки оригинальности."""
    return {
        "range": "0–100",
        "criteria": {
            "seller_reliability": 25,
            "reviews": 25,
            "authenticity_evidence": 20,
            "listing_completeness": 15,
            "warranty": 5,
        },
        "warning": "StoreScore — эвристическая оценка качества предложения, а не гарантия оригинальности. Неизвестные данные не считаются доказательством.",
    }


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    mcp.settings.host = "0.0.0.0"
    mcp.settings.port = port
    mcp.run(transport="streamable-http")
