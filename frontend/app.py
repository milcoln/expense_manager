import streamlit as st
from add_update_ui import add_update_tab
from analytics_ui import analytics_tab
from auth_ui import auth_page

st.set_page_config(
    page_title="💸 Expense Manager",
    page_icon="💸",
    layout="wide",
)

# ── Guard: show auth page if not logged in ──────────────────────────────────
if "token" not in st.session_state:
    auth_page()
    st.stop()

# ── Sidebar: user info + logout ─────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"### 👤 {st.session_state.get('username', 'User')}")
    st.markdown("---")
    if st.button("🚪 Logout", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

# ── Main app tabs ───────────────────────────────────────────────────────────
st.title("💸 Personal Expense Manager")

tab1, tab2 = st.tabs(["➕ Add / Update", "📊 Analytics"])

with tab1:
    add_update_tab()

with tab2:
    analytics_tab()
