import sqlite3

from database import DB_PATH
from reports_service import get_uninvoiced_deliveries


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

    report = get_uninvoiced_deliveries(user_id)

    print("\n=== UNINVOICED DELIVERIES ===")

    if not report:
        print("No uninvoiced deliveries found.")

    else:
        for row in report:
            print(row)


if __name__ == "__main__":
    test_reports()
