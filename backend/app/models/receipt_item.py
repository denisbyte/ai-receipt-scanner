from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.receipt import Receipt
from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class ReceiptItem(Base):
    __tablename__ = "receipt_items"

    id: Mapped[int] = mapped_column(primary_key=True)

    receipt_id: Mapped[int] = mapped_column(
        ForeignKey("receipts.id", ondelete="CASCADE"),
        index=True,
    )

    label: Mapped[str | None] = mapped_column(String(255))

    quantity: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 3)
    )

    unit_price: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 2)
    )

    line_total: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 2)
    )

    receipt: Mapped["Receipt"] = relationship(
        back_populates="items"
    )