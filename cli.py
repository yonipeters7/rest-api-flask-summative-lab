import requests

BASE_URL = "http://127.0.0.1:5000"

def view_all():
    response = requests.get(f"{BASE_URL}/inventory")
    data = response.json()
    print("\n--- All Inventory ---")
    for item in data['data']:
        print(f"ID: {item['id']}, Name: {item['product_name']}, Price: ${item['price']}, Stock: {item['stock']}")

def view_item():
    item_id = input("Enter item ID: ")
    response = requests.get(f"{BASE_URL}/inventory/{item_id}")
    if response.status_code == 200:
        item = response.json()['data']
        print(f"\nID: {item['id']}")
        print(f"Name: {item['product_name']}")
        print(f"Brand: {item['brands']}")
        print(f"Price: ${item['price']}")
        print(f"Stock: {item['stock']}")
    else:
        print("Item not found")

def add_item():
    print("\n--- Add New Item ---")
    name = input("Product name: ")
    price = float(input("Price: "))
    stock = int(input("Stock: "))

    data = {"product_name": name, "price": price, "stock": stock}
    response = requests.post(f"{BASE_URL}/inventory", json=data)

    if response.status_code == 201:
        print("Item added!")
    else:
        print("Error adding item")

def update_item():
    item_id = input("Enter item ID to update: ")
    price = input("New price (or press enter to skip): ")
    stock = input("New stock (or press enter to skip): ")

    updates = {}
    if price:
        updates['price'] = float(price)
    if stock:
        updates['stock'] = int(stock)

    response = requests.patch(f"{BASE_URL}/inventory/{item_id}", json=updates)
    if response.status_code == 200:
        print("Item updated!")
    else:
        print("Error updating item")

def delete_item():
    item_id = input("Enter item ID to delete: ")
    confirm = input("Are you sure? (yes/no): ")

    if confirm.lower() == 'yes':
        response = requests.delete(f"{BASE_URL}/inventory/{item_id}")
        if response.status_code == 200:
            print("Item deleted!")
        else:
            print("Error deleting item")

def search_barcode():
    barcode = input("Enter barcode: ")
    response = requests.get(f"{BASE_URL}/api/product/{barcode}")

    if response.status_code == 200:
        product = response.json()['data']
        print(f"\nProduct: {product['product_name']}")
        print(f"Brand: {product['brands']}")
        print(f"Barcode: {product['barcode']}")
    else:
        print("Product not found")

def search_name():
    name = input("Enter product name: ")
    response = requests.get(f"{BASE_URL}/api/product/search/{name}")

    if response.status_code == 200:
        products = response.json()['data']
        print(f"\nFound {len(products)} products:")
        for i, p in enumerate(products, 1):
            print(f"{i}. {p['product_name']} - {p['brands']}")
    else:
        print("No products found")

def main():
    while True:
        print("\n=== Inventory Management ===")
        print("1. View All")
        print("2. View Item")
        print("3. Add Item")
        print("4. Update Item")
        print("5. Delete Item")
        print("6. Search by Barcode")
        print("7. Search by Name")
        print("8. Exit")

        choice = input("\nChoice: ")

        if choice == '1':
            view_all()
        elif choice == '2':
            view_item()
        elif choice == '3':
            add_item()
        elif choice == '4':
            update_item()
        elif choice == '5':
            delete_item()
        elif choice == '6':
            search_barcode()
        elif choice == '7':
            search_name()
        elif choice == '8':
            print("Goodbye!")
            break
        else:
            print("Invalid choice")

if __name__ == "__main__":
    main()
