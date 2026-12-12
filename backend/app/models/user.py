from enum import Enum

from sqlalchemy import Boolean, String, Integer
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class UserRole(str, Enum):
    ADMIN = "ADMIN"
    CASHIER = "CASHIER"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)

    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True
    )

    password_hash: Mapped[str] = mapped_column(String(255))

    role: Mapped[UserRole] = mapped_column(
        SQLEnum(UserRole, name="user_role"),
        default=UserRole.CASHIER,
    )

    active: Mapped[bool] = mapped_column(
        Boolean, default=True
    )

    # Permet d'invalider les JWT lors de la désactivation du compte.
    token_version: Mapped[int] = mapped_column(
        Integer, default=0
    )