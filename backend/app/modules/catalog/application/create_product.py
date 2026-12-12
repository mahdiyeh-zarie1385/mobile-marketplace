"""Create a product owned by the authenticated seller profile."""

from app.modules.catalog.domain.product import Product
from app.modules.catalog.domain.value_objects import (
    Category,
    Description,
    ImageUrls,
    Money,
    StockQuantity,
    Title,
    parse_discount,
)
from app.modules.catalog.ports.product_repository import ProductRepository


class CreateProduct:
    def __init__(self, repository: ProductRepository) -> None:
        self._repository = repository

    def execute(
        self,
        seller_profile_id: object,
        title: str,
        description: str,
        price: str,
        currency: str,
        stock_quantity: int,
        category: str,
        images: list[str],
        discount_price: str | None = None,
        discount_currency: str | None = None,
    ) -> Product:
        money = Money.from_decimal_string(price, currency)
        discount = None
        if discount_price and discount_currency:
            discount = parse_discount(
                discount_price, discount_currency, price, currency
            )
        product = Product.create(
            seller_profile_id=seller_profile_id,
            title=Title(title),
            description=Description(description),
            money=money,
            stock=StockQuantity(stock_quantity),
            category=Category(category),
            images=ImageUrls(images),
            discount=discount,
        )
        return self._repository.add(product)
