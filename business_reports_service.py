import sqlite3

from database import DB_PATH
from customer_service import validate_vendor_user


def execute_vendor_report(user_id, query):

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        vendor_id = validate_vendor_user(
            connection,
            user_id
        )

        rows = connection.execute(
            query,
            (vendor_id,)
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def get_customer_report(user_id):

    return execute_vendor_report(
        user_id,
        """
        SELECT
            customer_id,
            customer_name,
            mobile_number,
            address,
            billing_type,
            price_per_can,
            opening_can_balance,
            security_deposit,
            status,
            created_at
        FROM CUSTOMERS
        WHERE vendor_id = ?
        ORDER BY customer_name
        """
    )


def get_booking_report(user_id):

    return execute_vendor_report(
        user_id,
        """
        SELECT
            B.booking_id,
            C.customer_name,
            C.mobile_number,
            B.quantity,
            B.price_per_can,
            B.total_amount,
            B.delivery_date,
            B.status,
            B.created_at
        FROM BOOKINGS B
        JOIN CUSTOMERS C
          ON B.customer_id = C.customer_id
         AND B.vendor_id = C.vendor_id
        WHERE B.vendor_id = ?
        ORDER BY B.booking_id DESC
        """
    )


def get_delivery_report(user_id):

    return execute_vendor_report(
        user_id,
        """
        SELECT
            D.delivery_id,
            D.booking_id,
            C.customer_name,
            C.mobile_number,
            D.quantity_delivered,
            D.empty_cans_returned,
            D.delivery_date,
            D.created_at
        FROM DELIVERIES D
        JOIN CUSTOMERS C
          ON D.customer_id = C.customer_id
         AND D.vendor_id = C.vendor_id
        WHERE D.vendor_id = ?
        ORDER BY D.delivery_id DESC
        """
    )


def get_payment_report(user_id):

    return execute_vendor_report(
        user_id,
        """
        SELECT
            P.payment_id,
            C.customer_name,
            C.mobile_number,
            P.payment_date,
            P.amount_paise,
            P.payment_method,
            P.reference_number,
            P.created_at
        FROM PAYMENTS P
        JOIN CUSTOMERS C
          ON P.customer_id = C.customer_id
         AND P.vendor_id = C.vendor_id
        WHERE P.vendor_id = ?
        ORDER BY P.payment_id DESC
        """
    )


def get_outstanding_report(user_id):

    return execute_vendor_report(
        user_id,
        """
        SELECT
            I.invoice_id,
            C.customer_name,
            C.mobile_number,
            I.invoice_type,
            I.billing_month,
            I.total_amount_paise,
            COALESCE(
                SUM(PA.allocated_amount_paise), 0
            ) AS paid_paise,
            I.total_amount_paise -
            COALESCE(
                SUM(PA.allocated_amount_paise), 0
            ) AS outstanding_paise,
            I.status
        FROM INVOICES I
        JOIN CUSTOMERS C
          ON I.customer_id = C.customer_id
         AND I.vendor_id = C.vendor_id
        LEFT JOIN PAYMENT_ALLOCATIONS PA
          ON I.invoice_id = PA.invoice_id
         AND I.vendor_id = PA.vendor_id
        WHERE I.vendor_id = ?
        GROUP BY
            I.invoice_id,
            C.customer_name,
            C.mobile_number,
            I.invoice_type,
            I.billing_month,
            I.total_amount_paise,
            I.status
        ORDER BY I.invoice_id DESC
        """
    )