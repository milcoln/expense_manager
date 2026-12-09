import streamlit as st
from datetime import date
import requests
import pandas as pd
import plotly.express as px
from api_client import get_api_url, auth_headers, API_TIMEOUT

CATEGORY_BUDGETS_KEY = "category_budgets"
ANALYTICS_DATA_KEY = "analytics_data"
CATEGORIES = ["Rent", "Food", "Shopping", "Entertainment", "Other"]


def analytics_tab():
    st.markdown("### 📊 Analytics Dashboard")

    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", value=date.today().replace(day=1), max_value=date.today())
    with col2:
        end_date = st.date_input("End Date", value=date.today(), max_value=date.today())

    if st.button("📈 Get Analytics", type="primary"):
        payload = {
            "start_date": start_date.strftime("%Y-%m-%d"),
            "end_date": end_date.strftime("%Y-%m-%d"),
        }

        api_url = get_api_url()
        try:
            resp_breakdown = requests.post(
                f"{api_url}/analytics/", json=payload, headers=auth_headers(), timeout=API_TIMEOUT
            )
            resp_trend = requests.post(
                f"{api_url}/analytics/monthly-trend", json=payload, headers=auth_headers(), timeout=API_TIMEOUT
            )
        except requests.RequestException:
            st.error(f"❌ Could not reach backend API at {api_url}. Is the backend running?")
            return

        if resp_breakdown.status_code == 401 or resp_trend.status_code == 401:
            st.error("Session expired. Please log in again.")
            del st.session_state["token"]
            st.rerun()

        if resp_breakdown.status_code != 200 or resp_trend.status_code != 200:
            st.error("❌ Failed to fetch analytics from the backend.")
            return

        st.session_state[ANALYTICS_DATA_KEY] = {
            "breakdown": resp_breakdown.json(),
            "trend_data": resp_trend.json(),
            "start_date": str(start_date),
            "end_date": str(end_date),
        }

    analytics_data = st.session_state.get(ANALYTICS_DATA_KEY)
    if not analytics_data:
        return

    breakdown = analytics_data["breakdown"]
    trend_data = analytics_data["trend_data"]
    saved_start = analytics_data["start_date"]
    saved_end = analytics_data["end_date"]

    # ═══════════════ 1. CATEGORY BREAKDOWN ═════════════════════════════
    st.markdown("---")
    st.subheader("🏷️ Spending by Category")

    if breakdown:
        data = {
            "Category": list(breakdown.keys()),
            "Total (₹)": [breakdown[c]["total"] for c in breakdown],
            "Percentage": [round(breakdown[c]["percentage"], 2) for c in breakdown],
        }
        df = pd.DataFrame(data).sort_values("Percentage", ascending=False)

        fig_bar = px.bar(
            df, x="Category", y="Total (₹)", color="Category",
            text=df["Percentage"].apply(lambda x: f"{x:.1f}%"),
            title="Total Spending per Category",
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        fig_bar.update_traces(textposition="outside")
        fig_bar.update_layout(showlegend=False, height=380)
        st.plotly_chart(fig_bar, use_container_width=True)

        # Formatted table
        df_display = df.copy()
        df_display["Total (₹)"] = df_display["Total (₹)"].map("₹{:.2f}".format)
        df_display["Percentage"] = df_display["Percentage"].map("{:.2f}%".format)
        st.dataframe(df_display.reset_index(drop=True), use_container_width=True)

        # 📥 CSV export
        csv_bytes = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Export to CSV",
            data=csv_bytes,
            file_name=f"expenses_{saved_start}_to_{saved_end}.csv",
            mime="text/csv",
        )
    else:
        st.info("No expense data found for the selected date range.")

    # ═══════════════ 2. DAILY TREND LINE CHART ═════════════════════════
    st.markdown("---")
    st.subheader("📅 Daily Spending Trend")

    if trend_data:
        df_trend = pd.DataFrame(trend_data)
        df_trend["date"] = pd.to_datetime(df_trend["date"])
        df_trend = df_trend.rename(columns={"total": "Daily Total (₹)"})

        fig_line = px.line(
            df_trend, x="date", y="Daily Total (₹)",
            markers=True,
            title="Daily Spending Over Selected Period",
            color_discrete_sequence=["#6C63FF"],
        )
        span_days = (df_trend["date"].max() - df_trend["date"].min()).days
        xaxis_cfg = {
            "title": "Date",
            "tickformat": "%b %d, %Y",
        }
        if span_days == 0:
            xaxis_cfg["tickvals"] = df_trend["date"].tolist()
        elif span_days <= 14:
            xaxis_cfg["dtick"] = "D1"

        fig_line.update_traces(
            hovertemplate="%{x|%b %d, %Y}<br>Daily Total: ₹%{y:,.2f}<extra></extra>"
        )
        fig_line.update_layout(
            height=350,
            xaxis=xaxis_cfg,
            yaxis_title="Amount (₹)",
        )
        st.plotly_chart(fig_line, use_container_width=True)
    else:
        st.info("No daily trend data found for the selected date range.")

    # ═══════════════ 3. BUDGET TRACKER ═════════════════════════════════
    st.markdown("---")
    st.subheader("🎯 Budget Tracker")
    st.caption("Set your monthly budget per category and see where you stand.")

    if breakdown:
        if CATEGORY_BUDGETS_KEY not in st.session_state:
            st.session_state[CATEGORY_BUDGETS_KEY] = {c: 5000 for c in CATEGORIES}

        budgets = st.session_state[CATEGORY_BUDGETS_KEY]
        bcols = st.columns(len(CATEGORIES))
        for col, cat in zip(bcols, CATEGORIES):
            with col:
                budgets[cat] = st.number_input(
                    f"{cat} budget (₹)", min_value=0, step=500,
                    value=budgets[cat], key=f"budget_{cat}"
                )

        st.markdown("")
        for cat in CATEGORIES:
            spent = breakdown.get(cat, {}).get("total", 0)
            budget = budgets[cat] if budgets[cat] > 0 else 1
            pct = min(spent / budget, 1.0)
            label_color = "🟢" if pct < 0.75 else ("🟡" if pct < 1.0 else "🔴")
            st.markdown(f"{label_color} **{cat}** — ₹{spent:,.2f} / ₹{budget:,}  ({pct*100:.1f}%)")
            st.progress(pct)
