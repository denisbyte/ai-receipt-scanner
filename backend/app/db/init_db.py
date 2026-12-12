from app.db.base import Base
from app.db.session import engine
import app.models


def init_db() -> None:
    # Création des tables absentes à partir des modèles SQLAlchemy.
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()
    print("Tables créées avec succès.")