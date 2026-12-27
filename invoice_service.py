import sqlite3
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from database import DB_PATH
from customer_service import validate_vendor_user


def rupees_to_paise(value):
    amount = Decimal(str(value))

    if not amount.is_finite() or amount < 0:
        raise ValueError("Invalid monetary amount.")

    return int(
        (amount * 100).quantize(
            Decimal("1"),
            rounding=ROUND_HALF_UP
        )
    )


def generate_invoice(user_id, customer_id, billing_month=None):

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("BEGIN IMMEDIATE")

        vendor_id = validate_vendor_user(connection, user_id)

        customer = connection.execute(
            """
            SELECT customer_id, billing_type, status
            FROM CUSTOMERS
            WHERE customer_id = ?
              AND vendor_id = ?
            """,
            (customer_id, vendor_id)
        ).fetchone()

        if not customer or customer["status"] != "ACTIVE":
            connection.rollback()
            return False, "Customer not found or inactive."

        billing_type = customer["billing_type"]

        if billing_type == "MONTHLY":

            if not billing_month:
                connection.rollback()
                return False, "Billing month is required."

            try:
                month_start = date.fromisoformat(
                    billing_month + "-01"
                )
            except ValueError:
                connection.rollback()
                return False, "Invalid billing month."

            next_month = (
                date(month_start.year + 1, 1, 1)
                if month_start.month == 12
                else date(
                    month_start.year,
                    month_start.month + 1,
                    1
                )
            )

            deliveries = connection.execute(
                """
                SELECT
                    D.delivery_id,
                    D.quantity_delivered,
                    B.price_per_can
                FROM DELIVERIES D
                JOIN BOOKINGS B
                  ON D.booking_id = B.booking_id
                 AND D.vendor_id = B.vendor_id
                WHERE D.vendor_id = ?
                  AND D.customer_id = ?
                  AND D.delivery_date >= ?
                  AND D.delivery_date < ?
                  AND NOT EXISTS (
                      SELECT 1
                      FROM INVOICE_ITEMS I
                      WHERE I.delivery_id = D.delivery_id
                  )
                ORDER BY D.delivery_id
                """,
                (
                    vendor_id,
                    customer_id,
                    month_start.isoformat(),
                    next_month.isoformat()
                )
            ).fetchall()

        elif billing_type == "PER_DELIVERY":

            deliveries = connection.execute(
                """
                SELECT
                    D.delivery_id,
                    D.quantity_delivered,
                    B.price_per_can
                FROM DELIVERIES D
                JOIN BOOKINGS B
                  ON D.booking_id = B.booking_id
                 AND D.vendor_id = B.vendor_id
                WHERE D.vendor_id = ?
                  AND D.customer_id = ?
                  AND NOT EXISTS (
                      SELECT 1
                      FROM INVOICE_ITEMS I
                      WHERE I.delivery_id = D.delivery_id
                  )
                ORDER BY D.delivery_id
                LIMIT 1
                """,
                (vendor_id, customer_id)
            ).fetchall()

        else:
            connection.rollback()
            return False, "Unsupported billing type."

        if not deliveries:
            connection.rollback()
            return False, "No uninvoiced deliveries found."

        invoice_items = []
        total_paise = 0

        for delivery in deliveries:

            quantity = delivery["quantity_delivered"]

            unit_price_paise = rupees_to_paise(
                delivery["price_per_can"]
            )

            line_total_paise = quantity * unit_price_paise

            total_paise += line_total_paise

            invoice_items.append(
                (
                    delivery["delivery_id"],
                    quantity,
                    unit_price_paise,
                    line_total_paise
                )
            )

        cursor = connection.execute(
            """
            INSERT INTO INVOICES (
                vendor_id,
                customer_id,
                invoice_type,
                billing_month,
                invoice_date,
                total_amount_paise,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, 'UNPAID')
            """,
            (
                vendor_id,
                customer_id,
                billing_type,
                billing_month if billing_type == "MONTHLY" else None,
                date.today().isoformat(),
                total_paise
            )
        )

        invoice_id = cursor.lastrowid

        for (
            delivery_id,
            quantity,
            unit_price_paise,
            line_total_paise
        ) in invoice_items:

            connection.execute(
                """
                INSERT INTO INVOICE_ITEMS (
                    vendor_id,
                    invoice_id,
                    delivery_id,
                    quantity,
                    unit_price_paise,
                    line_total_paise
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    vendor_id,
                    invoice_id,
                    delivery_id,
                    quantity,
                    unit_price_paise,
                    line_total_paise
                )
            )

        connection.commit()

        return True, (
            f"Invoice #{invoice_id} generated successfully! "
            f"Amount: ₹{total_paise / 100:.2f}"
        )

    except (sqlite3.Error, ValueError) as error:
        connection.rollback()
        return False, f"Invoice generation failed: {error}"

    finally:
        connection.close()


def get_invoices(user_id):

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        vendor_id = validate_vendor_user(connection, user_id)

        invoices = connection.execute(
            """
            SELECT
                I.invoice_id,
                C.customer_name,
                I.invoice_type,
                I.billing_month,
                I.invoice_date,
                I.total_amount_paise,
                I.status
            FROM INVOICES I
            JOIN CUSTOMERS C
              ON I.customer_id = C.customer_id
             AND I.vendor_id = C.vendor_id
            WHERE I.vendor_id = ?
            ORDER BY I.invoice_id DESC
            """,
            (vendor_id,)
        ).fetchall()

        return [dict(row) for row in invoices]

    finally:
        connection.close()