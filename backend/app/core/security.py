import hashlib
import secrets
from datetime import datetime, timedelta, timezone
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError

from app.core.config import settings
password_hasher = PasswordHasher()


def hash_password(password: str)->str:
    """ Haché un mot de passe avec Argon2id"""
    return password_hasher.hash(password)

def verify_password(password:str, password_hash: str) ->bool:
    try:
        return password_hasher.verify(password_hash, password)
    except (VerificationError, InvalidHashError):
        return False

def create_access_token(
        user_id: int,
        role: str,
        token_version: int,
) -> str:
    now = datetime.now(timezone.utc)
    # le jeton contient l'identité , le role et la version de la session
    payload = {
        "sub": str(user_id),
        "role": role,
        "token_version": token_version,
        "type": "access",
        "iat": now,
        "exp": now + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        ),
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )

def decode_access_token(token: str) -> dict:
    # Vérifie la signature et la validité du jeton.
    payload = jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM],
        options={
            "require": [
                "sub",
                "exp",
                "iat",
                "type",
                "role",
                "token_version",
            ]
        },
    )

    if payload.get("type") != "access":
        raise jwt.InvalidTokenError("Type de jeton invalide.")

    return payload


def create_refresh_token() -> str:
    # Générer un jeton aléatoirement
    return secrets.token_urlsafe(64)

def hash_refresh_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()

def refresh_token_expiration() -> datetime:
    return datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )
    
