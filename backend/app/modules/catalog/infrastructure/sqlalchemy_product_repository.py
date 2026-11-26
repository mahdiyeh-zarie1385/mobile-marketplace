"""SQLAlchemy product repository with seller-scoped reads."""

from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.infrastructure.database import ProductModel
from app.modules.catalog.domain.errors import ProductValidationError
from app.modules.catalog.domain.product import Product
from app.modules.catalog.ports.product_repository import ProductRepository


def _to_domain(model: ProductModel) -> Product:
    return Product(
        id=UUID(model.id),
        seller_profile_id=UUID(model.seller_profile_id),
        title=model.title,
        description=model.description,
        price_minor_units=model.price_minor_units,
        currency=model.currency,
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

    def update(self, product: Product) -> Product:
        model = self._session.get(ProductModel, str(product.id))
        if model is None:
            raise ProductValidationError("Product does not exist.")
        model.title = product.title
        model.description = product.description
        model.price_minor_units = product.price_minor_units
        model.currency = product.currency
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
