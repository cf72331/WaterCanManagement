import streamlit as st

from dashboard_service import get_dashboard_metrics
from financial_dashboard_service import get_financial_dashboard_metrics


def show_dashboard(user):

    st.subheader("Business Dashboard")

    try:
        metrics = get_dashboard_metrics(user["user_id"])

    except PermissionError:
        st.error("Unauthorized vendor access.")
        return

    st.caption("Overview of your water-can business")

    # First row
    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            label="👥 Active Customers",
            value=metrics["total_customers"]
        )

    with col2:
        st.metric(
            label="📦 Today's Bookings",
            value=metrics["todays_bookings"]
        )

    st.divider()

    # Second row
    col3, col4 = st.columns(2)

    with col3:
        st.metric(
            label="🚚 Pending Deliveries",
            value=metrics["pending_deliveries"]
        )

    with col4:
        st.metric(
            label="🛢️ Outstanding Cans",
            value=metrics["outstanding_cans"]
        )

    st.divider()

        # Financial Dashboard
    st.subheader("Financial Overview")

    try:
        financial = get_financial_dashboard_metrics(
            user["user_id"]
        )

    except PermissionError:
        st.error("Unauthorized financial dashboard access.")
        return

    col5, col6 = st.columns(2)

    with col5:
        st.metric(
            "💰 Today's Collections",
            f"₹{financial['todays_collections_paise'] / 100:,.2f}"
        )

    with col6:
        st.metric(
            "📈 Monthly Water Sales",
            f"₹{financial['monthly_sales_paise'] / 100:,.2f}"
        )

    st.divider()

    col7, col8 = st.columns(2)

    with col7:
        st.metric(
            "🔴 Outstanding Payments",
            f"₹{financial['outstanding_payments_paise'] / 100:,.2f}"
        )

    with col8:
        st.metric(
            "🚚 Monthly Completed Deliveries",
            financial["monthly_deliveries"]
        )