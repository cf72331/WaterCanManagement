import streamlit as st
from auth import authenticate_user
from vendor_service import register_vendor, get_vendors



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

def show_vendor_management():

    st.subheader("Vendor Management")

    tab1, tab2 = st.tabs([
        "Register Vendor",
        "View Vendors"
    ])

    with tab1:

        st.write("Register a new water-can supplier")

        with st.form("vendor_registration_form"):

            business_name = st.text_input("Business Name *")
            contact_number = st.text_input("Contact Number *")
            email = st.text_input("Email")
            address = st.text_area("Business Address")

            st.divider()

            st.write("Vendor Admin Account")

            admin_username = st.text_input("Admin Username *")
            admin_password = st.text_input(
                "Admin Password *",
                type="password"
            )

            submit = st.form_submit_button(
                "Register Vendor",
                use_container_width=True
            )

        if submit:

            success, message = register_vendor(
                business_name,
                contact_number,
                email,
                address,
                admin_username,
                admin_password
            )

            if success:
                st.success(message)
            else:
                st.error(message)

    with tab2:

        vendors = get_vendors()

        if vendors:
            st.dataframe(
                vendors,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No vendors registered yet.")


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

    if menu == "Vendor Management":
        if user["role"] == "SUPER_ADMIN":
            show_vendor_management()
        else:
            st.error("Access denied.")
    else:
        st.subheader(menu)
        st.info(f"{menu} module will be implemented soon.")


# Application entry point
if st.session_state.user is None:
    show_login()
else:
    show_application()
