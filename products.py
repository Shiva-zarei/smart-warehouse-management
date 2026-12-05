
import sqlite3

def add_product(name, sku, purchase_price,
                sale_price, quantity, min_quantity):

    connection = sqlite3.connect("inventory.db")
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO products
        (name, sku, purchase_price, sale_price,
         quantity, min_quantity)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (name, sku, purchase_price, sale_price,
          quantity, min_quantity))

    connection.commit()
    connection.close()

    print("Product added successfully!")


def show_products():

    connection = sqlite3.connect("inventory.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, name, sku, sale_price, quantity
        FROM products
    """)

    products = cursor.fetchall()
    connection.close()

    print("\n--- Product List ---")

    for product in products:
        print(
            "ID:", product[0],
            "| Name:", product[1],
            "| SKU:", product[2],
            "| Price:", product[3],
            "| Quantity:", product[4]
        )


if __name__ == "__main__":

    print("Add New Product")

    name = input("Product name: ")
    sku = input("Product code: ")

    purchase_price = float(input("Purchase price: "))
    sale_price = float(input("Sale price: "))

    quantity = int(input("Initial quantity: "))
    min_quantity = int(input("Minimum quantity: "))

    try:
        add_product(
            name, sku, purchase_price,
            sale_price, quantity, min_quantity
        )

        show_products()

    except sqlite3.IntegrityError:
        print("Error: This product code already exists!")
