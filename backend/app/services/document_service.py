
import pymupdf


MAX_PDF_PAGES = 5


def pdf_to_images(pdf_bytes: bytes) -> list[bytes]:
    """Convertit les pages d'un PDF en images PNG."""

    images: list[bytes] = []

    try:
        document = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf",
        )
    except (RuntimeError, ValueError) as exc:
        raise ValueError("Fichier PDF invalide.") from exc

    with document:
        if document.needs_pass:
            raise ValueError("Les PDF protégés ne sont pas acceptés.")

        if not 1 <= len(document) <= MAX_PDF_PAGES:
            raise ValueError(
                f"Le PDF doit contenir entre 1 et {MAX_PDF_PAGES} pages."
            )

        # Une résolution de 200 DPI améliore la lisibilité pour l'OCR.
        for page in document:
            pixmap = page.get_pixmap(
                dpi=200,
                colorspace=pymupdf.csRGB,
                alpha=False,
            )

            images.append(pixmap.tobytes("png"))

    return images
