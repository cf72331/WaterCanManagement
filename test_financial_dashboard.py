import sqlite3

from database import DB_PATH
from financial_dashboard_service import (
    get_financial_dashboard_metrics
)


def test_financial_dashboard():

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

    metrics = get_financial_dashboard_metrics(user_id)

    print("\n=== FINANCIAL DASHBOARD ===")

    for key, value in metrics.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    test_financial_dashboard()