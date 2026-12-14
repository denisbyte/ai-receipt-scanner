import time

import streamlit as st

from auth import require_role
from api_client import api_request, APIError


require_role("CASHIER")

st.title("Scanner un ticket")
st.caption(
    "Extraction intelligente des données "
    "à partir d'un ticket de caisse"
)

st.divider()

st.subheader("Importer un document")

uploaded_file = st.file_uploader(
    "Sélectionner un ticket de caisse",
    type=["pdf", "png", "jpg", "jpeg"],
    help="Formats acceptés : PDF, PNG, JPG. Maximum 5 Mo."
)

if uploaded_file is not None:

    if uploaded_file.size > 5 * 1024 * 1024:
        st.error("Le fichier dépasse la limite de 5 Mo.")
        st.stop()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Document original")

        if uploaded_file.type.startswith("image/"):
            st.image(
                uploaded_file.getvalue(),
                use_container_width=True
            )
        else:
            st.info(f"📄 {uploaded_file.name}")

            st.download_button(
                "Consulter le PDF",
                data=uploaded_file.getvalue(),
                file_name=uploaded_file.name,
                mime="application/pdf"
            )

    with col2:
        st.subheader("Informations du fichier")

        st.write(f"**Nom :** {uploaded_file.name}")

        st.write(
            f"**Taille :** "
            f"{uploaded_file.size / 1024:.2f} Ko"
        )

        st.write(f"**Type :** {uploaded_file.type}")

        if st.button(
            "✨ Analyser le ticket",
            type="primary",
            use_container_width=True
        ):

            st.session_state.pop("last_receipt", None)

            try:
                start = time.perf_counter()

                with st.spinner(
                    "Analyse du document en cours... "
                    "OCR et intelligence artificielle."
                ):

                    response = api_request(
                        "POST",
                        "/receipts",
                        files={
                            "file": (
                                uploaded_file.name,
                                uploaded_file.getvalue(),
                                uploaded_file.type
                            )
                        },
                        timeout=180
                    )

                    receipt = response.json()

                elapsed = time.perf_counter() - start

                st.session_state["last_receipt"] = receipt
                st.session_state["scan_duration"] = elapsed

            except APIError as exc:
                st.error(str(exc))


receipt = st.session_state.get("last_receipt")

if receipt:

    st.divider()

    st.success(
        f"Ticket #{receipt['id']} analysé avec succès."
    )

    st.caption(
        f"Temps de traitement : "
        f"{st.session_state['scan_duration']:.2f} secondes"
    )

    st.subheader("Données extraites par l'IA")

    currency = receipt.get("currency") or ""

    def display_amount(value):
        if value is None:
            return "Non détecté"

        return f"{value} {currency}".strip()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total HT",
        display_amount(receipt.get("subtotal"))
    )

    col2.metric(
        "TVA",
        display_amount(receipt.get("tax_total"))
    )

    col3.metric(
        "Total TTC",
        display_amount(receipt.get("total"))
    )

    with st.container(border=True):

        st.write(
            "**Commerce :**",
            receipt.get("merchant_name") or "Non détecté"
        )

        st.write(
            "**Date d'achat :**",
            receipt.get("purchase_date") or "Non détectée"
        )

        st.write(
            "**Devise :**",
            currency or "Non détectée"
        )

        st.write("**Statut :** Brouillon")

    st.subheader("Articles détectés")

    items = receipt.get("items", [])

    if items:

        rows = [
            {
                "Article": item.get("label"),
                "Quantité": item.get("quantity"),
                "Prix unitaire": item.get("unit_price"),
                "Total": item.get("line_total")
            }
            for item in items
        ]

        st.dataframe(
            rows,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning("Aucun article détecté.")

    st.info(
        "Les données extraites par l'IA peuvent contenir "
        "des erreurs. Vérifiez-les avant confirmation."
    )

    if st.button(
        "Vérifier et corriger le ticket",
        type="primary"
    ):
        st.session_state["selected_receipt_id"] = receipt["id"]
        st.switch_page("pages/history.py")