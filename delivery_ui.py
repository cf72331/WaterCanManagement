import streamlit as st
from datetime import date

from booking_service import get_bookings
from delivery_service import (
    record_delivery,
    get_deliveries,
    get_customer_can_balances
)


def show_delivery_management(user):

    st.subheader("Delivery Management")

    tab1, tab2, tab3 = st.tabs([
        "Record Delivery",
        "Delivery History",
        "Outstanding Cans"
    ])

    # TAB 1: RECORD DELIVERY
    with tab1:

        st.write("Record delivery against a confirmed booking")

        try:
            bookings = get_bookings(user["user_id"])
            deliveries = get_deliveries(user["user_id"])

            delivered_booking_ids = {
                delivery["booking_id"]
                for delivery in deliveries
            }

            eligible_bookings = [
                booking
                for booking in bookings
                if booking["status"] == "CONFIRMED"
                and booking["booking_id"] not in delivered_booking_ids
            ]

            if not eligible_bookings:

                st.info("No confirmed bookings awaiting delivery.")

            else:

                booking_map = {
                    booking["booking_id"]: booking
                    for booking in eligible_bookings
                }

                with st.form("delivery_form"):

                    booking_id = st.selectbox(
                        "Select Confirmed Booking",
                        options=list(booking_map.keys()),
                        format_func=lambda bid: (
                            f"Booking #{bid} - "
                            f"{booking_map[bid]['customer_name']} "
                            f"({booking_map[bid]['quantity']} cans)"
                        )
                    )

                    selected_booking = booking_map[booking_id]

                    st.info(
                        f"Customer: {selected_booking['customer_name']} | "
                        f"Cans to Deliver: {selected_booking['quantity']}"
                    )

                    empty_cans_returned = st.number_input(
                        "Empty Cans Returned",
                        min_value=0,
                        value=0,
                        step=1
                    )

                    delivery_date = st.date_input(
                        "Actual Delivery Date",
                        value=date.today(),
                        max_value=date.today()
                    )

                    submit = st.form_submit_button(
                        "Record Delivery",
                        use_container_width=True
                    )

                if submit:

                    success, message = record_delivery(
                        user_id=user["user_id"],
                        booking_id=booking_id,
                        empty_cans_returned=int(empty_cans_returned),
                        delivery_date=delivery_date
                    )

                    if success:
                        st.success(message)
                    else:
                        st.error(message)

        except PermissionError:
            st.error("Unauthorized vendor access.")

    # TAB 2: DELIVERY HISTORY
    with tab2:

        try:
            deliveries = get_deliveries(user["user_id"])

            if deliveries:
                st.dataframe(
                    deliveries,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No deliveries recorded yet.")

        except PermissionError:
            st.error("Unauthorized vendor access.")

    # TAB 3: OUTSTANDING CANS
    with tab3:

        try:
            balances = get_customer_can_balances(user["user_id"])

            if balances:
                st.dataframe(
                    balances,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No customer balances available.")

        except PermissionError:
            st.error("Unauthorized vendor access.")