import streamlit as st

from auth import require_role
from api_client import api_request, APIError


require_role("ADMIN")

st.title("👥 Gestion des caissiers")
st.caption("Administration des comptes utilisateurs")

try:
    cashiers = api_request("GET", "/users").json()

except APIError as exc:
    st.error(str(exc))
    st.stop()


# Indicateurs
total = len(cashiers)
active = sum(1 for user in cashiers if user["active"])
inactive = total - active

col1, col2, col3 = st.columns(3)

col1.metric("Total des caissiers", total)
col2.metric("Comptes actifs", active)
col3.metric("Comptes inactifs", inactive)

st.divider()


# Création d'un compte
with st.expander("➕ Créer un compte caissier"):

    with st.form("create_cashier", clear_on_submit=True):

        email = st.text_input("Adresse email")

        password = st.text_input(
            "Mot de passe",
            type="password",
            help="8 caractères minimum"
        )

        confirm_password = st.text_input(
            "Confirmer le mot de passe",
            type="password"
        )

        submitted = st.form_submit_button(
            "Créer le compte",
            type="primary"
        )

    if submitted:

        if not email.strip():
            st.warning("Veuillez renseigner une adresse email.")

        elif not 8 <= len(password) <= 128:
            st.warning(
                "Le mot de passe doit contenir entre "
                "8 et 128 caractères."
            )

        elif password != confirm_password:
            st.warning("Les mots de passe ne correspondent pas.")

        else:
            try:
                api_request(
                    "POST",
                    "/users",
                    json={
                        "email": email.strip(),
                        "password": password
                    }
                )

                st.session_state["admin_message"] = (
                    "Compte caissier créé avec succès."
                )

                st.rerun()

            except APIError as exc:
                st.error(str(exc))


if "admin_message" in st.session_state:
    st.success(st.session_state.pop("admin_message"))


st.divider()

# Liste des comptes
st.subheader("Liste des caissiers")

search = st.text_input(
    "Rechercher un caissier",
    placeholder="Rechercher par email..."
)

filtered_cashiers = [
    user for user in cashiers
    if search.lower() in user["email"].lower()
]

if not filtered_cashiers:
    st.info("Aucun caissier trouvé.")

else:

    for user in filtered_cashiers:

        with st.container(border=True):

            col1, col2, col3 = st.columns([3, 1, 1.5])

            with col1:
                st.write(f"**{user['email']}**")
                st.caption(f"Identifiant : {user['id']}")

            with col2:
                if user["active"]:
                    st.markdown(":green[● Actif]")
                else:
                    st.markdown(":red[● Inactif]")

            with col3:

                label = (
                    "Désactiver"
                    if user["active"]
                    else "Activer"
                )

                if st.button(
                    label,
                    key=f"status_{user['id']}",
                    use_container_width=True
                ):

                    try:
                        api_request(
                            "PATCH",
                            f"/users/{user['id']}/status",
                            json={
                                "active": not user["active"]
                            }
                        )

                        st.session_state["admin_message"] = (
                            "Statut du compte modifié avec succès."
                        )

                        st.rerun()

                    except APIError as exc:
                        st.error(str(exc))