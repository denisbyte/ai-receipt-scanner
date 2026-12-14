import traceback
from fastapi import HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from sqlalchemy import select
from app.models.user import User, UserRole
from app.schemas.receipt import ReceiptUpdate

from app.models.receipt import Receipt, ReceiptStatus
from app.models.receipt_item import ReceiptItem
from app.services.document_service import pdf_to_images
from app.services.storage_service import (
    upload_receipt,
    delete_receipt,
)
from app.services.ocr_service import extract_document_text
from app.services.llm_service import extract_receipt


def process_receipt(
    db: Session,
    content: bytes,
    cashier_id: int,
) -> Receipt:
    """Orchestre le pipeline de traitement du ticket."""

    object_path = None

    try:
        # 1. Conversion PDF en images.
        images = pdf_to_images(content)

        # 2. Stockage du PDF original.
        object_path = upload_receipt(
            content,
            "application/pdf",
            cashier_id,
        )

        # 3. Extraction du texte avec Cloud Vision.
        ocr_text = extract_document_text(images)

        # 4. Extraction structurée avec Gemini et Pydantic.
        extraction = extract_receipt(ocr_text)

        # 5. Création du ticket.
        receipt = Receipt(
            cashier_id=cashier_id,
            storage_object_path=object_path,
            status=ReceiptStatus.DRAFT,
            extracted_json=extraction.model_dump(mode="json"),
            **extraction.model_dump(exclude={"items"}),
        )

        # 6. Création des articles associés.
        receipt.items = [
            ReceiptItem(**item.model_dump())
            for item in extraction.items
        ]

        # 7. Enregistrement dans PostgreSQL.
        db.add(receipt)
        db.flush()
        db.refresh(receipt)
        db.commit()

        return receipt

    except Exception as exc:
        traceback.print_exc()
        db.rollback()

        # Nettoyage du stockage en cas d'échec.
        if object_path:
            try:
                delete_receipt(object_path)
            except Exception:
                pass

        raise HTTPException(
            status_code=500,
            detail="Le traitement du ticket a échoué.",
        ) from exc

def list_receipts(
    db: Session,
    user: User,
) -> list[Receipt]:

    statement = select(Receipt)

    if user.role != UserRole.ADMIN:
        statement = statement.where(
            Receipt.cashier_id == user.id
        )

    statement = statement.order_by(
        Receipt.created_at.desc()
    )

    return list(db.scalars(statement).all())

def get_receipt(
    db: Session,
    receipt_id: int,
    user: User,
) -> Receipt:

    receipt = db.get(Receipt, receipt_id)

    if receipt is None or (
        user.role != UserRole.ADMIN
        and receipt.cashier_id != user.id
    ):
        raise HTTPException(
            status_code=404,
            detail="Ticket introuvable.",
        )

    return receipt

def update_receipt(
    db: Session,
    receipt_id: int,
    data: ReceiptUpdate,
    user: User,
) -> Receipt:

    receipt = get_receipt(db, receipt_id, user)

    if receipt.status != ReceiptStatus.DRAFT:
        raise HTTPException(
            status_code=409,
            detail="Ce ticket est déjà confirmé.",
        )

    for field, value in data.model_dump(
        exclude={"items"}
    ).items():
        setattr(receipt, field, value)

    receipt.items = [
        ReceiptItem(**item.model_dump())
        for item in data.items
    ]

    receipt.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(receipt)

    return receipt

def confirm_receipt(
    db: Session,
    receipt_id: int,
    user: User,
) -> Receipt:

    receipt = get_receipt(db, receipt_id, user)

    if receipt.status != ReceiptStatus.DRAFT:
        raise HTTPException(
            status_code=409,
            detail="Ce ticket est déjà confirmé.",
        )

    if receipt.total is None:
        raise HTTPException(
            status_code=400,
            detail="Le montant total est obligatoire.",
        )

    receipt.status = ReceiptStatus.CONFIRMED
    receipt.confirmed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(receipt)

    return receipt