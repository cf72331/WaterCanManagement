import streamlit as st
from auth import authenticate_user

# Application configuration
st.set_page_config(
    page_title="Water Can Management",
    page_icon="💧",
    layout="wide"
)

# Initialize login session
if "user" not in st.session_state:
    st.session_state.user = None


# Login screen
def show_login():

    st.title("💧 Water Can Management System")
    st.subheader("Login")

    with st.form("login_form"):

        username = st.text_input("Username")
        password = st.text_input(
            "Password",
            type="password"
        )

        login_button = st.form_submit_button(
            "Login",
            use_container_width=True
        )

    if login_button:

        user = authenticate_user(username, password)

        if user:
            st.session_state.user = user
            st.rerun()
        else:
            st.error("Invalid username or password.")


# Main application
def show_application():

    user = st.session_state.user

    st.title("💧 Water Can Management System")

    with st.sidebar:

        st.success(f"Welcome, {user['username']}")
        st.caption(f"Role: {user['role']}")

        st.divider()

        # Role-based navigation
        if user["role"] == "SUPER_ADMIN":

            modules = [
                "Dashboard",
                "Vendor Management"
            ]

        elif user["role"] == "VENDOR_ADMIN":

            modules = [
                "Dashboard",
                "Customer Management",
                "Bookings",
                "Deliveries",
                "Billing",
                "Reports"
            ]

        elif user["role"] == "DELIVERY_STAFF":

            modules = [
                "Dashboard",
                "Assigned Deliveries"
            ]

        else:
            st.error("Unauthorized role.")
            return

        menu = st.radio(
            "Navigation",
            modules
        )

        st.divider()

        if st.button("Logout", use_container_width=True):
            st.session_state.user = None
            st.rerun()

    st.subheader(menu)

    st.info(f"{menu} module will be implemented soon.")


# Application entry point
if st.session_state.user is None:
    show_login()
else:
    show_application()
