import sqlite3
from database import DB_PATH


def create_delivery_tables():

    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        # Support composite vendor-specific references
        connection.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_bookings_vendor_booking
            ON BOOKINGS(vendor_id, booking_id)
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS DELIVERIES (

                delivery_id INTEGER PRIMARY KEY AUTOINCREMENT,

                vendor_id INTEGER NOT NULL,

                booking_id INTEGER NOT NULL UNIQUE,

                customer_id INTEGER NOT NULL,

                quantity_delivered INTEGER NOT NULL
                    CHECK(quantity_delivered > 0),

                empty_cans_returned INTEGER NOT NULL DEFAULT 0
                    CHECK(empty_cans_returned >= 0),

                delivery_date TEXT NOT NULL,

                recorded_by INTEGER NOT NULL,

                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (vendor_id, booking_id)
                    REFERENCES BOOKINGS(vendor_id, booking_id),

                FOREIGN KEY (vendor_id, customer_id)
                    REFERENCES CUSTOMERS(vendor_id, customer_id),

                FOREIGN KEY (recorded_by)
                    REFERENCES USERS(user_id)
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS CAN_LEDGER (

                transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,

                vendor_id INTEGER NOT NULL,

                customer_id INTEGER NOT NULL,

                delivery_id INTEGER NOT NULL UNIQUE,

                cans_delivered INTEGER NOT NULL
                    CHECK(cans_delivered > 0),

                empty_cans_returned INTEGER NOT NULL DEFAULT 0
                    CHECK(empty_cans_returned >= 0),

                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (vendor_id, customer_id)
                    REFERENCES CUSTOMERS(vendor_id, customer_id),

                FOREIGN KEY (delivery_id)
                    REFERENCES DELIVERIES(delivery_id)
            )
        """)

        connection.commit()

        print("DELIVERIES and CAN_LEDGER tables created successfully!")

    finally:
        connection.close()


if __name__ == "__main__":
    create_delivery_tables()