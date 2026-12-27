import sqlite3
from datetime import date

from database import DB_PATH
from customer_service import validate_vendor_user


def get_dashboard_metrics(user_id):
    """
    Return dashboard metrics for the authenticated vendor.

    All queries are restricted to the user's vendor.
    """

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        vendor_id = validate_vendor_user(connection, user_id)

        today = date.today().isoformat()

        # 1. Total active customers
        total_customers = connection.execute(
            """
            SELECT COUNT(*)
            FROM CUSTOMERS
            WHERE vendor_id = ?
              AND status = 'ACTIVE'
            """,
            (vendor_id,)
        ).fetchone()[0]

        # 2. Today's bookings
        todays_bookings = connection.execute(
            """
            SELECT COUNT(*)
            FROM BOOKINGS
            WHERE vendor_id = ?
              AND delivery_date = ?
              AND status != 'CANCELLED'
            """,
            (vendor_id, today)
        ).fetchone()[0]

        # 3. Confirmed bookings awaiting delivery
        pending_deliveries = connection.execute(
            """
            SELECT COUNT(*)
            FROM BOOKINGS B
            WHERE B.vendor_id = ?
              AND B.status = 'CONFIRMED'
              AND NOT EXISTS (
                  SELECT 1
                  FROM DELIVERIES D
                  WHERE D.booking_id = B.booking_id
                    AND D.vendor_id = B.vendor_id
              )
            """,
            (vendor_id,)
        ).fetchone()[0]

        # 4. Outstanding cans
        outstanding_cans = connection.execute(
            """
            SELECT
                COALESCE(
                    SUM(C.opening_can_balance), 0
                )
                +
                COALESCE((
                    SELECT SUM(
                        L.cans_delivered -
                        L.empty_cans_returned
                    )
                    FROM CAN_LEDGER L
                    WHERE L.vendor_id = ?
                ), 0)
            FROM CUSTOMERS C
            WHERE C.vendor_id = ?
            """,
            (vendor_id, vendor_id)
        ).fetchone()[0]

        return {
            "total_customers": total_customers,
            "todays_bookings": todays_bookings,
            "pending_deliveries": pending_deliveries,
            "outstanding_cans": outstanding_cans
        }

    finally:
        connection.close()