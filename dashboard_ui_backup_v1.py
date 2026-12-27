import streamlit as st

from dashboard_service import get_dashboard_metrics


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

    st.info(
        "Financial metrics and detailed business reports "
        "will be added in the next phase."
    )