import sqlite3
import bcrypt

from database import DB_PATH


def register_vendor(
    business_name,
    contact_number,
    email,
    address,
    admin_username,
    admin_password
):
    business_name = business_name.strip()
    contact_number = contact_number.strip()
    admin_username = admin_username.strip()

    if not business_name or not contact_number or not admin_username:
        return False, "Required fields cannot be empty."

    if len(admin_password) < 12:
        return False, "Admin password must contain at least 12 characters."

    password_hash = bcrypt.hashpw(
        admin_password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        # Start transaction
        connection.execute("BEGIN")

        # Check username
        existing = connection.execute(
            "SELECT user_id FROM USERS WHERE username = ?",
            (admin_username,)
        ).fetchone()

        if existing:
            connection.rollback()
            return False, "Username already exists."

        # Create vendor
        cursor = connection.execute(
            """
            INSERT INTO VENDORS
            (business_name, contact_number, email, address, status)
            VALUES (?, ?, ?, ?, 'ACTIVE')
            """,
            (
                business_name,
                contact_number,
                email,
                address
            )
        )

        vendor_id = cursor.lastrowid

        # Create vendor admin
        connection.execute(
            """
            INSERT INTO USERS
            (vendor_id, username, password_hash, role, status)
            VALUES (?, ?, ?, 'VENDOR_ADMIN', 'ACTIVE')
            """,
            (
                vendor_id,
                admin_username,
                password_hash
            )
        )

        connection.commit()

        return True, f"Vendor registered successfully! Vendor ID: {vendor_id}"

    except sqlite3.Error as error:
        connection.rollback()
        return False, f"Database error: {error}"

    finally:
        connection.close()


def get_vendors():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        vendors = connection.execute(
            """
            SELECT vendor_id, business_name, contact_number,
                   email, address, status, created_at
            FROM VENDORS
            ORDER BY vendor_id DESC
            """
        ).fetchall()

        return [dict(vendor) for vendor in vendors]

    finally:
        connection.close()