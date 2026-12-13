"""SQLAlchemy order repository with buyer-scoped reads."""

from uuid import UUID

from sqlalchemy.orm import Session

from app.infrastructure.database import OrderItemModel, OrderModel
from app.modules.orders.domain.order import Order, OrderItem
from app.modules.orders.ports.order_repository import OrderRepository


def _to_domain(model: OrderModel) -> Order:
    return Order(
        id=UUID(model.id),
        buyer_user_id=UUID(model.buyer_user_id),
        buyer_name=model.buyer_name,
        buyer_phone=model.buyer_phone,
        buyer_address=model.buyer_address,
        postal_code=model.postal_code,
        total_amount=model.total_amount,
        status=model.status,
        created_at=model.created_at,
        items=[
            OrderItem(
                id=UUID(item.id),
                order_id=UUID(item.order_id),
                product_id=UUID(item.product_id) if item.product_id else None,
                title=item.title,
                seller_name=item.seller_name,
                color=item.color,
                quantity=item.quantity,
                unit_price=item.unit_price,
            )
            for item in model.items
        ],
    )


class SqlAlchemyOrderRepository(OrderRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, order: Order) -> Order:
        model = OrderModel(
            id=str(order.id),
            buyer_user_id=str(order.buyer_user_id),
            buyer_name=order.buyer_name,
            buyer_phone=order.buyer_phone,
            buyer_address=order.buyer_address,
            postal_code=order.postal_code,
            total_amount=order.total_amount,
            status=order.status,
            created_at=order.created_at,
        )
        self._session.add(model)
        for item in order.items:
            self._session.add(
                OrderItemModel(
                    id=str(item.id),
                    order_id=str(order.id),
                    product_id=str(item.product_id) if item.product_id else None,
                    title=item.title,
                    seller_name=item.seller_name,
                    color=item.color,
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                )
            )
        self._session.commit()
        self._session.refresh(model)
        return _to_domain(model)

    def get_by_id(self, order_id: object) -> Order | None:
        model = self._session.get(OrderModel, str(order_id))
        return _to_domain(model) if model else None

    def list_by_buyer(
        self, buyer_user_id: object, limit: int, offset: int
    ) -> list[Order]:
        models = (
            self._session.query(OrderModel)
            .filter(OrderModel.buyer_user_id == str(buyer_user_id))
            .order_by(OrderModel.created_at.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )
        return [_to_domain(model) for model in models]

    def count_by_buyer(self, buyer_user_id: object) -> int:
        return int(
            self._session.query(OrderModel)
            .filter(OrderModel.buyer_user_id == str(buyer_user_id))
            .count()
        )

    def list_all(self, limit: int, offset: int) -> list[Order]:
        models = (
            self._session.query(OrderModel)
            .order_by(OrderModel.created_at.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )
        return [_to_domain(model) for model in models]

    def count_all(self) -> int:
        return int(self._session.query(OrderModel).count())
