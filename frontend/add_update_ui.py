import streamlit as st
from datetime import date
import requests
from api_client import get_api_url, auth_headers, API_TIMEOUT

CATEGORIES = ["Rent", "Food", "Shopping", "Entertainment", "Other"]
DEFAULT_CATEGORY = "Shopping"


def _next_uid() -> int:
    uid = st.session_state.get("row_uid_counter", 0) + 1
    st.session_state["row_uid_counter"] = uid
    return uid


def _init_rows(existing_expenses: list):
    """Seed session-state rows with fresh unique widget IDs."""
    if existing_expenses:
        st.session_state.expense_rows = [
            {
                "uid": _next_uid(),
                "amount": float(e["amount"]),
                "category": e["category"],
                "notes": e.get("notes") or "",
            }
            for e in existing_expenses
        ]
    else:
        st.session_state.expense_rows = [
            {"uid": _next_uid(), "amount": 0.0, "category": DEFAULT_CATEGORY, "notes": ""}
        ]


def add_update_tab():
    st.markdown("### 📅 Select Date")
    selected_date = st.date_input(
        "Date", value=date.today(), max_value=date.today(), label_visibility="collapsed"
    )

    # Re-initialise rows whenever the date changes
    date_key = f"loaded_date_{selected_date}"
    if date_key not in st.session_state:
        api_url = get_api_url()
        try:
            response = requests.get(
                f"{api_url}/expenses/{selected_date}", headers=auth_headers(), timeout=API_TIMEOUT
            )
            if response.status_code == 401:
                st.error("Session expired. Please log in again.")
                del st.session_state["token"]
                st.rerun()
            existing_expenses = response.json() if response.status_code == 200 else []
        except requests.RequestException:
            st.error(f"❌ Could not reach backend API at {api_url}.")
            existing_expenses = []

        keys_to_remove = [k for k in st.session_state if k.startswith("loaded_date_")]
        for k in keys_to_remove:
            del st.session_state[k]
        st.session_state[date_key] = True
        _init_rows(existing_expenses)

    # ── Header row ─────────────────────────────────────────────────────────
    st.markdown("---")
    hcol1, hcol2, hcol3, hcol4 = st.columns([2, 2, 3, 1])
    hcol1.markdown("**💰 Amount**")
    hcol2.markdown("**🏷️ Category**")
    hcol3.markdown("**📝 Notes**")
    hcol4.markdown("**❌**")

    # ── Editable rows ───────────────────────────────────────────────────────
    rows = st.session_state.expense_rows
    rows_to_delete = []

    for i, row in enumerate(rows):
        uid = row["uid"]
        col1, col2, col3, col4 = st.columns([2, 2, 3, 1])
        with col1:
            row["amount"] = st.number_input(
                label=f"amount_{uid}", min_value=0.0, step=1.0,
                value=float(row["amount"]), key=f"amount_{uid}", label_visibility="collapsed",
            )
        with col2:
            idx = CATEGORIES.index(row["category"]) if row["category"] in CATEGORIES else 0
            row["category"] = st.selectbox(
                label=f"category_{uid}", options=CATEGORIES, index=idx,
                key=f"category_{uid}", label_visibility="collapsed",
            )
        with col3:
            row["notes"] = st.text_input(
                label=f"notes_{uid}", value=row["notes"] or "",
                key=f"notes_{uid}", label_visibility="collapsed",
            )
        with col4:
            if st.button("🗑️", key=f"delete_{uid}", help="Remove this row"):
                rows_to_delete.append(i)

    for idx in sorted(rows_to_delete, reverse=True):
        rows.pop(idx)
    if rows_to_delete:
        st.rerun()

    # ── Add-row button ──────────────────────────────────────────────────────
    st.markdown("")
    if st.button("➕ Add Expense Row", use_container_width=False):
        st.session_state.expense_rows.append(
            {"uid": _next_uid(), "amount": 0.0, "category": DEFAULT_CATEGORY, "notes": ""}
        )
        st.rerun()

    # ── Save button ─────────────────────────────────────────────────────────
    st.markdown("---")
    if st.button("💾 Save Expenses", type="primary", use_container_width=True):
        filtered = [
            {"amount": r["amount"], "category": r["category"], "notes": r["notes"] or ""}
            for r in rows if r["amount"] > 0
        ]
        api_url = get_api_url()
        try:
            response = requests.post(
                f"{api_url}/expenses/{selected_date}",
                json=filtered,
                headers=auth_headers(),
                timeout=API_TIMEOUT,
            )
            if response.status_code == 200:
                _init_rows(filtered)
                st.success("✅ Expenses saved successfully!")
            elif response.status_code == 401:
                st.error("Session expired. Please log in again.")
                del st.session_state["token"]
                st.rerun()
            else:
                st.error("❌ Failed to save expenses. Please check the backend.")
        except requests.RequestException:
            st.error(f"❌ Could not reach backend API at {api_url}. Is the backend running?")
