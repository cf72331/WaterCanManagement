import sqlite3
from decimal import Decimal, ROUND_HALF_UP

from database import DB_PATH
from customer_service import validate_vendor_user


def to_paise(amount):
    value = Decimal(str(amount))

    if not value.is_finite() or value < 0:
        raise ValueError("Invalid monetary amount.")

    return int(
        (value * 100).quantize(
            Decimal("1"),
            rounding=ROUND_HALF_UP
        )
    )


def get_uninvoiced_deliveries(user_id):

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        vendor_id = validate_vendor_user(connection, user_id)

        rows = connection.execute(
            """
            SELECT
                D.delivery_id,
                C.customer_name,
                C.mobile_number,
                D.delivery_date,
                D.quantity_delivered,
                B.price_per_can,
                C.billing_type
            FROM DELIVERIES D
            JOIN CUSTOMERS C
              ON D.customer_id = C.customer_id
             AND D.vendor_id = C.vendor_id
            JOIN BOOKINGS B
              ON D.booking_id = B.booking_id
             AND D.vendor_id = B.vendor_id
            WHERE D.vendor_id = ?
              AND NOT EXISTS (
                  SELECT 1
                  FROM INVOICE_ITEMS I
                  WHERE I.delivery_id = D.delivery_id
              )
            ORDER BY D.delivery_date DESC, D.delivery_id DESC
            """,
            (vendor_id,)
        ).fetchall()

        report = []

        for row in rows:

            quantity = row["quantity_delivered"]

            price_paise = to_paise(
                row["price_per_can"]
            )

            amount_paise = quantity * price_paise

            report.append({
                "delivery_id": row["delivery_id"],
                "customer_name": row["customer_name"],
                "mobile_number": row["mobile_number"],
                "delivery_date": row["delivery_date"],
                "quantity": quantity,
                "price_per_can_rupees": price_paise / 100,
                "amount_rupees": amount_paise / 100,
                "billing_type": row["billing_type"]
            })

        return report

    finally:
        connection.close()
        