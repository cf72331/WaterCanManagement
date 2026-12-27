import sqlite3
from datetime import date

from database import DB_PATH
from customer_service import validate_vendor_user


def record_delivery(
    user_id,
    booking_id,
    empty_cans_returned,
    delivery_date
):
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("BEGIN IMMEDIATE")

        vendor_id = validate_vendor_user(connection, user_id)

        # Validate empty-can returns
        if (
            not isinstance(empty_cans_returned, int)
            or isinstance(empty_cans_returned, bool)
            or empty_cans_returned < 0
        ):
            connection.rollback()
            return False, "Invalid empty-can return quantity."

        # Validate delivery date
        try:
            actual_date = date.fromisoformat(str(delivery_date))
        except ValueError:
            connection.rollback()
            return False, "Invalid delivery date."

        if actual_date > date.today():
            connection.rollback()
            return False, "Delivery date cannot be in the future."

        # Get confirmed booking for current vendor
        booking = connection.execute(
            """
            SELECT
                B.booking_id,
                B.customer_id,
                B.quantity,
                B.status
            FROM BOOKINGS B
            JOIN CUSTOMERS C
              ON B.customer_id = C.customer_id
             AND B.vendor_id = C.vendor_id
            WHERE B.booking_id = ?
              AND B.vendor_id = ?
              AND B.status = 'CONFIRMED'
              AND C.status = 'ACTIVE'
            """,
            (booking_id, vendor_id)
        ).fetchone()

        if not booking:
            connection.rollback()
            return False, "Confirmed booking not found or unauthorized."

        # Prevent duplicate deliveries
        existing = connection.execute(
            """
            SELECT delivery_id
            FROM DELIVERIES
            WHERE booking_id = ?
            """,
            (booking_id,)
        ).fetchone()

        if existing:
            connection.rollback()
            return False, "Delivery already recorded for this booking."

        # Record delivery
        cursor = connection.execute(
            """
            INSERT INTO DELIVERIES (
                vendor_id,
                booking_id,
                customer_id,
                quantity_delivered,
                empty_cans_returned,
                delivery_date,
                recorded_by
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                vendor_id,
                booking_id,
                booking["customer_id"],
                booking["quantity"],
                empty_cans_returned,
                actual_date.isoformat(),
                user_id
            )
        )

        delivery_id = cursor.lastrowid

        # Record can movement
        connection.execute(
            """
            INSERT INTO CAN_LEDGER (
                vendor_id,
                customer_id,
                delivery_id,
                cans_delivered,
                empty_cans_returned
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                vendor_id,
                booking["customer_id"],
                delivery_id,
                booking["quantity"],
                empty_cans_returned
            )
        )

        connection.commit()

        return True, (
            f"Delivery recorded successfully! "
            f"Delivery ID: {delivery_id}"
        )

    except sqlite3.Error as error:
        connection.rollback()
        return False, f"Database error: {error}"

    finally:
        connection.close()


def get_deliveries(user_id):

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        vendor_id = validate_vendor_user(connection, user_id)

        deliveries = connection.execute(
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
            """,
            (vendor_id,)
        ).fetchall()

        return [dict(row) for row in deliveries]

    finally:
        connection.close()


def get_customer_can_balances(user_id):

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        vendor_id = validate_vendor_user(connection, user_id)

        balances = connection.execute(
            """
            SELECT
                C.customer_id,
                C.customer_name,
                C.mobile_number,
                C.opening_can_balance,
                COALESCE(SUM(L.cans_delivered), 0)
                    AS total_delivered,
                COALESCE(SUM(L.empty_cans_returned), 0)
                    AS total_returned,
                C.opening_can_balance
                    + COALESCE(SUM(L.cans_delivered), 0)
                    - COALESCE(SUM(L.empty_cans_returned), 0)
                    AS outstanding_cans
            FROM CUSTOMERS C
            LEFT JOIN CAN_LEDGER L
              ON C.customer_id = L.customer_id
             AND C.vendor_id = L.vendor_id
            WHERE C.vendor_id = ?
            GROUP BY
                C.customer_id,
                C.customer_name,
                C.mobile_number,
                C.opening_can_balance
            ORDER BY C.customer_name
            """,
            (vendor_id,)
        ).fetchall()

        return [dict(row) for row in balances]

    finally:
        connection.close()