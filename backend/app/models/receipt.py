from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.receipt_item import ReceiptItem
from datetime import date, datetime
from decimal import Decimal
from enum import Enum

from sqlalchemy import (
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    func,
)
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class ReceiptStatus(str, Enum):
    DRAFT = "DRAFT"
    CONFIRMED = "CONFIRMED"


class Receipt(Base):
    __tablename__ = "receipts"

    id: Mapped[int] = mapped_column(primary_key=True)

    cashier_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        index=True,
    )

    storage_object_path: Mapped[str] = mapped_column(
        String(1024)
    )

    merchant_name: Mapped[str | None] = mapped_column(
        String(255)
    )

    purchase_date: Mapped[date | None] = mapped_column(Date)

    currency: Mapped[str | None] = mapped_column(String(3))

    # NUMERIC évite les erreurs d'arrondi des nombres flottants.
    subtotal: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 2)
    )

    tax_total: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 2)
    )

    total: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 2)
    )

    status: Mapped[ReceiptStatus] = mapped_column(
        SQLEnum(ReceiptStatus, name="receipt_status"),
        default=ReceiptStatus.DRAFT,
    )

    # Conserve l'extraction originale avant correction humaine.
    extracted_json: Mapped[dict] = mapped_column(JSONB)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    confirmed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    items: Mapped[list["ReceiptItem"]] = relationship(
        back_populates="receipt",
        cascade="all, delete-orphan",
    )