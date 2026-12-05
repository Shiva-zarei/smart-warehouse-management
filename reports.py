
import sqlite3
def get_dashboard_stats():

    connection = sqlite3.connect("inventory.db")
    cursor = connection.cursor()

    try:
        cursor.execute("SELECT COUNT(*) FROM products")
        product_count = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COALESCE(SUM(quantity), 0)
            FROM products
        """)
        total_quantity = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM sales")
        invoice_count = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM products
            WHERE quantity <= min_quantity
        """)
        low_stock_count = cursor.fetchone()[0]

        return {
            "product_count": product_count,
            "total_quantity": total_quantity,
            "invoice_count": invoice_count,
            "low_stock_count": low_stock_count
        }

    finally:
        connection.close()

def show_reports():

    connection = sqlite3.connect("inventory.db")
    cursor = connection.cursor()

    try:
        # تعداد کالاها
        cursor.execute("""
            SELECT COUNT(*) FROM products
        """)
        product_count = cursor.fetchone()[0]

        # مجموع تعداد کالاهای موجود
        cursor.execute("""
            SELECT COALESCE(SUM(quantity), 0)
            FROM products
        """)
        total_quantity = cursor.fetchone()[0]

        # ارزش خرید موجودی انبار
        cursor.execute("""
            SELECT COALESCE(SUM(quantity * purchase_price), 0)
            FROM products
        """)
        inventory_value = cursor.fetchone()[0]

        # مجموع فروش
        cursor.execute("""
            SELECT COALESCE(SUM(total_amount), 0)
            FROM sales
        """)
        total_sales = cursor.fetchone()[0]

        # تعداد فاکتورها
        cursor.execute("""
            SELECT COUNT(*) FROM sales
        """)
        invoice_count = cursor.fetchone()[0]

        print("\n========== INVENTORY REPORT ==========")
        print("Number of products:", product_count)
        print("Total items in stock:", total_quantity)
        print("Inventory purchase value:", inventory_value)
        print("Total sales:", total_sales)
        print("Number of invoices:", invoice_count)

        # کالاهای کم موجود
        cursor.execute("""
            SELECT name, quantity, min_quantity
            FROM products
            WHERE quantity <= min_quantity
        """)

        low_stock = cursor.fetchall()

        print("\n========== LOW STOCK ALERT ==========")

        if low_stock:
            for item in low_stock:
                print(
                    "Product:", item[0],
                    "| Quantity:", item[1],
                    "| Minimum:", item[2]
                )
        else:
            print("No low stock products.")

        # پرفروش ترین کالاها
        cursor.execute("""
            SELECT products.name,
                   SUM(sale_items.quantity) AS sold_quantity
            FROM sale_items
            JOIN products
            ON products.id = sale_items.product_id
            GROUP BY products.id, products.name
            ORDER BY sold_quantity DESC
            LIMIT 5
        """)

        best_sellers = cursor.fetchall()

        print("\n========== TOP SELLING PRODUCTS ==========")

        if best_sellers:
            for item in best_sellers:
                print(
                    "Product:", item[0],
                    "| Sold:", item[1]
                )
        else:
            print("No sales recorded yet.")

        print("\n========================================")

    except sqlite3.Error as error:
        print("Database error:", error)

    finally:
        connection.close()


if __name__ == "__main__":
    show_reports()
