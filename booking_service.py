import sqlite3
from datetime import date
from decimal import Decimal, InvalidOperation

from database import DB_PATH
from customer_service import validate_vendor_user


def create_booking(user_id, customer_id, quantity, delivery_date):

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        vendor_id = validate_vendor_user(connection, user_id)

        # Validate quantity
        if (
            not isinstance(quantity, int)
            or isinstance(quantity, bool)
            or quantity <= 0
        ):
            return False, "Quantity must be greater than zero."

        # Validate delivery date
        try:
            requested_date = date.fromisoformat(str(delivery_date))
        except ValueError:
            return False, "Invalid delivery date."

        if requested_date < date.today():
            return False, "Delivery date cannot be in the past."

        # Retrieve customer only within current vendor
        customer = connection.execute(
            """
            SELECT customer_id, customer_name, price_per_can
            FROM CUSTOMERS
            WHERE customer_id = ?
              AND vendor_id = ?
              AND status = 'ACTIVE'
            """,
            (customer_id, vendor_id)
        ).fetchone()

        if not customer:
            return False, "Customer not found or unauthorized."

        try:
            price = Decimal(str(customer["price_per_can"]))
        except InvalidOperation:
            return False, "Invalid customer price."

        if not price.is_finite() or price < 0:
            return False, "Invalid customer price."

        total = price * quantity

        connection.execute(
            """
            INSERT INTO BOOKINGS (
                vendor_id,
                customer_id,
                quantity,
                price_per_can,
                total_amount,
                delivery_date,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, 'PENDING')
            """,
            (
                vendor_id,
                customer_id,
                quantity,
                float(price),
                float(total),
                requested_date.isoformat()
            )
        )

        connection.commit()

        return True, "Booking created successfully!"

    except sqlite3.Error as error:
        connection.rollback()
        return False, f"Database error: {error}"

    finally:
        connection.close()


def get_bookings(user_id):

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        vendor_id = validate_vendor_user(connection, user_id)

        bookings = connection.execute(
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
            """,
            (vendor_id,)
        ).fetchall()

        return [dict(booking) for booking in bookings]

    finally:
        connection.close()