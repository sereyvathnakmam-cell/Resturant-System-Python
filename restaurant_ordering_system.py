
import json
import os

MENU_FILE = "menu.json"
ORDERS_FILE = "order_history.json"

DEFAULT_MENU = {
    "1": {"name": "Burger", "price": 5.99},
    "2": {"name": "Pizza", "price": 9.99},
    "3": {"name": "Fried Rice", "price": 3.50},
    "4": {"name": "Sting", "price": 2.00},
    "5": {"name": "Coffee", "price": 2.50}
}


def load_menu():
    if os.path.exists(MENU_FILE):
        with open(MENU_FILE, "r") as file:
            return json.load(file)

    return DEFAULT_MENU


def save_menu(menu):
    with open(MENU_FILE, "w") as file:
        json.dump(menu, file, indent=4)


def load_orders():
    if os.path.exists(ORDERS_FILE):
        with open(ORDERS_FILE, "r") as file:
            return json.load(file)

    return []


def save_orders(order_history, order_data):
    order_history.append(order_data)

    with open(ORDERS_FILE, "w") as file:
        json.dump(order_history, file, indent=4)


def display_menu(menu):
    print("\n==== RESTAURANT MENU ====")
    print(f"{'Code':<6} {'Item Name':<20} {'Price':<10}")
    print("-" * 40)

    for code, item in menu.items():
        print(f"{code:<6} {item['name']:<20} ${item['price']:<10.2f}")

    print("=" * 40)


def add_order(menu, cart):
    display_menu(menu)

    code = input("Enter the Item Code to order: ").strip()

    if code not in menu:
        print("Error: Invalid item code. Please try again.")
        return

    while True:
        try:
            quantity = int(input(
                f"How many {menu[code]['name']}(s) would you like to order?: "
            ))

            if quantity <= 0:
                print("Quantity must be greater than 0.")
                continue

            break

        except ValueError:
            print("Error: Please enter a valid whole number.")

    if code in cart:
        cart[code]['quantity'] += quantity
    else:
        cart[code] = {
            "name": menu[code]['name'],
            "price": menu[code]['price'],
            "quantity": quantity
        }

    print(f"Success: Added {quantity} x {menu[code]['name']} to your order.")


def remove_order(cart):
    if not cart:
        print("\nYour cart is empty. Nothing to remove.")
        return

    view_cart(cart)

    code = input("Enter the Item Code you want to remove/reduce: ").strip()

    if code not in cart:
        print("Error: That item is not in your cart.")
        return

    while True:
        try:
            qty_to_remove = int(input(
                f"How many to remove? (Current: {cart[code]['quantity']}): "
            ))

            if qty_to_remove <= 0:
                print("Quantity must be greater than 0.")
                continue

            break

        except ValueError:
            print("Error: Please enter a valid whole number.")

    if qty_to_remove >= cart[code]['quantity']:
        removed_name = cart[code]['name']
        del cart[code]

        print(f"Removed all {removed_name} from your cart.")

    else:
        cart[code]['quantity'] -= qty_to_remove

        print(
            f"Reduced {cart[code]['name']} quantity by {qty_to_remove}"
        )


def view_cart(cart):
    print("\n--- YOUR CURRENT CART ---")

    if not cart:
        print("Your cart is empty.")
        return False

    print(
        f"{'Code':<6} {'Item Name':<20} "
        f"{'Qty':<6} {'Price':<10} {'Total':<10}"
    )

    print("-" * 55)

    for code, item in cart.items():
        total_item_price = item['price'] * item['quantity']

        print(
            f"{code:<6} {item['name']:<20} "
            f"{item['quantity']:<6} "
            f"${item['price']:<9.2f} "
            f"${total_item_price:.2f}"
        )

    return True


def calculate_total(cart, coupon_code=""):
    subtotal = sum(
        item['price'] * item['quantity']
        for item in cart.values()
    )

    discount = 0.0

    if coupon_code.upper() == "SAVE10":
        discount = subtotal * 0.10

    tax = (subtotal - discount) * 0.10

    total = (subtotal - discount) + tax

    return subtotal, discount, tax, total


