import sqlite3
from database import DB_PATH


def create_booking_audit_table():

    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        connection.execute("""
            CREATE TABLE IF NOT EXISTS BOOKING_STATUS_HISTORY (

                history_id INTEGER PRIMARY KEY AUTOINCREMENT,

                booking_id INTEGER NOT NULL,

                vendor_id INTEGER NOT NULL,

                old_status TEXT NOT NULL,

                new_status TEXT NOT NULL,

                changed_by INTEGER NOT NULL,

                changed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (booking_id)
                    REFERENCES BOOKINGS(booking_id),

                FOREIGN KEY (vendor_id)
                    REFERENCES VENDORS(vendor_id),

                FOREIGN KEY (changed_by)
                    REFERENCES USERS(user_id)
            )
        """)

        connection.commit()

        print("Booking audit table created successfully!")

    finally:
        connection.close()


if __name__ == "__main__":
    create_booking_audit_table()