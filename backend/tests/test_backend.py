from datetime import date
from decimal import Decimal
from unittest.mock import patch, MagicMock

import pytest
import jwt

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)
from app.services.llm_service import extract_receipt
from app.schemas.evaluation import EvaluationResult
from app.schemas.receipt import ReceiptExtraction


def test_password_hashing():
    """Vérifie le hachage Argon2id et la validation du mot de passe."""

    password = "TestPassword123!"
    password_hash = hash_password(password)

    assert password_hash != password
    assert password_hash.startswith("$argon2id$")
    assert verify_password(password, password_hash) is True
    assert verify_password("WrongPassword", password_hash) is False


def test_access_token():
    """Vérifie la génération et la validation d'un jeton JWT."""

    token = create_access_token(
        user_id=1,
        role="cashier",
        token_version=1,
    )

    payload = decode_access_token(token)

    assert payload["sub"] == "1"
    assert payload["role"] == "cashier"
    assert payload["token_version"] == 1
    assert payload["type"] == "access"
    assert payload["exp"] > payload["iat"]

    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token("invalid-token")


@patch("app.services.llm_service.Client")
def test_extract_receipt(mock_client):
    """Vérifie l'extraction structurée sans appeler Ollama."""

    mock_response = MagicMock()

    mock_response.message.content = """
    {
        "merchant_name": "CARREFOUR",
        "purchase_date": "2026-12-12",
        "currency": "EUR",
        "subtotal": null,
        "tax_total": null,
        "total": 3.50,
        "items": [
            {
                "label": "Pain",
                "quantity": 1,
                "unit_price": 1.20,
                "line_total": 1.20
            },
            {
                "label": "Lait",
                "quantity": 1,
                "unit_price": 2.30,
                "line_total": 2.30
            }
        ]
    }
    """

    mock_client.return_value.chat.return_value = mock_response

    ocr_text = """
    CARREFOUR
    12/12/2026
    Pain 1 x 1.20 EUR
    Lait 1 x 2.30 EUR
    TOTAL TTC 3.50 EUR
    """

    result = extract_receipt(ocr_text)

    assert isinstance(result, ReceiptExtraction)
    assert result.merchant_name == "CARREFOUR"
    assert result.purchase_date == date(2026, 12, 12)
    assert result.currency == "EUR"
    assert result.total == Decimal("3.50")
    assert result.subtotal is None
    assert len(result.items) == 2
    assert result.items[0].label == "Pain"
    assert result.items[0].line_total == Decimal("1.20")

    mock_client.return_value.chat.assert_called_once()


def test_overall_score():
    """Vérifie le calcul du score global du LLM-as-a-Judge."""

    result = EvaluationResult(
        accuracy=0.9,
        completeness=0.8,
        faithfulness=1.0,
        justification="Extraction satisfaisante.",
    )

    assert result.overall_score == pytest.approx(0.90)