import io
import pandas as pd
import streamlit as st

from reports_service import get_uninvoiced_deliveries
from business_reports_ui import show_business_reports


def show_reports(user):

    st.subheader("Business Reports")

    st.caption(
        "View and download your water-can business reports"
    )

    tab1, = st.tabs([
        "Uninvoiced Deliveries"
    ])

    with tab1:

        st.write(
            "Completed deliveries that have not yet been invoiced"
        )

        try:
            report = get_uninvoiced_deliveries(
                user["user_id"]
            )

        except PermissionError:
            st.error("Unauthorized vendor access.")
            return

        if not report:

            st.success(
                "All completed deliveries have been invoiced."
            )

        else:

            df = pd.DataFrame(report)

            total_amount = df["amount_rupees"].sum()

            st.metric(
                "Total Amount Awaiting Invoice",
                f"₹{total_amount:,.2f}"
            )

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            # Generate Excel file in memory
            output = io.BytesIO()

            with pd.ExcelWriter(
                output,
                engine="openpyxl"
            ) as writer:

                df.to_excel(
                    writer,
                    index=False,
                    sheet_name="Uninvoiced Deliveries"
                )

            st.download_button(
                label="Download Excel Report",
                data=output.getvalue(),
                file_name="uninvoiced_deliveries.xlsx",
                mime=(
                    "application/vnd.openxmlformats-"
                    "officedocument.spreadsheetml.sheet"
                ),
                use_container_width=True
            )
    st.divider()
    show_business_reports(user)