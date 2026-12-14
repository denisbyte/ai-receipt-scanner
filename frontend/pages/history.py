from datetime import date

import pandas as pd
import streamlit as st

from auth import require_role
from api_client import api_request, APIError


require_role("CASHIER")

st.title("📋 Historique des tickets")
st.caption("Consultation, correction et validation des tickets")


def display_value(value):
    return "" if value is None else str(value)


def nullable_value(value):
    if pd.isna(value):
        return None

    value = str(value).strip()
    return value or None


def decimal_value(value):
    value = nullable_value(value)

    if value is None:
        return None

    return value.replace(",", ".")


def status_label(status):
    return {
        "DRAFT": "Brouillon",
        "CONFIRMED": "Confirmé"
    }.get(status, status)


# Récupération des tickets
try:
    receipts = api_request("GET", "/receipts").json()

except APIError as exc:
    st.error(str(exc))
    st.stop()


if "history_message" in st.session_state:
    st.success(st.session_state.pop("history_message"))


# Indicateurs
drafts = sum(
    1 for receipt in receipts
    if receipt["status"] == "DRAFT"
)

confirmed = sum(
    1 for receipt in receipts
    if receipt["status"] == "CONFIRMED"
)

col1, col2, col3 = st.columns(3)

col1.metric("Total des tickets", len(receipts))
col2.metric("Brouillons", drafts)
col3.metric("Tickets confirmés", confirmed)

st.divider()


# Filtres
col1, col2 = st.columns(2)

with col1:
    search = st.text_input(
        "Rechercher un commerce",
        placeholder="Nom du commerce..."
    )

with col2:
    status_filter = st.selectbox(
        "Filtrer par statut",
        ["Tous", "Brouillon", "Confirmé"]
    )


filtered = [
    receipt for receipt in receipts
    if search.lower() in (
        receipt.get("merchant_name") or ""
    ).lower()
    and (
        status_filter == "Tous"
        or status_label(receipt["status"]) == status_filter
    )
]

if not filtered:
    st.info("Aucun ticket trouvé.")
    st.stop()


# Tableau récapitulatif
st.subheader("Liste des tickets")

st.dataframe(
    [
        {
            "ID": receipt["id"],
            "Commerce": receipt.get("merchant_name"),
            "Date": receipt.get("purchase_date"),
            "Total TTC": receipt.get("total"),
            "Devise": receipt.get("currency"),
            "Statut": status_label(receipt["status"])
        }
        for receipt in filtered
    ],
    hide_index=True,
    use_container_width=True
)


# Sélection du ticket
receipt_map = {
    receipt["id"]: receipt
    for receipt in filtered
}

receipt_ids = list(receipt_map.keys())

selected_id = st.session_state.get(
    "selected_receipt_id"
)

default_index = (
    receipt_ids.index(selected_id)
    if selected_id in receipt_ids
    else 0
)

receipt_id = st.selectbox(
    "Sélectionner un ticket",
    options=receipt_ids,
    index=default_index,
    format_func=lambda rid: (
        f"#{rid} — "
        f"{receipt_map[rid].get('merchant_name') or 'Inconnu'}"
        f" — {status_label(receipt_map[rid]['status'])}"
    )
)

st.session_state["selected_receipt_id"] = receipt_id


try:
    receipt = api_request(
        "GET",
        f"/receipts/{receipt_id}"
    ).json()

except APIError as exc:
    st.error(str(exc))
    st.stop()


st.divider()
st.subheader(f"Détails du ticket #{receipt_id}")

is_confirmed = receipt["status"] == "CONFIRMED"

if is_confirmed:
    st.success("Ticket confirmé — Lecture seule")
else:
    st.warning("Brouillon — En attente de validation")


# Consultation du document original
with st.expander("📄 Document original"):

    if st.button(
        "Charger le document",
        key=f"document_{receipt_id}"
    ):
        try:
            response = api_request(
                "GET",
                f"/receipts/{receipt_id}/document"
            )

            st.session_state["receipt_document"] = {
                "id": receipt_id,
                "content": response.content,
                "mime": response.headers.get(
                    "Content-Type",
                    "application/octet-stream"
                ).split(";")[0]
            }

        except APIError as exc:
            st.error(str(exc))

    document = st.session_state.get("receipt_document")

    if document and document["id"] == receipt_id:

        mime = document["mime"]

        extensions = {
            "application/pdf": "pdf",
            "image/png": "png",
            "image/jpeg": "jpg"
        }

        extension = extensions.get(mime, "bin")

        if mime.startswith("image/"):
            st.image(document["content"])

        st.download_button(
            "Télécharger le document original",
            data=document["content"],
            file_name=f"ticket_{receipt_id}.{extension}",
            mime=mime
        )


