import sqlite3

from database import DB_PATH
from dashboard_service import get_dashboard_metrics


def test_dashboard():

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

    metrics = get_dashboard_metrics(user_id)

    print("\n=== WATER CAN DASHBOARD ===")

    for key, value in metrics.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    test_dashboard()