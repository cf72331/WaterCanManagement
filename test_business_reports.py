import sqlite3

from database import DB_PATH

from business_reports_service import (
    get_customer_report,
    get_booking_report,
    get_delivery_report,
    get_payment_report,
    get_outstanding_report
)


def test_reports():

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

    reports = {
        "Customers": get_customer_report,
        "Bookings": get_booking_report,
        "Deliveries": get_delivery_report,
        "Payments": get_payment_report,
        "Outstanding": get_outstanding_report
    }

    print("\n=== BUSINESS REPORT TEST ===")

    for name, function in reports.items():

        records = function(user_id)

        print(f"{name}: {len(records)} records")


if __name__ == "__main__":
    test_reports()