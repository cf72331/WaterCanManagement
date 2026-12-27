import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "watercan.db"


def initialize_database():
    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        connection.execute("""
            CREATE TABLE IF NOT EXISTS VENDORS (
                vendor_id INTEGER PRIMARY KEY AUTOINCREMENT,
                business_name TEXT NOT NULL,
                contact_number TEXT NOT NULL,
                email TEXT,
                address TEXT,
                status TEXT NOT NULL DEFAULT 'ACTIVE'
                    CHECK(status IN ('ACTIVE', 'INACTIVE')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS USERS (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                vendor_id INTEGER,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL
                    CHECK(role IN (
                        'SUPER_ADMIN',
                        'VENDOR_ADMIN',
                        'DELIVERY_STAFF'
                    )),
                status TEXT NOT NULL DEFAULT 'ACTIVE'
                    CHECK(status IN ('ACTIVE', 'INACTIVE')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (vendor_id)
                    REFERENCES VENDORS(vendor_id),

                CHECK (
                    (role = 'SUPER_ADMIN' AND vendor_id IS NULL)
                    OR
                    (role IN ('VENDOR_ADMIN', 'DELIVERY_STAFF')
                     AND vendor_id IS NOT NULL)
                )
            )
        """)

        connection.commit()
        print("Database initialized successfully!")

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()