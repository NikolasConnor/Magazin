from .base import MarketplaceProvider
from ..models import ProductOffer

class PendingProvider(MarketplaceProvider):
    """Placeholder until approved credentials/data access are configured."""
    def __init__(self, name: str):
        self.name = name

    async def search(self, query: str, limit: int = 10) -> list[ProductOffer]:
        return []
