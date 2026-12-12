from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.user import User, UserRole
from app.models.refresh_token import RefreshToken
from app.schemas.user import UserCreate


def create_cashier(db: Session, data: UserCreate) -> User:
    email = data.email.strip().lower()

    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Cette adresse e-mail est déjà utilisée.",
        )

    # La création de comptes est limitée au rôle caissier.
    user = User(
        email=email,
        password_hash=hash_password(data.password),
        role=UserRole.CASHIER,
        active=True,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def list_cashiers(db: Session) -> list[User]:
    return list(
        db.scalars(
            select(User)
            .where(User.role == UserRole.CASHIER)
            .order_by(User.id.desc())
        ).all()
    )


def update_cashier_status(
    db: Session,
    user_id: int,
    active: bool,
) -> User:

    user = db.scalar(
        select(User)
        .where(
            User.id == user_id,
            User.role == UserRole.CASHIER,
        )
        .with_for_update()
    )

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="Caissier introuvable.",
        )

    if user.active == active:
        return user

    user.active = active

    if not active:
        # Invalide les access tokens existants.
        user.token_version += 1

        # Révoque toutes les sessions du caissier.
        db.execute(
            update(RefreshToken)
            .where(
                RefreshToken.user_id == user.id,
                RefreshToken.revoked_at.is_(None),
            )
            .values(revoked_at=datetime.now(timezone.utc))
        )

    db.commit()
    db.refresh(user)

    return user