import sqlite3
from database import DB_PATH


def create_customers_table():

    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        connection.execute("""
            CREATE TABLE IF NOT EXISTS CUSTOMERS (

                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,

                vendor_id INTEGER NOT NULL,

                customer_name TEXT NOT NULL,

                mobile_number TEXT NOT NULL,

                address TEXT,

                billing_type TEXT NOT NULL
                    CHECK (
                        billing_type IN ('PER_DELIVERY', 'MONTHLY')
                    ),

                price_per_can REAL NOT NULL DEFAULT 0
                    CHECK (price_per_can >= 0),

                opening_can_balance INTEGER NOT NULL DEFAULT 0
                    CHECK (opening_can_balance >= 0),

                security_deposit REAL NOT NULL DEFAULT 0
                    CHECK (security_deposit >= 0),

                status TEXT NOT NULL DEFAULT 'ACTIVE'
                    CHECK (status IN ('ACTIVE', 'INACTIVE')),

                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (vendor_id)
                    REFERENCES VENDORS(vendor_id),

                UNIQUE(vendor_id, mobile_number)
            )
        """)

        connection.commit()

        print("CUSTOMERS table created successfully!")

    finally:
        connection.close()


if __name__ == "__main__":
    create_customers_table()