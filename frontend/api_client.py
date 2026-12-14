import os

import requests
import streamlit as st


API_URL = os.getenv(
    "API_URL",
    "http://localhost:8000/api/v1"
).rstrip("/")


class APIError(Exception):
    pass


def api_request(
    method,
    endpoint,
    authenticated=True,
    **kwargs
):
    url = f"{API_URL}{endpoint}"
    headers = kwargs.pop("headers", {})
    timeout = kwargs.pop("timeout", 180)

    if authenticated:
        token = st.session_state.get("access_token")

        if not token:
            raise APIError("Veuillez vous connecter.")

        headers["Authorization"] = f"Bearer {token}"

    try:
        response = requests.request(
            method,
            url,
            headers=headers,
            timeout=timeout,
            **kwargs
        )

        if response.status_code == 401 and authenticated:
            refresh_token = st.session_state.get("refresh_token")

            refresh_response = requests.post(
                f"{API_URL}/auth/refresh",
                json={"refresh_token": refresh_token},
                timeout=15
            )

            if not refresh_response.ok:
                st.session_state.clear()
                st.rerun()

            tokens = refresh_response.json()

            st.session_state["access_token"] = tokens["access_token"]
            st.session_state["refresh_token"] = tokens["refresh_token"]

            headers["Authorization"] = (
                f"Bearer {tokens['access_token']}"
            )

            response = requests.request(
                method,
                url,
                headers=headers,
                timeout=timeout,
                **kwargs
            )

        if not response.ok:
            try:
                detail = response.json().get("detail", response.text)
            except ValueError:
                detail = response.text

            raise APIError(str(detail))

        return response

    except requests.RequestException as exc:
        raise APIError(
            "Impossible de communiquer avec le serveur."
        ) from exc