"""SQLAlchemy product repository with seller-scoped reads."""

from uuid import UUID

from sqlalchemy import func, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.infrastructure.database import ProductModel, SellerProfileModel
from app.modules.catalog.domain.catalog_item import CatalogItem
from app.modules.catalog.domain.catalog_query import CatalogQuery
from app.modules.catalog.domain.errors import ProductValidationError
from app.modules.catalog.domain.product import Product
from app.modules.catalog.domain.value_objects import discount_percent
from app.modules.catalog.ports.product_repository import ProductRepository


def _to_domain(model: ProductModel) -> Product:
    return Product(
        id=UUID(model.id),
        seller_profile_id=UUID(model.seller_profile_id),
        title=model.title,
        description=model.description,
        price_minor_units=model.price_minor_units,
        currency=model.currency,
        discount_price_minor_units=model.discount_price_minor_units,
        discount_currency=model.discount_currency,
        stock_quantity=model.stock_quantity,
        category=model.category,
        images=tuple(model.images),
        status=model.status,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


class SqlAlchemyProductRepository(ProductRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, product: Product) -> Product:
        model = ProductModel(
            id=str(product.id),
            seller_profile_id=str(product.seller_profile_id),
            title=product.title,
            description=product.description,
            price_minor_units=product.price_minor_units,
            currency=product.currency,
            discount_price_minor_units=product.discount_price_minor_units,
            discount_currency=product.discount_currency,
            stock_quantity=product.stock_quantity,
            category=product.category,
            images=list(product.images),
            status=product.status,
            created_at=product.created_at,
            updated_at=product.updated_at,
        )
        self._session.add(model)
        try:
            self._session.commit()
        except IntegrityError as exc:
            self._session.rollback()
            raise ProductValidationError("Product violates a database constraint.") from exc
        self._session.refresh(model)
        return _to_domain(model)

    def get_by_id(self, product_id: object) -> Product | None:
        model = self._session.get(ProductModel, str(product_id))
        return _to_domain(model) if model else None

    def get_by_id_for_seller(
        self, product_id: object, seller_profile_id: object
    ) -> Product | None:
        model = (
            self._session.query(ProductModel)
            .filter(
                ProductModel.id == str(product_id),
                ProductModel.seller_profile_id == str(seller_profile_id),
                ProductModel.status == "active",
            )
            .first()
        )
        return _to_domain(model) if model else None

    def list_active_by_seller(
        self, seller_profile_id: object, limit: int, offset: int
    ) -> list[Product]:
        models = (
            self._session.query(ProductModel)
            .filter(
                ProductModel.seller_profile_id == str(seller_profile_id),
                ProductModel.status == "active",
            )
            .order_by(ProductModel.created_at)
            .offset(offset)
            .limit(limit)
            .all()
        )
        return [_to_domain(model) for model in models]

    def count_active_by_seller(self, seller_profile_id: object) -> int:
        return int(
            self._session.query(ProductModel)
            .filter(
                ProductModel.seller_profile_id == str(seller_profile_id),
                ProductModel.status == "active",
            )
            .count()
        )

    def list_all(self, limit: int, offset: int) -> list[Product]:
        models = (
            self._session.query(ProductModel)
            .order_by(ProductModel.created_at.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )
        return [_to_domain(model) for model in models]

    def count_all(self) -> int:
        return int(self._session.query(ProductModel).count())

    def _public_query(self, query: CatalogQuery) -> object:
        statement = (
            self._session.query(ProductModel, SellerProfileModel)
            .join(
                SellerProfileModel,
                ProductModel.seller_profile_id == SellerProfileModel.id,
            )
            .filter(
                ProductModel.status == "active",
                SellerProfileModel.status == "published",
            )
        )
        if query.term:
            pattern = f"%{query.term}%"
            statement = statement.filter(
                or_(
                    ProductModel.title.ilike(pattern, escape="\\"),
                    ProductModel.description.ilike(pattern, escape="\\"),
                )
            )
        if query.category:
            statement = statement.filter(
                func.lower(ProductModel.category) == query.category
            )
        if query.currency:
            statement = statement.filter(ProductModel.currency == query.currency)
        if query.min_price_minor_units is not None:
            statement = statement.filter(
                ProductModel.price_minor_units >= query.min_price_minor_units
            )
        if query.max_price_minor_units is not None:
            statement = statement.filter(
                ProductModel.price_minor_units <= query.max_price_minor_units
            )
        return statement

    @staticmethod
    def _to_catalog_item(
        product_model: ProductModel, seller_model: SellerProfileModel
    ) -> CatalogItem:
        return CatalogItem(
            product=_to_domain(product_model),
            shop_name=seller_model.shop_name,
        )

    def _matching_rows(self, query: CatalogQuery) -> list[tuple[ProductModel, SellerProfileModel]]:
        rows = (
            self._public_query(query)  # type: ignore[attr-defined]
            .order_by(ProductModel.created_at.desc(), ProductModel.id)
            .all()
        )
        if query.min_discount_percent is None:
            return rows
        return [
            row
            for row in rows
            if discount_percent(
                row[0].price_minor_units, row[0].discount_price_minor_units
            )
            >= query.min_discount_percent
        ]

    def search_public(self, query: CatalogQuery) -> list[CatalogItem]:
        rows = self._matching_rows(query)
        start = (query.page - 1) * query.page_size
        rows = rows[start : start + query.page_size]
        return [self._to_catalog_item(product, seller) for product, seller in rows]

    def count_public(self, query: CatalogQuery) -> int:
        return len(self._matching_rows(query))

    def get_public_by_id(self, product_id: object) -> CatalogItem | None:
        row = (
            self._session.query(ProductModel, SellerProfileModel)
            .join(
                SellerProfileModel,
                ProductModel.seller_profile_id == SellerProfileModel.id,
            )
            .filter(
                ProductModel.id == str(product_id),
                ProductModel.status == "active",
                SellerProfileModel.status == "published",
            )
            .first()
        )
        if row is None:
            return None
        return self._to_catalog_item(row[0], row[1])

    def update(self, product: Product) -> Product:
        model = self._session.get(ProductModel, str(product.id))
        if model is None:
            raise ProductValidationError("Product does not exist.")
        model.title = product.title
        model.description = product.description
        model.price_minor_units = product.price_minor_units
        model.currency = product.currency
        model.discount_price_minor_units = product.discount_price_minor_units
        model.discount_currency = product.discount_currency
        model.stock_quantity = product.stock_quantity
        model.category = product.category
        model.images = list(product.images)
        model.status = product.status
        model.updated_at = product.updated_at
        self._session.commit()
        self._session.refresh(model)
        return _to_domain(model)

    def archive(self, product: Product) -> Product:
        model = self._session.get(ProductModel, str(product.id))
        if model is None:
            raise ProductValidationError("Product does not exist.")
        model.status = "archived"
        model.updated_at = product.updated_at
        self._session.commit()
        self._session.refresh(model)
        return _to_domain(model)
