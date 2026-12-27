import sqlite3

from database import DB_PATH
from customer_service import validate_vendor_user


def update_booking_status(user_id, booking_id, new_status):
    """
    Update booking status and record an audit entry.

    Allowed transitions:
    PENDING -> CONFIRMED
    PENDING -> CANCELLED
    CONFIRMED -> CANCELLED
    """

    allowed_transitions = {
        "PENDING": {"CONFIRMED", "CANCELLED"},
        "CONFIRMED": {"CANCELLED"},
        "CANCELLED": set()
    }

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        # Begin write transaction before checking current status.
        connection.execute("BEGIN IMMEDIATE")

        # Resolve vendor from the logged-in user.
        vendor_id = validate_vendor_user(connection, user_id)

        booking = connection.execute(
            """
            SELECT booking_id, status
            FROM BOOKINGS
            WHERE booking_id = ?
              AND vendor_id = ?
            """,
            (booking_id, vendor_id)
        ).fetchone()

        if not booking:
            connection.rollback()
            return False, "Booking not found or unauthorized."

        old_status = booking["status"]

        if new_status not in allowed_transitions.get(old_status, set()):
            connection.rollback()
            return False, (
                f"Invalid status change: {old_status} -> {new_status}"
            )

        connection.execute(
            """
            UPDATE BOOKINGS
            SET status = ?
            WHERE booking_id = ?
              AND vendor_id = ?
              AND status = ?
            """,
            (new_status, booking_id, vendor_id, old_status)
        )

        connection.execute(
            """
            INSERT INTO BOOKING_STATUS_HISTORY (
                booking_id,
                vendor_id,
                old_status,
                new_status,
                changed_by
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                booking_id,
                vendor_id,
                old_status,
                new_status,
                user_id
            )
        )

        connection.commit()

        return True, (
            f"Booking #{booking_id} updated: "
            f"{old_status} -> {new_status}"
        )

    except sqlite3.Error as error:
        connection.rollback()
        return False, f"Database error: {error}"

    finally:
        connection.close()