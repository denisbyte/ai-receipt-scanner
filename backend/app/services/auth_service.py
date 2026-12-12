from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.refresh_token import RefreshToken
from app.schemas.auth import TokenResponse
from app.core.security import (
    verify_password,
    create_access_token,
    create_refresh_token,
    hash_refresh_token,
    refresh_token_expiration,
)


def issue_tokens(db: Session, user: User) -> TokenResponse:
    access_token = create_access_token(
        user.id,
        user.role.value,
        user.token_version,
    )

    refresh_token = create_refresh_token()

    # Seule l'empreinte du refresh token est stockée en base.
    db.add(
        RefreshToken(
            user_id=user.id,
            token_hash=hash_refresh_token(refresh_token),
            expires_at=refresh_token_expiration(),
        )
    )

    db.commit()

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
    )


def login(
    db: Session,
    email: str,
    password: str,
) -> TokenResponse:

    user = db.scalar(
        select(User).where(User.email == email.strip().lower())
    )

    if (
        user is None
        or not user.active
        or not verify_password(password, user.password_hash)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Identifiants invalides ou compte désactivé.",
        )

    return issue_tokens(db, user)


def refresh(
    db: Session,
    refresh_token: str,
) -> TokenResponse:

    now = datetime.now(timezone.utc)

    # Le verrou empêche la réutilisation concurrente du jeton.
    stored_token = db.scalar(
        select(RefreshToken)
        .where(
            RefreshToken.token_hash
            == hash_refresh_token(refresh_token)
        )
        .with_for_update()
    )

    if (
        stored_token is None
        or stored_token.revoked_at is not None
        or stored_token.expires_at <= now
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Jeton de renouvellement invalide.",
        )

    user = db.get(User, stored_token.user_id)

    if user is None or not user.active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Compte indisponible.",
        )

    # Rotation du refresh token.
    stored_token.revoked_at = now

    return issue_tokens(db, user)


def logout(db: Session, refresh_token: str) -> None:

    stored_token = db.scalar(
        select(RefreshToken)
        .where(
            RefreshToken.token_hash
            == hash_refresh_token(refresh_token)
        )
        .with_for_update()
    )

    if stored_token and stored_token.revoked_at is None:
        stored_token.revoked_at = datetime.now(timezone.utc)
        db.commit()