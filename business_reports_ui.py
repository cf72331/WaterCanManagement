import io
import pandas as pd
import streamlit as st

from business_reports_service import (
    get_customer_report,
    get_booking_report,
    get_delivery_report,
    get_payment_report,
    get_outstanding_report
)


def display_report(title, records, filename):

    st.write(title)

    if not records:
        st.info("No records available.")
        return

    df = pd.DataFrame(records)

    st.metric("Total Records", len(df))

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    output = io.BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        df.to_excel(
            writer,
            index=False,
            sheet_name="Report"
        )

    st.download_button(
        "Download Excel",
        data=output.getvalue(),
        file_name=filename,
        mime=(
            "application/vnd.openxmlformats-"
            "officedocument.spreadsheetml.sheet"
        ),
        use_container_width=True
    )


def show_business_reports(user):

    st.subheader("Detailed Business Reports")

    tabs = st.tabs([
        "Customers",
        "Bookings",
        "Deliveries",
        "Payments",
        "Invoice Balances"
    ])

    reports = [
        (
            "Customer Report",
            get_customer_report,
            "customers_report.xlsx"
        ),
        (
            "Booking Report",
            get_booking_report,
            "bookings_report.xlsx"
        ),
        (
            "Delivery Report",
            get_delivery_report,
            "deliveries_report.xlsx"
        ),
        (
            "Payment Report",
            get_payment_report,
            "payments_report.xlsx"
        ),
        (
            "Invoice Balance Report",
            get_outstanding_report,
            "invoice_balances_report.xlsx"
        )
    ]

    for tab, (title, function, filename) in zip(tabs, reports):

        with tab:

            try:
                records = function(user["user_id"])

                display_report(
                    title,
                    records,
                    filename
                )

            except PermissionError:
                st.error("Unauthorized vendor access.")