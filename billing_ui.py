import streamlit as st
from datetime import date

from customer_service import get_customers
from invoice_service import generate_invoice, get_invoices
from payment_service import record_payment, get_invoice_balances


def show_billing_management(user):

    st.subheader("Billing and Payment Management")

    tab1, tab2, tab3, tab4 = st.tabs([
        "Generate Invoice",
        "View Invoices",
        "Record Payment",
        "Outstanding Balances"
    ])

    # =====================================
    # TAB 1: GENERATE INVOICE
    # =====================================

    with tab1:

        st.write("Generate invoices for completed deliveries")

        try:
            customers = get_customers(user["user_id"])

            active_customers = [
                customer
                for customer in customers
                if customer["status"] == "ACTIVE"
            ]

            if not active_customers:
                st.info("No active customers available.")

            else:
                customer_map = {
                    customer["customer_id"]: customer
                    for customer in active_customers
                }

                with st.form("invoice_generation_form"):

                    customer_id = st.selectbox(
                        "Select Customer",
                        options=list(customer_map.keys()),
                        format_func=lambda cid: (
                           f"{customer_map[cid]['customer_name']}"
                           f"({customer_map[cid]['mobile_number']})"
                        )
                    )

                    selected_customer = customer_map[customer_id]

                    st.info(
                        f"Billing Type: "
                        f"{selected_customer['billing_type']}"
                    )

                    billing_month = None

                    if selected_customer["billing_type"] == "MONTHLY":

                        selected_month = st.date_input(
                            "Select Billing Month",
                            value=date.today().replace(day=1)
                        )

                        billing_month = selected_month.strftime(
                            "%Y-%m"
                        )

                    submit = st.form_submit_button(
                        "Generate Invoice",
                        use_container_width=True
                    )

                if submit:

                    success, message = generate_invoice(
                        user_id=user["user_id"],
                        customer_id=customer_id,
                        billing_month=billing_month
                    )

                    if success:
                        st.success(message)
                    else:
                        st.error(message)

        except PermissionError:
            st.error("Unauthorized vendor access.")

    # =====================================
    # TAB 2: VIEW INVOICES
    # =====================================

    with tab2:

        try:
            invoices = get_invoices(user["user_id"])

            if invoices:

                for invoice in invoices:
                    invoice["total_amount_rupees"] = (
                        invoice["total_amount_paise"] / 100
                    )

                st.dataframe(
                    invoices,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.info("No invoices generated yet.")

        except PermissionError:
            st.error("Unauthorized vendor access.")

    # =====================================
    # TAB 3: RECORD PAYMENT
    # =====================================

    with tab3:

        if "payment_success_message" in st.session_state:
            st.success(
                st.session_state.pop("payment_success_message")
            )

        try:
            balances = get_invoice_balances(user["user_id"])

            unpaid_invoices = [
                invoice
                for invoice in balances
                if invoice["outstanding_paise"] > 0
            ]

            if not unpaid_invoices:
                st.info("No outstanding invoices.")

            else:

                invoice_map = {
                    invoice["invoice_id"]: invoice
                    for invoice in unpaid_invoices
                }

                with st.form("payment_form"):

                    invoice_id = st.selectbox(
                        "Select Invoice",
                        options=list(invoice_map.keys()),
                        format_func=lambda iid: (
                            f"Invoice #{iid} - "
                            f"{invoice_map[iid]['customer_name']}"
                        )
                    )

                    selected_invoice = invoice_map[invoice_id]

                    outstanding_rupees = (
                        selected_invoice["outstanding_paise"] / 100
                    )

                    st.info(
                        f"Outstanding Amount: "
                        f"₹{outstanding_rupees:.2f}"
                    )

                    amount = st.number_input(
                        "Payment Amount (₹)",
                        min_value=0.01,
                        max_value=float(outstanding_rupees),
                        value=float(outstanding_rupees),
                        step=1.0
                    )

                    payment_method = st.selectbox(
                        "Payment Method",
                        ["CASH", "UPI", "BANK_TRANSFER"]
                    )

                    reference_number = st.text_input(
                        "Payment Reference (Optional)"
                    )

                    submit = st.form_submit_button(
                        "Record Payment",
                        use_container_width=True
                    )

                if submit:

                    success, message = record_payment(
                        user_id=user["user_id"],
                        invoice_id=invoice_id,
                        amount=amount,
                        payment_method=payment_method,
                        reference_number=reference_number
                    )

                    if success:
                        st.session_state["payment_success_message"] = message
                        st.rerun()
                    else:
                        st.error(message)

        except PermissionError:
            st.error("Unauthorized vendor access.")

    # =====================================
    # TAB 4: OUTSTANDING BALANCES
    # =====================================

    with tab4:

        try:
            balances = get_invoice_balances(user["user_id"])

            if balances:

                for invoice in balances:
                    invoice["total_rupees"] = (
                        invoice["total_amount_paise"] / 100
                    )

                    invoice["paid_rupees"] = (
                        invoice["paid_paise"] / 100
                    )

                    invoice["outstanding_rupees"] = (
                        invoice["outstanding_paise"] / 100
                    )

                st.dataframe(
                    balances,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.info("No invoice balances available.")

        except PermissionError:
            st.error("Unauthorized vendor access.")