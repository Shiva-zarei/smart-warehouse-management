import sqlite3


def get_smart_analysis():

    connection = sqlite3.connect("inventory.db")
    cursor = connection.cursor()

    try:

        # 1. کالاهای کم موجودی
        cursor.execute("""
            SELECT name, quantity, min_quantity
            FROM products
            WHERE quantity <= min_quantity
            ORDER BY quantity ASC
        """)

        low_stock = cursor.fetchall()

        # 2. کالاهای پرفروش
        cursor.execute("""
            SELECT
                products.name,
                SUM(sale_items.quantity) AS total_sold
            FROM sale_items
            JOIN products
                ON products.id = sale_items.product_id
            GROUP BY products.id
            ORDER BY total_sold DESC
            LIMIT 5
        """)

        top_products = cursor.fetchall()

        # 3. کالاهای بدون فروش
        cursor.execute("""
            SELECT products.name
            FROM products
            LEFT JOIN sale_items
                ON products.id = sale_items.product_id
            WHERE sale_items.id IS NULL
        """)

        unsold_products = cursor.fetchall()

        # 4. پیشنهاد سفارش مجدد
        reorder_suggestions = []

        for name, quantity, min_quantity in low_stock:

            suggested_quantity = max(
                (min_quantity * 2) - quantity,
                0
            )

            reorder_suggestions.append(
                (name, quantity, suggested_quantity)
            )

        return {
            "low_stock": low_stock,
            "top_products": top_products,
            "unsold_products": unsold_products,
            "reorder_suggestions": reorder_suggestions
        }

    finally:
        connection.close()
def get_inventory_status():

    connection = sqlite3.connect("inventory.db")
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT
                SUM(CASE WHEN quantity = 0 THEN 1 ELSE 0 END),
                SUM(CASE
                    WHEN quantity > 0 AND quantity <= min_quantity
                    THEN 1 ELSE 0
                END),
                SUM(CASE
                    WHEN quantity > min_quantity
                    THEN 1 ELSE 0
                END)
            FROM products
        """)

        result = cursor.fetchone()

        return {
            "out_of_stock": result[0] or 0,
            "low_stock": result[1] or 0,
            "normal_stock": result[2] or 0
        }

    finally:
        connection.close()