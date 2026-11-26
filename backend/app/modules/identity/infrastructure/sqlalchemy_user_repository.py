"""SQLAlchemy user repository adapter."""

from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.infrastructure.database import UserModel
from app.modules.identity.domain.errors import EmailAlreadyExistsError
from app.modules.identity.domain.user import User
from app.modules.identity.ports.user_repository import UserRepository


def _to_domain(model: UserModel) -> User:
    return User(
        id=UUID(model.id),
        email=model.email,
        password_hash=model.password_hash,
        status=model.status,
        roles=tuple(model.roles),
        email_verified=bool(model.email_verified),
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


class SqlAlchemyUserRepository(UserRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, user: User) -> User:
        model = UserModel(
            id=str(user.id),
            email=str(user.email).strip().lower(),
            password_hash=user.password_hash,
            status=user.status,
            roles=list(user.roles),
            email_verified=user.email_verified,
            created_at=user.created_at,
            updated_at=user.updated_at,
        )
        self._session.add(model)
        try:
            self._session.commit()
        except IntegrityError as exc:
            self._session.rollback()
            raise EmailAlreadyExistsError("Email is already registered.") from exc
        self._session.refresh(model)
        return _to_domain(model)

    def get_by_email(self, email: str) -> User | None:
        normalized = email.strip().lower()
        model = self._session.query(UserModel).filter(UserModel.email == normalized).first()
        return _to_domain(model) if model else None

    def get_by_id(self, user_id: object) -> User | None:
        model = self._session.query(UserModel).filter(UserModel.id == str(user_id)).first()
        return _to_domain(model) if model else None
