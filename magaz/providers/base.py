from abc import ABC, abstractmethod
from ..models import ProductOffer

class MarketplaceProvider(ABC):
    name: str

    @abstractmethod
    async def search(self, query: str, limit: int = 10) -> list[ProductOffer]:
        """Search through an authorized marketplace or partner data source."""
        raise NotImplementedError