# Formulaire de correction
st.subheader("Informations du ticket")

form_key = (
    f"receipt_{receipt_id}_{receipt['updated_at']}"
)

with st.form(form_key):

    col1, col2, col3 = st.columns(3)

    with col1:
        merchant_name = st.text_input(
            "Commerce",
            value=display_value(
                receipt.get("merchant_name")
            ),
            max_chars=255,
            disabled=is_confirmed
        )

    with col2:
        purchase_date = st.date_input(
            "Date d'achat",
            value=(
                date.fromisoformat(receipt["purchase_date"])
                if receipt.get("purchase_date")
                else None
            ),
            disabled=is_confirmed
        )

    with col3:
        currency = st.text_input(
            "Devise",
            value=display_value(receipt.get("currency")),
            max_chars=3,
            disabled=is_confirmed
        )

    col1, col2, col3 = st.columns(3)

    with col1:
        subtotal = st.text_input(
            "Total HT",
            value=display_value(receipt.get("subtotal")),
            disabled=is_confirmed
        )

    with col2:
        tax_total = st.text_input(
            "TVA",
            value=display_value(receipt.get("tax_total")),
            disabled=is_confirmed
        )

    with col3:
        total = st.text_input(
            "Total TTC",
            value=display_value(receipt.get("total")),
            disabled=is_confirmed
        )

    st.subheader("Articles")

    item_fields = [
        "label",
        "quantity",
        "unit_price",
        "line_total"
    ]

    items_df = pd.DataFrame(
        [
            {
                field: display_value(item.get(field))
                for field in item_fields
            }
            for item in receipt.get("items", [])
        ],
        columns=item_fields,
        dtype="string"
    )

    edited_items = st.data_editor(
        items_df,
        hide_index=True,
        use_container_width=True,
        num_rows="fixed" if is_confirmed else "dynamic",
        disabled=is_confirmed,
        column_config={
            "label": st.column_config.TextColumn("Article"),
            "quantity": st.column_config.TextColumn("Quantité"),
            "unit_price": st.column_config.TextColumn(
                "Prix unitaire"
            ),
            "line_total": st.column_config.TextColumn("Total")
        }
    )

    submitted = st.form_submit_button(
        "Enregistrer les corrections",
        type="primary",
        disabled=is_confirmed
    )


if submitted and not is_confirmed:

    items = []

    for row in edited_items.to_dict("records"):

        item = {
            "label": nullable_value(row["label"]),
            "quantity": decimal_value(row["quantity"]),
            "unit_price": decimal_value(row["unit_price"]),
            "line_total": decimal_value(row["line_total"])
        }

        if any(value is not None for value in item.values()):
            items.append(item)

    payload = {
        "merchant_name": nullable_value(merchant_name),
        "purchase_date": (
            purchase_date.isoformat()
            if purchase_date else None
        ),
        "currency": nullable_value(currency.upper()),
        "subtotal": decimal_value(subtotal),
        "tax_total": decimal_value(tax_total),
        "total": decimal_value(total),
        "items": items
    }

    try:
        api_request(
            "PUT",
            f"/receipts/{receipt_id}",
            json=payload
        )

        st.session_state["history_message"] = (
            "Corrections enregistrées avec succès."
        )

        st.rerun()

    except APIError as exc:
        st.error(str(exc))


# Confirmation définitive
if not is_confirmed:

    st.divider()
    st.subheader("Validation définitive")

    st.info(
        "Enregistrez vos éventuelles corrections avant "
        "de confirmer le ticket."
    )

    verified = st.checkbox(
        "Je confirme avoir vérifié les données du ticket.",
        key=f"verified_{form_key}"
    )

    if st.button(
        "Confirmer définitivement le ticket",
        type="primary",
        disabled=not verified,
        key=f"confirm_{receipt_id}"
    ):

        try:
            api_request(
                "POST",
                f"/receipts/{receipt_id}/confirm"
            )

            st.session_state["history_message"] = (
                "Ticket confirmé avec succès."
            )

            st.rerun()

        except APIError as exc:
            st.error(str(exc))