
import sqlite3

def update_stock(product_id, quantity, movement_type, note=""):

    if quantity <= 0:
        print("Quantity must be greater than zero!")
        return

    connection = sqlite3.connect("inventory.db")
    cursor = connection.cursor()

    cursor.execute(
        "SELECT quantity FROM products WHERE id = ?",
        (product_id,)
    )

    product = cursor.fetchone()

    if product is None:
        print("Product not found!")
        connection.close()
        return

    current_quantity = product[0]

    if movement_type == "IN":
        new_quantity = current_quantity + quantity

    elif movement_type == "OUT":
        if quantity > current_quantity:
            print("Not enough stock!")
            connection.close()
            return

        new_quantity = current_quantity - quantity

    else:
        print("Invalid movement type!")
        connection.close()
        return

    cursor.execute(
        "UPDATE products SET quantity = ? WHERE id = ?",
        (new_quantity, product_id)
    )

    cursor.execute("""
        INSERT INTO stock_movements
        (product_id, movement_type, quantity, note)
        VALUES (?, ?, ?, ?)
    """, (product_id, movement_type, quantity, note))

    connection.commit()
    connection.close()

    print("Stock updated successfully!")
    print("New quantity:", new_quantity)


if __name__ == "__main__":

    product_id = int(input("Product ID: "))
    movement_type = input("Movement type (IN/OUT): ").upper()
    quantity = int(input("Quantity: "))
    note = input("Description: ")

    update_stock(product_id, quantity, movement_type, note)
