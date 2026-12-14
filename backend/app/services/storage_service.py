
from uuid import uuid4

from google.cloud import storage

from app.core.config import settings


def upload_receipt(
    content: bytes,
    content_type: str,
    cashier_id: int,
) -> str:
    """Stocke le ticket original dans le bucket privé GCS."""

    client = storage.Client(
        project=settings.GOOGLE_CLOUD_PROJECT
    )

    bucket = client.bucket(settings.GCS_BUCKET_NAME)

    if content_type != "application/pdf":
        raise ValueError("Seuls les fichiers PDF sont acceptés.")

    # Génère un chemin unique pour éviter les collisions.
    object_path = f"receipts/{cashier_id}/{uuid4().hex}.pdf"

    blob = bucket.blob(object_path)

    blob.upload_from_string(
        content,
        content_type=content_type,
        if_generation_match=0,
    )

    return object_path


def download_receipt(object_path: str) -> bytes:
    """Récupère le document PDF original."""

    client = storage.Client(
        project=settings.GOOGLE_CLOUD_PROJECT
    )

    bucket = client.bucket(settings.GCS_BUCKET_NAME)

    return bucket.blob(object_path).download_as_bytes()


def delete_receipt(object_path: str) -> None:
    """Supprime un document du bucket."""

    client = storage.Client(
        project=settings.GOOGLE_CLOUD_PROJECT
    )

    bucket = client.bucket(settings.GCS_BUCKET_NAME)

    bucket.blob(object_path).delete()
