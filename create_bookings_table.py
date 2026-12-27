import sqlite3
from database import DB_PATH


def create_bookings_table():

    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        # Ensure customer and vendor belong together
        connection.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_customers_vendor_customer
            ON CUSTOMERS(vendor_id, customer_id)
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS BOOKINGS (

                booking_id INTEGER PRIMARY KEY AUTOINCREMENT,

                vendor_id INTEGER NOT NULL,

                customer_id INTEGER NOT NULL,

                quantity INTEGER NOT NULL
                    CHECK(quantity > 0),

                price_per_can REAL NOT NULL
                    CHECK(price_per_can >= 0),

                total_amount REAL NOT NULL
                    CHECK(total_amount >= 0),

                delivery_date TEXT NOT NULL,

                status TEXT NOT NULL DEFAULT 'PENDING'
                    CHECK(status IN (
                        'PENDING',
                        'CONFIRMED',
                        'CANCELLED'
                    )),

                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (vendor_id)
                    REFERENCES VENDORS(vendor_id),

                FOREIGN KEY (vendor_id, customer_id)
                    REFERENCES CUSTOMERS(vendor_id, customer_id)
            )
        """)

        connection.commit()

        print("BOOKINGS table created successfully!")

    finally:
        connection.close()


if __name__ == "__main__":
    create_bookings_table()