def print_receipt(cart, table_num, order_history):
    if not cart:
        print("\nCannot print receipt. Your cart is empty.")
        return False

    coupon = input("Enter coupon code (Press Enter if none): ").strip()

    subtotal, discount, tax, total = calculate_total(cart, coupon)

    print("\n======= RECEIPT =======")
    print(f"Table number: {table_num}")

    print(
        f"{'Item Name':<20} {'Qty':<6} "
        f"{'Price':<10} {'Total':<10}"
    )

    print("-" * 47)

    items_ordered = []

    for code, item in cart.items():
        item_total = item['price'] * item['quantity']

        print(
            f"{item['name']:<20} "
            f"{item['quantity']:<6} "
            f"${item['price']:<9.2f} "
            f"${item_total:.2f}"
        )

        items_ordered.append(
            f"{item['name']} x {item['quantity']}"
        )

    print("-" * 47)

    print(f"{'Subtotal:':<38} ${subtotal:.2f}")

    if discount > 0:
        print(f"{'Discount (SAVE10 - 10%):':<38} -${discount:.2f}")

    print(f"{'Tax (VAT 10%):':<38} ${tax:.2f}")

    print("-" * 47)

    print(f"{'GRAND TOTAL:':<38} ${total:.2f}")

    print("=" * 7 + "Thank you" + "=" * 7)

    order_data = {
        "table_number": table_num,
        "items": items_ordered,
        "subtotal": round(subtotal, 2),
        "discount": round(discount, 2),
        "tax": round(tax, 2),
        "total": round(total, 2)
    }

    save_orders(order_history, order_data)

    cart.clear()

    return True


def admin_panel(menu):
    while True:
        print("\n==== ADMIN PANEL ====")
        print("1. View Menu Items")
        print("2. Add New Menu Item")
        print("3. Delete Menu Item")
        print("4. Exit Admin Panel")

        choice = input("Select an option (1-4): ").strip()

        if choice == "1":
            display_menu(menu)

        elif choice == "2":
            code = input("Enter new item code: ").strip()

            if not code:
                print("Item code cannot be empty!")
                continue

            if code in menu:
                print("Item code already exists!")
                continue

            name = input("Enter item name: ").strip()

            if not name:
                print("Item name cannot be empty!")
                continue

            try:
                price = float(input("Enter item price ($): "))

                if price <= 0:
                    print("Price must be greater than 0.")
                    continue

                menu[code] = {
                    "name": name,
                    "price": price
                }

                save_menu(menu)

                print(f"Successfully added {name} to menu.")

            except ValueError:
                print("Invalid price input.")

        elif choice == "3":
            display_menu(menu)

            code = input("Enter item code to delete: ").strip()

            if code in menu:
                removed = menu.pop(code)

                save_menu(menu)

                print(f"Removed {removed['name']} from menu.")

            else:
                print("Item code not found.")

        elif choice == "4":
            break

        else:
            print("Invalid selection. Please choose from 1 to 4.")


def main_menu():
    menu = load_menu()
    order_history = load_orders()
    cart = {}

    print("\n--- Welcome to the Restaurant Ordering System ---")

    table_num = input("Please enter Table Number: ").strip()

    if not table_num:
        table_num = "Takeaway"

    while True:
        print(f"\n=== MAIN MENU (Table: {table_num}) ===")
        print("1. Display Menu")
        print("2. Add Item to Order")
        print("3. Remove/Reduce Item from Order")
        print("4. View Cart / Current Order")
        print("5. Checkout & Print Receipt")
        print("6. Admin Menu Management")
        print("7. Exit System")

        choice = input("Select an option (1-7): ").strip()

        if choice == "1":
            display_menu(menu)

        elif choice == "2":
            add_order(menu, cart)

        elif choice == "3":
            remove_order(cart)

        elif choice == "4":
            view_cart(cart)

        elif choice == "5":
            if print_receipt(cart, table_num, order_history):
                new_customer = input(
                    "\nIs there a new customer? (yes/no): "
                ).strip().lower()

                if new_customer == "yes":
                    table_num = input(
                        "Enter new Table Number: "
                    ).strip()

                    if not table_num:
                        table_num = "Takeaway"

        elif choice == "6":
            admin_panel(menu)

        elif choice == "7":
            print("System closed. Have a great day!")
            break

        else:
            print("Invalid selection. Please choose from 1 to 7.")


if __name__ == "__main__":
    main_menu()
