import sqlite3

from database import DB_PATH
from invoice_service import generate_invoice, get_invoices


def test_monthly_invoice():

    connection = sqlite3.connect(DB_PATH)

    try:
        user = connection.execute(
            """
            SELECT user_id
            FROM USERS
            WHERE username = ?
              AND role = 'VENDOR_ADMIN'
              AND status = 'ACTIVE'
            """,
            ("aquafresh_admin",)
        ).fetchone()

        if not user:
            print("Vendor Admin not found.")
            return

        user_id = user[0]

        customer = connection.execute(
            """
            SELECT customer_id
            FROM CUSTOMERS
            WHERE vendor_id = (
                SELECT vendor_id
                FROM USERS
                WHERE user_id = ?
            )
            AND mobile_number = ?
            """,
            (user_id, "9876543210")
        ).fetchone()

        if not customer:
            print("Test customer not found.")
            return

        customer_id = customer[0]

    finally:
        connection.close()

    print("\n=== FIRST INVOICE GENERATION ===")

    success, message = generate_invoice(
        user_id=user_id,
        customer_id=customer_id,
        billing_month="2026-12"
    )

    print(success, message)

    print("\n=== DUPLICATE INVOICE TEST ===")

    success, message = generate_invoice(
        user_id=user_id,
        customer_id=customer_id,
        billing_month="2026-12"
    )

    print(success, message)

    print("\n=== INVOICE LIST ===")

    invoices = get_invoices(user_id)

    for invoice in invoices:
        print(invoice)


if __name__ == "__main__":
    test_monthly_invoice()