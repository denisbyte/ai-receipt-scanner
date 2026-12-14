from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


# Détermine la racine du projet indépendamment du répertoire courant.
ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Configuration centralisée de l'application."""

    APP_NAME: str = "AI Receipt Scanner"
    API_PREFIX: str = "/api/v1"

    # Configuration de la base de données
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str

    # Configuration de l'authentification JWT
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Configuration Google Cloud
    GOOGLE_CLOUD_PROJECT: str
    GOOGLE_CLOUD_LOCATION: str = "global"
    GCS_BUCKET_NAME: str

    # Configuration des LLM locaux
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.2:3b"
    OLLAMA_JUDGE_MODEL: str = "deepseek-r1:7b"
        

    # Configuration Langfuse
    LANGFUSE_PUBLIC_KEY: str = ""
    LANGFUSE_SECRET_KEY: str = ""
    LANGFUSE_HOST: str = "https://cloud.langfuse.com"

    # Configuration des fichiers
    MAX_UPLOAD_SIZE_MB: int = 5



    # Compte administrateur initial
    ADMIN_EMAIL: str
    ADMIN_PASSWORD: str = Field(min_length=12)



    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        extra="ignore",
    )

    @property
    def DATABASE_URL(self) -> URL:
        # Gère les caractères spéciaux dans les identifiants PostgreSQL.
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD,
            host=self.POSTGRES_HOST,
            port=self.POSTGRES_PORT,
            database=self.POSTGRES_DB,
        )


settings = Settings()