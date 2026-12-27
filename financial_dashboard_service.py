import sqlite3
from datetime import date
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


def get_financial_dashboard_metrics(user_id):

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        vendor_id = validate_vendor_user(connection, user_id)

        today = date.today()
        today_text = today.isoformat()

        month_start = today.replace(day=1)

        if month_start.month == 12:
            next_month = date(
                month_start.year + 1, 1, 1
            )
        else:
            next_month = date(
                month_start.year,
                month_start.month + 1,
                1
            )

        # ====================================
        # 1. TODAY'S COLLECTIONS
        # ====================================

        collections = connection.execute(
            """
            SELECT COALESCE(SUM(amount_paise), 0)
            FROM PAYMENTS
            WHERE vendor_id = ?
              AND payment_date = ?
            """,
            (vendor_id, today_text)
        ).fetchone()[0]

        # ====================================
        # 2. MONTHLY WATER SALES
        # ====================================

        deliveries = connection.execute(
            """
            SELECT
                D.quantity_delivered,
                B.price_per_can
            FROM DELIVERIES D
            JOIN BOOKINGS B
              ON D.booking_id = B.booking_id
             AND D.vendor_id = B.vendor_id
            WHERE D.vendor_id = ?
              AND D.delivery_date >= ?
              AND D.delivery_date < ?
            """,
            (
                vendor_id,
                month_start.isoformat(),
                next_month.isoformat()
            )
        ).fetchall()

        monthly_sales_paise = sum(
            delivery["quantity_delivered"]
            * to_paise(delivery["price_per_can"])
            for delivery in deliveries
        )

        # ====================================
        # 3. OUTSTANDING PAYMENTS
        # ====================================

        outstanding = connection.execute(
            """
            SELECT
                COALESCE(
                    SUM(I.total_amount_paise), 0
                )
                -
                COALESCE((
                    SELECT SUM(
                        PA.allocated_amount_paise
                    )
                    FROM PAYMENT_ALLOCATIONS PA
                    WHERE PA.vendor_id = ?
                ), 0)
            FROM INVOICES I
            WHERE I.vendor_id = ?
            """,
            (vendor_id, vendor_id)
        ).fetchone()[0]

        # ====================================
        # 4. MONTHLY COMPLETED DELIVERIES
        # ====================================

        monthly_deliveries = connection.execute(
            """
            SELECT COUNT(*)
            FROM DELIVERIES
            WHERE vendor_id = ?
              AND delivery_date >= ?
              AND delivery_date < ?
            """,
            (vendor_id, month_start.isoformat(), next_month.isoformat())
        ).fetchone()[0]

        return {
            "todays_collections_paise": collections,
            "monthly_sales_paise": monthly_sales_paise,
            "outstanding_payments_paise": outstanding,
            "monthly_deliveries": monthly_deliveries
        }

    finally:
        connection.close()
