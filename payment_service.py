import sqlite3
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from database import DB_PATH
from customer_service import validate_vendor_user


def convert_to_paise(amount):
    try:
        value = Decimal(str(amount))

        if not value.is_finite() or value <= 0:
            raise ValueError("Payment must be greater than zero.")

        paise = int(
            (value * 100).quantize(
                Decimal("1"),
                rounding=ROUND_HALF_UP
            )
        )

        if paise <= 0:
            raise ValueError("Payment is too small.")

        return paise

    except (InvalidOperation, TypeError):
        raise ValueError("Invalid payment amount.")


def record_payment(
    user_id,
    invoice_id,
    amount,
    payment_method,
    reference_number=""
):

    if payment_method not in (
        "CASH",
        "UPI",
        "BANK_TRANSFER"
    ):
        return False, "Invalid payment method."

    try:
        amount_paise = convert_to_paise(amount)
    except ValueError as error:
        return False, str(error)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("BEGIN IMMEDIATE")

        vendor_id = validate_vendor_user(connection, user_id)

        invoice = connection.execute(
            """
            SELECT
                invoice_id,
                customer_id,
                total_amount_paise,
                status
            FROM INVOICES
            WHERE invoice_id = ?
              AND vendor_id = ?
            """,
            (invoice_id, vendor_id)
        ).fetchone()

        if not invoice:
            connection.rollback()
            return False, "Invoice not found or unauthorized."

        paid_row = connection.execute(
            """
            SELECT COALESCE(
                SUM(allocated_amount_paise), 0
            ) AS total_paid
            FROM PAYMENT_ALLOCATIONS
            WHERE invoice_id = ?
              AND vendor_id = ?
            """,
            (invoice_id, vendor_id)
        ).fetchone()

        total_paid = paid_row["total_paid"]

        outstanding = (
            invoice["total_amount_paise"] - total_paid
        )

        if outstanding <= 0:
            connection.rollback()
            return False, "Invoice is already fully paid."

        if amount_paise > outstanding:
            connection.rollback()
            return False, (
                f"Payment exceeds outstanding balance. "
                f"Maximum allowed: ₹{outstanding / 100:.2f}"
            )

        cursor = connection.execute(
            """
            INSERT INTO PAYMENTS (
                vendor_id,
                customer_id,
                payment_date,
                amount_paise,
                payment_method,
                reference_number,
                recorded_by
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                vendor_id,
                invoice["customer_id"],
                date.today().isoformat(),
                amount_paise,
                payment_method,
                reference_number.strip(),
                user_id
            )
        )

        payment_id = cursor.lastrowid

        connection.execute(
            """
            INSERT INTO PAYMENT_ALLOCATIONS (
                vendor_id,
                payment_id,
                invoice_id,
                allocated_amount_paise
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                vendor_id,
                payment_id,
                invoice_id,
                amount_paise
            )
        )

        new_paid = total_paid + amount_paise

        if new_paid == invoice["total_amount_paise"]:
            new_status = "PAID"
        else:
            new_status = "PARTIALLY_PAID"

        connection.execute(
            """
            UPDATE INVOICES
            SET status = ?
            WHERE invoice_id = ?
              AND vendor_id = ?
            """,
            (
                new_status,
                invoice_id,
                vendor_id
            )
        )

        connection.commit()

        remaining = (
            invoice["total_amount_paise"] - new_paid
        )

        return True, (
            f"Payment recorded successfully! "
            f"Payment ID: {payment_id}. "
            f"Remaining: ₹{remaining / 100:.2f}"
        )

    except sqlite3.Error as error:
        connection.rollback()
        return False, f"Database error: {error}"

    finally:
        connection.close()


def get_invoice_balances(user_id):

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        vendor_id = validate_vendor_user(connection, user_id)

        rows = connection.execute(
            """
            SELECT
                I.invoice_id,
                C.customer_name,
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
                I.invoice_type,
                I.billing_month,
                I.total_amount_paise,
                I.status
            ORDER BY I.invoice_id DESC
            """,
            (vendor_id,)
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()