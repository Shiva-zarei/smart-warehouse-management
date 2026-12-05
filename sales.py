import sqlite3
import uuid


def create_sale(product_id, quantity):

    if quantity <= 0:
        raise ValueError("تعداد فروش باید بیشتر از صفر باشد.")

    connection = sqlite3.connect("inventory.db")
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT name, sale_price, quantity
            FROM products
            WHERE id = ?
        """, (product_id,))

        product = cursor.fetchone()

        if product is None:
            raise ValueError("کالا پیدا نشد.")

        name, price, current_quantity = product

        if quantity > current_quantity:
            raise ValueError(
                f"موجودی کافی نیست. موجودی فعلی: {current_quantity}"
            )

        total = price * quantity

        invoice_number = "INV-" + uuid.uuid4().hex[:8].upper()

        cursor.execute("""
            INSERT INTO sales (invoice_number, total_amount)
            VALUES (?, ?)
        """, (invoice_number, total))

        sale_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO sale_items
            (sale_id, product_id, quantity, unit_price)
            VALUES (?, ?, ?, ?)
        """, (sale_id, product_id, quantity, price))

        new_quantity = current_quantity - quantity

        cursor.execute("""
            UPDATE products
            SET quantity = ?
            WHERE id = ?
        """, (new_quantity, product_id))

        cursor.execute("""
            INSERT INTO stock_movements
            (product_id, movement_type, quantity, note)
            VALUES (?, ?, ?, ?)
        """, (
            product_id,
            "OUT",
            quantity,
            "Sale invoice: " + invoice_number
        ))

        connection.commit()

        return {
            "invoice_number": invoice_number,
            "product_name": name,
            "quantity": quantity,
            "unit_price": price,
            "total": total,
            "remaining_stock": new_quantity
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()