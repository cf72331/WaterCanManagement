import sqlite3
import bcrypt

from database import DB_PATH


def authenticate_user(username, password):
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        user = connection.execute(
            """
            SELECT user_id, vendor_id, username,
                   password_hash, role, status
            FROM USERS
            WHERE username = ?
            """,
            (username.strip(),)
        ).fetchone()

        if user is None:
            return None

        if user["status"] != "ACTIVE":
            return None

        if not bcrypt.checkpw(
            password.encode("utf-8"),
            user["password_hash"].encode("utf-8")
        ):
            return None

        return {
            "user_id": user["user_id"],
            "vendor_id": user["vendor_id"],
            "username": user["username"],
            "role": user["role"]
        }

    finally:
        connection.close()