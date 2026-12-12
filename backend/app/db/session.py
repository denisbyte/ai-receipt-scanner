from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings


# Vérifie la disponibilité des connexions avant leur réutilisation.
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


def get_db():
    """Fournit une session de base de données pour chaque requête API."""
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()