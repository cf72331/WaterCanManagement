import sqlite3
from database import DB_PATH


def create_billing_tables():

    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        connection.execute("BEGIN IMMEDIATE")

        # Vendor-specific customer references
        connection.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_customers_vendor_customer
            ON CUSTOMERS(vendor_id, customer_id)
        """)

        # Vendor-specific delivery references
        connection.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_deliveries_vendor_delivery
            ON DELIVERIES(vendor_id, delivery_id)
        """)

        # ====================================
        # INVOICES
        # ====================================

        connection.execute("""
            CREATE TABLE IF NOT EXISTS INVOICES (

                invoice_id INTEGER PRIMARY KEY AUTOINCREMENT,

                vendor_id INTEGER NOT NULL,

                customer_id INTEGER NOT NULL,

                invoice_type TEXT NOT NULL
                    CHECK(invoice_type IN (
                        'PER_DELIVERY',
                        'MONTHLY'
                    )),

                billing_month TEXT,

                invoice_date TEXT NOT NULL,

                total_amount_paise INTEGER NOT NULL DEFAULT 0
                    CHECK(total_amount_paise >= 0),

                status TEXT NOT NULL DEFAULT 'UNPAID'
                    CHECK(status IN (
                        'UNPAID',
                        'PARTIALLY_PAID',
                        'PAID'
                    )),

                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (vendor_id, customer_id)
                    REFERENCES CUSTOMERS(vendor_id, customer_id),

                CHECK (
                    (invoice_type = 'MONTHLY'
                     AND billing_month IS NOT NULL)
                    OR
                    (invoice_type = 'PER_DELIVERY'
                     AND billing_month IS NULL)
                )
            )
        """)

        connection.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_invoices_vendor_invoice
            ON INVOICES(vendor_id, invoice_id)
        """)

        # ====================================
        # INVOICE ITEMS
        # ====================================

        connection.execute("""
            CREATE TABLE IF NOT EXISTS INVOICE_ITEMS (

                item_id INTEGER PRIMARY KEY AUTOINCREMENT,

                vendor_id INTEGER NOT NULL,

                invoice_id INTEGER NOT NULL,

                delivery_id INTEGER NOT NULL UNIQUE,

                quantity INTEGER NOT NULL
                    CHECK(quantity > 0),

                unit_price_paise INTEGER NOT NULL
                    CHECK(unit_price_paise >= 0),

                line_total_paise INTEGER NOT NULL
                    CHECK(line_total_paise >= 0),

                FOREIGN KEY (vendor_id, invoice_id)
                    REFERENCES INVOICES(vendor_id, invoice_id),

                FOREIGN KEY (vendor_id, delivery_id)
                    REFERENCES DELIVERIES(vendor_id, delivery_id),

                CHECK (
                    line_total_paise = quantity * unit_price_paise
                )
            )
        """)

        # ====================================
        # PAYMENTS
        # ====================================

        connection.execute("""
            CREATE TABLE IF NOT EXISTS PAYMENTS (

                payment_id INTEGER PRIMARY KEY AUTOINCREMENT,

                vendor_id INTEGER NOT NULL,

                customer_id INTEGER NOT NULL,

                payment_date TEXT NOT NULL,

                amount_paise INTEGER NOT NULL
                    CHECK(amount_paise > 0),

                payment_method TEXT NOT NULL
                    CHECK(payment_method IN (
                        'CASH',
                        'UPI',
                        'BANK_TRANSFER'
                    )),

                reference_number TEXT,

                recorded_by INTEGER NOT NULL,

                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (vendor_id, customer_id)
                    REFERENCES CUSTOMERS(vendor_id, customer_id),

                FOREIGN KEY (recorded_by)
                    REFERENCES USERS(user_id)
            )
        """)

        connection.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_payments_vendor_payment
            ON PAYMENTS(vendor_id, payment_id)
        """)

        # ====================================
        # PAYMENT ALLOCATIONS
        # ====================================

        connection.execute("""
            CREATE TABLE IF NOT EXISTS PAYMENT_ALLOCATIONS (

                allocation_id INTEGER PRIMARY KEY AUTOINCREMENT,

                vendor_id INTEGER NOT NULL,

                payment_id INTEGER NOT NULL,

                invoice_id INTEGER NOT NULL,

                allocated_amount_paise INTEGER NOT NULL
                    CHECK(allocated_amount_paise > 0),

                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (vendor_id, payment_id)
                    REFERENCES PAYMENTS(vendor_id, payment_id),

                FOREIGN KEY (vendor_id, invoice_id)
                    REFERENCES INVOICES(vendor_id, invoice_id),

                UNIQUE(payment_id, invoice_id)
            )
        """)

        connection.commit()

        print("Billing tables created successfully!")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    create_billing_tables()