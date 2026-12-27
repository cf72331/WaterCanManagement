import streamlit as st

st.set_page_config(
    page_title="Water Can Management",
    page_icon="💧",
    layout="wide"
)

st.title("💧 Water Can Management System")

st.success("Application initialized successfully!")

st.sidebar.title("Navigation")

menu = st.sidebar.radio(
    "Select Module",
    [
        "Dashboard",
        "Vendor Management",
        "Customer Management",
        "Bookings",
        "Deliveries",
        "Billing",
        "Reports"
    ]
)

st.subheader(menu)

st.info(f"{menu} module will be implemented soon.")