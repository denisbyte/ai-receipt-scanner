from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field, ConfigDict
from app.models.receipt import ReceiptStatus

class ReceiptItemExtraction(BaseModel):
    label: str | None = Field(
        default=None, max_length=255
    )
    quantity: Decimal | None = Field(
        default=None, max_digits=12, decimal_places=3
    )
    unit_price: Decimal | None = Field(
        default=None, max_digits=12, decimal_places=2
    )
    line_total: Decimal | None = Field(
        default=None, max_digits=12, decimal_places=2
    )



class ReceiptExtraction(BaseModel):
    merchant_name: str | None = Field(
        default=None, max_length=255
    )
    purchase_date: date | None = None
    currency: str | None = Field(
        default=None, min_length=3, max_length=3
    )
    subtotal: Decimal | None = Field(
        default=None, max_digits=12, decimal_places=2
    )
    tax_total: Decimal | None = Field(
        default=None, max_digits=12, decimal_places=2
    )
    total: Decimal | None = Field(
        default=None, max_digits=12, decimal_places=2
    )

    items: list[ReceiptItemExtraction] = Field(
        default_factory=list
    )

class ReceiptItemResponse(ReceiptItemExtraction):
    model_config = ConfigDict(from_attributes=True)

    id: int


class ReceiptResponse(ReceiptExtraction):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cashier_id: int
    status: ReceiptStatus
    created_at: datetime
    updated_at: datetime
    confirmed_at: datetime | None = None

    items: list[ReceiptItemResponse]


class ReceiptUpdate(ReceiptExtraction):
    """Données corrigées par le caissier."""
    pass