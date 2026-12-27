import sqlite3
import bcrypt
import getpass

from database import DB_PATH


def create_super_admin():
    print("\n=== Water Can Management: Super Admin Setup ===\n")

    username = input("Enter Super Admin username: ").strip()

    if not username:
        print("Username cannot be empty.")
        return

    password = getpass.getpass("Enter password: ")
    confirm_password = getpass.getpass("Confirm password: ")

    if password != confirm_password:
        print("Passwords do not match.")
        return

    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        return

    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    connection = sqlite3.connect(DB_PATH)

    try:
        existing = connection.execute(
            "SELECT user_id FROM USERS WHERE username = ?",
            (username,)
        ).fetchone()

        if existing:
            print("Username already exists.")
            return

        connection.execute(
            """
            INSERT INTO USERS
            (vendor_id, username, password_hash, role, status)
            VALUES (NULL, ?, ?, 'SUPER_ADMIN', 'ACTIVE')
            """,
            (username, password_hash)
        )

        connection.commit()

        print("\nSuper Admin account created successfully!")

    finally:
        connection.close()


if __name__ == "__main__":
    create_super_admin()