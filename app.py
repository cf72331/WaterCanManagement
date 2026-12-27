import streamlit as st
from auth import authenticate_user
from vendor_service import register_vendor, get_vendors
from customer_service import register_customer, get_customers
from booking_service import create_booking, get_bookings
from booking_status_service import update_booking_status
from delivery_ui import show_delivery_management
from billing_ui import show_billing_management
from dashboard_ui import show_dashboard
from reports_ui import show_reports
from datetime import date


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

def show_customer_management(user):

    st.subheader("Customer Management")

    tab1, tab2 = st.tabs([
        "Register Customer",
        "View Customers"
    ])

    with tab1:

        st.write("Register a new customer")

        with st.form("customer_registration_form"):

            customer_name = st.text_input("Customer Name *")

            mobile_number = st.text_input("Mobile Number *")

            address = st.text_area("Customer Address")

            billing_type = st.selectbox(
                "Billing Type",
                ["PER_DELIVERY", "MONTHLY"],
                format_func=lambda x: {
                    "PER_DELIVERY": "Pay per Delivery",
                    "MONTHLY": "Monthly Billing"
                }[x]
            )

            price_per_can = st.number_input(
                "Price per Can (₹)",
                min_value=0.0,
                value=40.0,
                step=1.0
            )

            opening_can_balance = st.number_input(
                "Opening Can Balance",
                min_value=0,
                value=0,
                step=1
            )

            security_deposit = st.number_input(
                "Opening Security Deposit (₹)",
                min_value=0.0,
                value=0.0,
                step=50.0
            )

            submit = st.form_submit_button(
                "Register Customer",
                use_container_width=True
            )

        if submit:

            try:
                success, message = register_customer(
                    user_id=user["user_id"],
                    customer_name=customer_name,
                    mobile_number=mobile_number,
                    address=address,
                    billing_type=billing_type,
                    price_per_can=price_per_can,
                    opening_can_balance=int(opening_can_balance),
                    security_deposit=security_deposit
                )

                if success:
                    st.success(message)
                else:
                    st.error(message)

            except PermissionError:
                st.error("Unauthorized vendor access.")

    with tab2:

        try:
            customers = get_customers(user["user_id"])

            if customers:
                st.dataframe(
                    customers,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No customers registered yet.")

        except PermissionError:
            st.error("Unauthorized vendor access.")

def show_booking_management(user):

    st.subheader("Water Can Booking Management")

    tab1, tab2 = st.tabs([
        "Create Booking",
        "View Bookings"
    ])

    with tab1:

        st.write("Create a new water-can booking")

        try:
            customers = get_customers(user["user_id"])
        except PermissionError:
            st.error("Unauthorized vendor access.")
            return

        active_customers = [
            customer
            for customer in customers
            if customer["status"] == "ACTIVE"
        ]

        if not active_customers:
            st.warning(
                "No active customers found. "
                "Please register a customer first."
            )

        else:

            customer_map = {
                customer["customer_id"]: customer
                for customer in active_customers
            }

            with st.form("booking_form"):

                customer_id = st.selectbox(
                    "Select Customer *",
                    options=list(customer_map.keys()),
                    format_func=lambda cid: (
                        f"{customer_map[cid]['customer_name']} "
                        f"({customer_map[cid]['mobile_number']})"
                    )
                )

                selected_customer = customer_map[customer_id]

                quantity = st.number_input(
                    "Number of Water Cans *",
                    min_value=1,
                    value=1,
                    step=1
                )

                delivery_date = st.date_input(
                    "Requested Delivery Date *",
                    value=date.today(),
                    min_value=date.today()
                )

                price = selected_customer["price_per_can"]
                total = price * quantity

                st.info(
                    f"Price per Can: ₹{price:.2f} | "
                    f"Total Amount: ₹{total:.2f}"
                )

                submit = st.form_submit_button(
                    "Create Booking",
                    use_container_width=True
                )

            if submit:

                try:
                    success, message = create_booking(
                        user_id=user["user_id"],
                        customer_id=customer_id,
                        quantity=int(quantity),
                        delivery_date=delivery_date
                    )

                    if success:
                        st.success(message)
                    else:
                        st.error(message)

                except PermissionError:
                    st.error("Unauthorized vendor access.")

               # ==========================================
    # TAB 2: VIEW AND UPDATE BOOKINGS
    # ==========================================

    with tab2:

        try:
            bookings = get_bookings(user["user_id"])

            if bookings:

                # Display existing bookings
                st.dataframe(
                    bookings,
                    use_container_width=True,
                    hide_index=True
                )

                st.divider()

                st.subheader("Update Booking Status")

                # Only pending and confirmed bookings
                # are eligible for status updates
                editable_bookings = [
                    booking
                    for booking in bookings
                    if booking["status"] in (
                        "PENDING",
                        "CONFIRMED"
                    )
                ]

                if editable_bookings:

                    booking_map = {
                        booking["booking_id"]: booking
                        for booking in editable_bookings
                    }

                    selected_booking_id = st.selectbox(
                        "Select Booking",
                        options=list(booking_map.keys()),
                        format_func=lambda bid: (
                            f"Booking #{bid} - "
                            f"{booking_map[bid]['customer_name']} "
                            f"({booking_map[bid]['status']})"
                        )
                    )

                    selected_booking = booking_map[
                        selected_booking_id
                    ]

                    current_status = selected_booking["status"]

                    # Determine allowed actions
                    if current_status == "PENDING":

                        allowed_actions = [
                            "CONFIRMED",
                            "CANCELLED"
                        ]

                    elif current_status == "CONFIRMED":

                        allowed_actions = [
                            "CANCELLED"
                        ]

                    else:

                        allowed_actions = []

                    if allowed_actions:

                        new_status = st.selectbox(
                            "Select Action",
                            options=allowed_actions,
                            format_func=lambda status: {
                                "CONFIRMED": "Confirm Booking",
                                "CANCELLED": "Cancel Booking"
                            }[status]
                        )

                        if st.button(
                            "Update Booking Status",
                            use_container_width=True
                        ):

                            success, message = update_booking_status(
                                user_id=user["user_id"],
                                booking_id=selected_booking_id,
                                new_status=new_status
                            )

                            if success:

                                st.success(message)
                                st.rerun()

                            else:

                                st.error(message)

                else:

                    st.info(
                        "No bookings available for status updates."
                    )

            else:

                st.info("No bookings found.")

        except PermissionError:

            st.error("Unauthorized vendor access.")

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

    if menu == "Dashboard":

        if user["role"] == "VENDOR_ADMIN":
            show_dashboard(user)

        elif user["role"] == "SUPER_ADMIN":
            st.subheader("Platform Dashboard")
            st.info("Super Admin dashboard will be implemented later.")

        else:
            st.info("Dashboard access is not configured for this role.")

    elif menu == "Vendor Management":
        if user["role"] == "SUPER_ADMIN":
            show_vendor_management()
        else:
            st.error("Access denied.")

    elif menu == "Customer Management":
        if user["role"] == "VENDOR_ADMIN":
            show_customer_management(user)
        else:
            st.error("Access denied.")

    elif menu == "Bookings":
        if user["role"] == "VENDOR_ADMIN":
            show_booking_management(user)
        else:
            st.error("Access denied.")
    elif menu == "Deliveries":

        if user["role"] == "VENDOR_ADMIN":
            show_delivery_management(user)
        else:
            st.error("Access denied.")
    elif menu == "Billing":

        if user["role"] == "VENDOR_ADMIN":
            show_billing_management(user)
        else:
            st.error("Access denied.")
    elif menu == "Reports":

        if user["role"] == "VENDOR_ADMIN":
            show_reports(user)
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
