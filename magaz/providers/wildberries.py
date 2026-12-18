import httpx

from .base import MarketplaceProvider
from ..models import ProductOffer


class WildberriesProvider(MarketplaceProvider):
    """Public Wildberries catalog search; no seller account or API token."""

    name = "Wildberries"
    endpoint = "https://search.wb.ru/exactmatch/ru/common/v5/search"

    async def search(self, query: str, limit: int = 10) -> list[ProductOffer]:
        params = {
            "appType": "1",
            "curr": "rub",
            "dest": "-1257786",
            "lang": "ru",
            "page": "1",
            "query": query,
            "resultset": "catalog",
            "sort": "popular",
            "spp": "30",
            "limit": str(min(max(limit, 1), 30)),
        }
        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; MAGAZ/1.0; product research)",
            "Accept": "application/json",
        }
        try:
            async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
                response = await client.get(self.endpoint, params=params, headers=headers)
                response.raise_for_status()
                payload = response.json()
        except (httpx.HTTPError, ValueError):
            return []

        products = payload.get("data", {}).get("products", [])
        offers: list[ProductOffer] = []
        for item in products[:limit]:
            product_id = item.get("id")
            title = item.get("name")
            if not product_id or not title:
                continue

            raw_price = item.get("salePriceU") or item.get("priceU")
            price = raw_price / 100 if isinstance(raw_price, (int, float)) else None
            rating = item.get("rating")
            reviews = item.get("feedbacks")
            offers.append(ProductOffer(
                marketplace=self.name,
                title=str(title),
                url=f"https://www.wildberries.ru/catalog/{product_id}/detail.aspx",
                price=price,
                brand=item.get("brand"),
                seller_name=item.get("supplier"),
                product_rating=float(rating) if isinstance(rating, (int, float)) else None,
                review_count=int(reviews) if isinstance(reviews, (int, float)) else None,
                data_completeness=0.65 if price is not None else 0.45,
            ))
        return offers
