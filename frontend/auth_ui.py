import streamlit as st
import requests
from api_client import get_api_url, API_TIMEOUT


def auth_page():
    """Renders login / register form. Returns True when user is authenticated."""
    st.markdown(
        """
        <style>
        .auth-header { text-align: center; margin-bottom: 1rem; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<div class='auth-header'><h1>💸 Expense Manager</h1><p>Track your spending, own your finances.</p></div>", unsafe_allow_html=True)

    tab_login, tab_register = st.tabs(["🔑 Login", "📝 Register"])

    # ── LOGIN ──────────────────────────────────────────────────────────────
    with tab_login:
        st.markdown("### Welcome back!")
        username = st.text_input("Username", key="login_username")
        password = st.text_input("Password", type="password", key="login_password")

        if st.button("Login", type="primary", use_container_width=True, key="btn_login"):
            if not username or not password:
                st.warning("Please enter both username and password.")
            else:
                try:
                    api_url = get_api_url()
                    resp = requests.post(
                        f"{api_url}/login",
                        data={"username": username, "password": password},
                        timeout=API_TIMEOUT,
                    )
                    if resp.status_code == 200:
                        data = resp.json()
                        st.session_state["token"] = data["access_token"]
                        st.session_state["username"] = username
                        st.success(f"Welcome back, {username}! 🎉")
                        st.rerun()
                    else:
                        st.error("❌ Incorrect username or password.")
                except requests.RequestException:
                    st.error(f"❌ Could not reach backend API at {get_api_url()}. Is the backend running?")

    # ── REGISTER ───────────────────────────────────────────────────────────
    with tab_register:
        st.markdown("### Create your account")
        new_username = st.text_input("Choose a username", key="reg_username")
        new_password = st.text_input("Choose a password", type="password", key="reg_password")
        confirm_password = st.text_input("Confirm password", type="password", key="reg_confirm")

        if st.button("Register", type="primary", use_container_width=True, key="btn_register"):
            if not new_username or not new_password:
                st.warning("Please fill in all fields.")
            elif new_password != confirm_password:
                st.error("❌ Passwords do not match.")
            elif len(new_password) < 6:
                st.error("❌ Password must be at least 6 characters.")
            else:
                try:
                    api_url = get_api_url()
                    resp = requests.post(
                        f"{api_url}/register",
                        json={"username": new_username, "password": new_password},
                        timeout=API_TIMEOUT,
                    )
                    if resp.status_code == 201:
                        st.success("✅ Account created! Please switch to the Login tab.")
                    elif resp.status_code == 400:
                        st.error("❌ Username already taken. Try another.")
                    else:
                        st.error("❌ Registration failed. Please check the backend logs.")
                except requests.RequestException:
                    st.error(f"❌ Could not reach backend API at {get_api_url()}. Is the backend running?")
