import streamlit as st

from auth import login, logout
from api_client import APIError


st.set_page_config(
    page_title="AI Receipt Scanner",
    page_icon="🧾",
    layout="wide",
    initial_sidebar_state="expanded"
)


def login_page():
    st.markdown(
        "<h1 style='text-align:center;'>🧾 AI Receipt Scanner</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;'>"
        "Digitalisation intelligente des tickets de caisse"
        "</p>",
        unsafe_allow_html=True
    )

    st.divider()

    _, center, _ = st.columns([1, 1.5, 1])

    with center:
        with st.container(border=True):
            st.subheader("Connexion")

            with st.form("login_form"):
                email = st.text_input(
                    "Adresse email",
                    placeholder="utilisateur@example.com"
                )

                password = st.text_input(
                    "Mot de passe",
                    type="password"
                )

                submitted = st.form_submit_button(
                    "Se connecter",
                    type="primary",
                    use_container_width=True
                )

            if submitted:
                if not email or not password:
                    st.warning("Veuillez remplir tous les champs.")
                else:
                    try:
                        with st.spinner("Connexion en cours..."):
                            login(email.strip(), password)

                        st.rerun()

                    except APIError as exc:
                        st.error(str(exc))

        st.caption(
            "AI Receipt Scanner — Google Cloud & LLMOps"
        )


user = st.session_state.get("user")

if not user:
    page = st.navigation([
        st.Page(login_page, title="Connexion")
    ], position="hidden")

else:
    with st.sidebar:
        st.title("🧾 Receipt Scanner")

        st.divider()

        st.write(user["email"])

        role_label = (
            "Administrateur"
            if user["role"] == "ADMIN"
            else "Caissier"
        )

        st.caption(role_label)

        st.divider()

        if st.button(
            "Se déconnecter",
            use_container_width=True
        ):
            logout()

    if user["role"] == "ADMIN":
        page = st.navigation([
            st.Page(
                "pages/admin.py",
                title="Gestion des caissiers",
                icon="👥"
            )
        ])

    elif user["role"] == "CASHIER":
        page = st.navigation([
            st.Page(
                "pages/scanner.py",
                title="Scanner un ticket",
                icon="📷"
            ),
            st.Page(
                "pages/history.py",
                title="Historique",
                icon="📋"
            )
        ])

    else:
        st.error("Rôle utilisateur inconnu.")
        st.stop()

page.run()