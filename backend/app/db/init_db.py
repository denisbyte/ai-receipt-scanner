from sqlalchemy import select

import app.models
from app.core.config import settings
from app.core.security import hash_password
from app.db.base import Base
from app.db.session import engine
from app.models.user import User, UserRole
from sqlalchemy.orm import Session


def init_db() -> None:
    # Création des tables manquantes au démarrage.
    Base.metadata.create_all(bind=engine)

    with Session(engine) as db:
        email = settings.ADMIN_EMAIL.strip().lower()

        admin = db.scalar(
            select(User).where(User.email == email)
        )

        if admin is None:
            db.add(
                User(
                    email=email,
                    password_hash=hash_password(
                        settings.ADMIN_PASSWORD
                    ),
                    role=UserRole.ADMIN,
                    active=True,
                )
            )

            db.commit()
            print("Compte administrateur initialisé.")