import sqlite3

from database import DB_PATH
from payment_service import record_payment, get_invoice_balances


def test_final_payment():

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

    finally:
        connection.close()

    print("\n=== FINAL PAYMENT: Rs.30 ===")

    success, message = record_payment(
        user_id=user_id,
        invoice_id=1,
        amount=30,
        payment_method="UPI",
        reference_number="TEST-UPI-002"
    )

    print(success, message)

    print("\n=== VERIFY FULL PAYMENT ===")

    balances = get_invoice_balances(user_id)

    for balance in balances:
        print(balance)

    print("\n=== OVERPAYMENT PREVENTION TEST ===")

    success, message = record_payment(
        user_id=user_id,
        invoice_id=1,
        amount=10,
        payment_method="CASH",
        reference_number="TEST-EXTRA-001"
    )

    print(success, message)


if __name__ == "__main__":
    test_final_payment()