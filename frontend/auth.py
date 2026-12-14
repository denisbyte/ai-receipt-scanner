import streamlit as st

from api_client import api_request, APIError


def login(email: str, password: str):
    response = api_request(
        "POST",
        "/auth/login",
        authenticated=False,
        json={
            "email": email,
            "password": password
        }
    )

    tokens = response.json()

    st.session_state["access_token"] = tokens["access_token"]
    st.session_state["refresh_token"] = tokens["refresh_token"]

    try:
        user = api_request("GET", "/auth/me").json()
        st.session_state["user"] = user

    except APIError:
        st.session_state.clear()
        raise


def logout():
    refresh_token = st.session_state.get("refresh_token")

    try:
        if refresh_token:
            api_request(
                "POST",
                "/auth/logout",
                authenticated=False,
                json={"refresh_token": refresh_token}
            )

    except APIError:
        pass

    finally:
        st.session_state.clear()

    st.rerun()


def require_role(role: str):
    user = st.session_state.get("user")

    if not user or user["role"] != role:
        st.error("Accès non autorisé.")
        st.stop()