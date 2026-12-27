import sqlite3
from decimal import Decimal, InvalidOperation

from database import DB_PATH


def validate_vendor_user(connection, user_id):
    """Resolve vendor from the authenticated user's database record."""

    user = connection.execute(
        """
        SELECT U.vendor_id
        FROM USERS U
        JOIN VENDORS V ON U.vendor_id = V.vendor_id
        WHERE U.user_id = ?
          AND U.role = 'VENDOR_ADMIN'
          AND U.status = 'ACTIVE'
          AND V.status = 'ACTIVE'
        """,
        (user_id,)
    ).fetchone()

    if not user:
        raise PermissionError("Unauthorized vendor access.")

    return user[0]


def register_customer(
    user_id,
    customer_name,
    mobile_number,
    address,
    billing_type,
    price_per_can,
    opening_can_balance,
    security_deposit
):
    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        vendor_id = validate_vendor_user(connection, user_id)

        customer_name = customer_name.strip()
        mobile_number = mobile_number.strip()

        if not customer_name:
            return False, "Customer name is required."

        if not mobile_number.isdigit() or len(mobile_number) != 10:
            return False, "Enter a valid 10-digit mobile number."

        if billing_type not in ("PER_DELIVERY", "MONTHLY"):
            return False, "Invalid billing type."

        try:
            price = Decimal(str(price_per_can))
            deposit = Decimal(str(security_deposit))
        except (InvalidOperation, ValueError):
            return False, "Invalid price or deposit amount."

        if not price.is_finite() or not deposit.is_finite():
            return False, "Amounts must be finite."

        if price < 0 or deposit < 0:
            return False, "Amounts cannot be negative."

        if (
            not isinstance(opening_can_balance, int)
            or isinstance(opening_can_balance, bool)
            or opening_can_balance < 0
        ):
            return False, "Invalid opening can balance."

        connection.execute(
            """
            INSERT INTO CUSTOMERS (
                vendor_id,
                customer_name,
                mobile_number,
                address,
                billing_type,
                price_per_can,
                opening_can_balance,
                security_deposit
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                vendor_id,
                customer_name,
                mobile_number,
                address.strip(),
                billing_type,
                float(price),
                opening_can_balance,
                float(deposit)
            )
        )

        connection.commit()

        return True, "Customer registered successfully!"

    except sqlite3.IntegrityError:
        connection.rollback()
        return False, "Customer mobile number already exists for this vendor."

    finally:
        connection.close()


def get_customers(user_id):
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        vendor_id = validate_vendor_user(connection, user_id)

        customers = connection.execute(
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
            ORDER BY customer_id DESC
            """,
            (vendor_id,)
        ).fetchall()

        return [dict(customer) for customer in customers]

    finally:
        connection.close()