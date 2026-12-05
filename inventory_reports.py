import sqlite3


def get_inventory_reports():

    connection = sqlite3.connect("inventory.db")
    cursor = connection.cursor()

    try:

        # آمار کلی کالاها و موجودی
        cursor.execute("""
            SELECT
                COUNT(*),
                COALESCE(SUM(quantity), 0),
                COALESCE(SUM(quantity * purchase_price), 0),
                COALESCE(SUM(quantity * sale_price), 0)
            FROM products
        """)

        product_count, total_quantity, purchase_value, sale_value = (
            cursor.fetchone()
        )

        # مجموع ورود و خروج کالا
        cursor.execute("""
            SELECT
                COALESCE(SUM(
                    CASE
                        WHEN movement_type = 'IN'
                        THEN quantity
                        ELSE 0
                    END
                ), 0),

                COALESCE(SUM(
                    CASE
                        WHEN movement_type = 'OUT'
                        THEN quantity
                        ELSE 0
                    END
                ), 0)

            FROM stock_movements
        """)

        total_in, total_out = cursor.fetchone()

        # گزارش موجودی تک تک کالاها
        cursor.execute("""
            SELECT
                name,
                quantity,
                purchase_price,
                sale_price,
                quantity * purchase_price,
                quantity * sale_price
            FROM products
            ORDER BY name
        """)

        product_details = cursor.fetchall()

        return {
            "product_count": product_count,
            "total_quantity": total_quantity,
            "purchase_value": purchase_value,
            "sale_value": sale_value,
            "total_in": total_in,
            "total_out": total_out,
            "product_details": product_details
        }

    finally:
        connection.close()