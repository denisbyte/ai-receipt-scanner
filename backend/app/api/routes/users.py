from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.dependencies import require_admin
from app.db.session import get_db
from app.schemas.user import UserCreate, UserResponse
from app.services import user_service


router = APIRouter(
    prefix="/users",
    tags=["Gestion des caissiers"],
    dependencies=[Depends(require_admin)],
)


class UserStatusRequest(BaseModel):
    active: bool


@router.post(
    "",
    response_model=UserResponse,
    status_code=201,
)
def create_cashier(
    data: UserCreate,
    db: Session = Depends(get_db),
):
    return user_service.create_cashier(db, data)


@router.get("", response_model=list[UserResponse])
def list_cashiers(db: Session = Depends(get_db)):
    return user_service.list_cashiers(db)


@router.patch(
    "/{user_id}/status",
    response_model=UserResponse,
)
def update_cashier_status(
    user_id: int,
    data: UserStatusRequest,
    db: Session = Depends(get_db),
):
    return user_service.update_cashier_status(
        db, user_id, data.active
    )