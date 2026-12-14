
from google.cloud import vision


def extract_text(content: bytes) -> str:
    """Extrait le texte brut d'une image de ticket."""

    client = vision.ImageAnnotatorClient()

    image = vision.Image(content=content)

    # La détection documentaire est adaptée aux tickets de caisse.
    response = client.document_text_detection(
        image=image
    )

    if response.error.message:
        raise RuntimeError(
            f"Erreur OCR : {response.error.message}"
        )

    return response.full_text_annotation.text.strip()


def extract_document_text(images: list[bytes]) -> str:
    """Regroupe le texte extrait des différentes pages."""

    pages = []

    for image in images:
        text = extract_text(image)

        if text:
            pages.append(text)

    if not pages:
        raise ValueError(
            "Aucun texte détecté dans le document."
        )

    return "\n\n".join(pages)
