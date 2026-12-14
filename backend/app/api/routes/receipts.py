from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
)
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.receipt import (
    ReceiptResponse,
    ReceiptUpdate,
)
from app.services import receipt_service
from app.services.storage_service import download_receipt


router = APIRouter(
    prefix="/receipts",
    tags=["Gestion des tickets"],
)

MAX_FILE_SIZE = 10 * 1024 * 1024


def require_cashier(
    user: User = Depends(get_current_user),
) -> User:

    if user.role != UserRole.CASHIER:
        raise HTTPException(
            status_code=403,
            detail="Accès réservé aux caissiers.",
        )

    return user


@router.post(
    "",
    response_model=ReceiptResponse,
    status_code=201,
)
def create_receipt(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(require_cashier),
):

    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=415,
            detail="Seuls les fichiers PDF sont acceptés.",
        )

    content = file.file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Le fichier dépasse 10 Mo.",
        )

    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Fichier PDF invalide.",
        )

    return receipt_service.process_receipt(
        db,
        content,
        user.id,
    )


@router.get(
    "",
    response_model=list[ReceiptResponse],
)
def list_receipts(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return receipt_service.list_receipts(db, user)


@router.get(
    "/{receipt_id}",
    response_model=ReceiptResponse,
)
def get_receipt(
    receipt_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return receipt_service.get_receipt(
        db, receipt_id, user
    )


@router.get("/{receipt_id}/document")
def get_receipt_document(
    receipt_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):

    receipt = receipt_service.get_receipt(
        db, receipt_id, user
    )

    content = download_receipt(
        receipt.storage_object_path
    )

    return Response(
        content=content,
        media_type="application/pdf",
        headers={
            "Content-Disposition":
                f'inline; filename="receipt-{receipt_id}.pdf"'
        },
    )


@router.put(
    "/{receipt_id}",
    response_model=ReceiptResponse,
)
def update_receipt(
    receipt_id: int,
    data: ReceiptUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_cashier),
):
    return receipt_service.update_receipt(
        db, receipt_id, data, user
    )


@router.post(
    "/{receipt_id}/confirm",
    response_model=ReceiptResponse,
)
def confirm_receipt(
    receipt_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_cashier),
):
    return receipt_service.confirm_receipt(
        db, receipt_id, user
    )