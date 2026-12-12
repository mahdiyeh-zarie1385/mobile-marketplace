"""Buyer assistant use case: catalog-grounded answer with mode reporting."""

from dataclasses import dataclass

from app.modules.ai.domain.system_prompt import CatalogItem
from app.modules.ai.ports.ai_provider import AiTextProvider
from app.modules.catalog.domain.catalog_query import CatalogQuery
from app.modules.catalog.ports.product_repository import ProductRepository


@dataclass(frozen=True)
class AssistantAnswer:
    answer: str
    ai_mode: str


class AskAssistant:
    def __init__(self, provider: AiTextProvider, repository: ProductRepository) -> None:
        self._provider = provider
        self._repository = repository

    def execute(self, question: str) -> AssistantAnswer:
        items: list[CatalogItem] = []
        for item in self._repository.search_public(
            CatalogQuery.from_params(page=1, page_size=20)
        ):
            items.append(
                {
                    "title": item.product.title,
                    "price_minor_units": item.product.price_minor_units,
                    "currency": item.product.currency,
                    "discount_percent": item.api_view()["discount_percent"],
                    "stock_quantity": item.product.stock_quantity,
                    "shop_name": item.shop_name,
                }
            )
        return AssistantAnswer(
            answer=self._provider.answer(question, items),
            ai_mode=self._provider.mode,
        )
