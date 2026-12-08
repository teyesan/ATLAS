import json
import entity_extractor

with open("food.json") as file:
    menu = json.load(file)
    
#Maximum amount per item in order
MAX_QUANTITY = 20

def show_help():
    return ("ATLAS: Welcome to the help menu.\n"
            "\nOrdering restrictions:\n"
            "- One item type or combo per request\n"
            "- Can only request or remove whole-number quantities\n"
            "- Maximum quantity of 20 per order line\n"
            "- When adding or removing an item if a number is not specified it will default to 1\n"
            "- When an item is modified to 0 it will be removed from the order\n"
            "\nORDERING:\n"
            "Type 'show me the menu' to view available items.\n"
            "Type 'show my order' to view your current order and total cost.\n"
            "Type which item you would like to add and its quantity to order within the restrictions Ex: Add one beef burger\n"
            "To add a combo type the main you want and use 'combo' or 'meal deal' with it Ex: Add two chicken burger combos\n"
            "Combo meals include a main, fries and a drink for a $2.50 upgrade\n"
            "To remove an item specify it along with the quantity to remove Ex: Remove three fries\n"
            "To modify an item specify the item and its new total quantity Ex: Change my cola quantity to three\n"
            "When ready to checkout type 'checkout' and confirm your order\n"
            "\nOther capabilities:\n"
            "Type 'what is my name' for ATLAS to recall your name\n"
            "Type 'call me ___' to update your name\n"
            "You can ask ATLAS some general knowledge questions like 'what are stocks and bonds?'\n"
            "You can also ask ATLAS how they are doing\n"
            "\nConversation controls:\n"
            "Type 'yes' or 'confirm' to confirm current action ATLAS is attempting\n"
            "Type 'no' or 'cancel' to let ATLAS know this is not your desired action and to cancel it\n"
            "Type 'help' to open these instructions when needed\n"
            "Type 'exit' to close conversation with ATLAS\n"
            )

def get_user_name(user_name):
    if user_name:
        return f"ATLAS: Your name is {user_name}"
    else:
        return "ATLAS: Please enter a name"
    
def greet_user(user_name):
    if user_name:
        return f"ATLAS: Lo {user_name}! How can I help you?", False
    else:
        return "ATLAS: Hello, what is your name?", True
    
def save_user_name(message, awaiting_name=False):
    prefixes = [
    "my name is",
    "call me",
    "please call me",
    "you can call me",
    "change my name to",
    "i go by",
    "i'm"
    ]
    message = message.strip()
    
    #Get name from common conversational lines
    name = None
    for prefix in prefixes:
        if message.lower() == prefix or message.lower().startswith(prefix + " "):
            name = message[len(prefix):].strip()
            if name:
                if validate_name(name):
                    return name, False
            return None, True
    if awaiting_name is True:
        name = message
        if name:
            if validate_name(name):
                return name, False

    return None, True

def validate_name(name):
    invalid_names = [
    "hi", "hello", "yes", "no",
    "help", "thanks", "cancel"
    ]
    if not name or name.lower() in invalid_names:
        return False
    
    #Allow for spaces, apostrophes and hyphens in names
    cleaned = name.replace(" ", "").replace("'", "").replace("-", "")
    
    return cleaned.isalpha()

def display_menu():
    print("ATLAS: Here is the menu")
    print()
    for course in ["mains", "sides", "drinks"]:
        print(course.upper())
        for dish in menu[course]:
            print(f"{dish['name']}: ${dish['price']:.2f}")
        print()
        
    print("COMBO MEALS")
    print(f"Upgrade any main to a combo for ${menu['combo']['upgrade_price']:.2f}.")
    print("Includes fries and a drink.")
    
    print()
    print("ATLAS: What would you like to order?")
    
def find_menu_item(item_id, menu):
    for course in ["mains", "sides", "drinks"]:
        for dish in menu[course]:
            if dish["id"] == item_id:
                return dish
    return None
    
def add_item(message, menu, orders):
    item_id = entity_extractor.extract_food_item(message, menu)
    item = find_menu_item(item_id, menu)
    amount = entity_extractor.extract_quantity(message)
    
    if amount is None:
        return "ATLAS: Invalid amount was entered. Please enter a whole number"
    
    if not item or amount <= 0:
        return "ATLAS: I couldn't add that item. Please try again. To view menu type 'menu'"
    
    if amount > MAX_QUANTITY:
        return f"ATLAS: Max item amount is {MAX_QUANTITY}"
    
    #Add identical regular items to same item in order without exceeding the quantity limit
    for dish in orders:
        if item_id == dish["item_id"] and not dish["combo"]:
            if dish['quantity'] + amount <= MAX_QUANTITY:
                dish['quantity'] += amount
                return f"ATLAS: Added {amount} x {item['name']} to your order."
            else:
                return f"ATLAS: Added amount will exceed limit of {MAX_QUANTITY}"
        
    #Add new item to order
    orders.append({
        "item_id": item_id,
        "quantity": amount,
        "combo": False
    })
    
    return f"ATLAS: Added {amount} x {item['name']} to your order."

def view_order(orders, menu, checkout=False):
    if not orders:
        print("ATLAS: I cannot find an order currently")
        return
    
    total = 0
    
    print("ATLAS: Here is your current order:")
    print()
    
    for dish in orders:
        food = find_menu_item(dish['item_id'], menu)
        if dish["combo"]:
            # Calculate and display combo
            drink = find_menu_item(dish["drink"], menu)
            side = find_menu_item(dish["side"], menu)
            price = (food['price'] + menu["combo"]["upgrade_price"]) * dish['quantity']
            total += price
            print(f"{dish['quantity']} x {food['name']} -- {price:.2f} Combo")
            print(f"\t Includes {side['name']} and {drink['name']}")
        else:
            # Calculate and display regular item
            price = food['price'] * dish['quantity']
            print(f"{dish['quantity']} x {food['name']} -- {price:.2f}")
            total += price
        
    
    print()
    print(f"Total: ${total:.2f}")
    if checkout:
        return
    print()
    print("ATLAS: Would you like anything else?")
    print()

def remove_item(message, menu, orders):
    if not orders:
        print("ATLAS: Your order is currently empty.")
        return

    food = entity_extractor.extract_food_item(message, menu)
    item = find_menu_item(food, menu)
    count = entity_extractor.extract_quantity(message)
    combo = entity_extractor.extract_combo(message)
    drink_id = entity_extractor.extract_drink(message, menu)
    
    matched_items = entity_extractor.extract_all_items(message, menu)
    if not combo and len(matched_items) > 1:
        print("ATLAS: I can only remove one type of menu item at a time. Please remove each item separately.")
        return
    
    allowed = {food}
    if drink_id is not None:
        allowed.add(drink_id)
    extra_items = matched_items - allowed
                        
    if len(extra_items) > 0:
        print("ATLAS: Please remove a combo that contains one main, fries and one drink.")
        print("Please remove any additional items separately.")
        return
    
    if count is None:
        print("ATLAS: Invalid amount was entered")
        return
    
    if not food or not item:
        print("ATLAS: Could not find the food requested")
        return
    
    matches = []
    
    #Check if item in order to remove
    for dish in orders:
        if food == dish["item_id"] and dish["combo"] == combo:
            if not combo:
                matches.append(dish)
            elif drink_id is None:
                matches.append(dish)
            elif drink_id == dish["drink"]:
                matches.append(dish)
    
    if not matches:
        print("ATLAS: That item is not currently in your order.")
        return      
    
    dish = matches[0]
    
    if len(matches) > 1:
        print("ATLAS: Please specify which drink is included in the combo you want to remove.")
        return
    
    if count <= 0 or count > dish["quantity"]:
        print(f"ATLAS: You currently have less items than you wish to remove please select an amount less than or equal to {dish['quantity']}")
        return
    
    print(f"ATLAS: Removed {count} x {item['name']} from order")
    dish['quantity'] -= count
    if dish['quantity'] == 0:
        orders.remove(dish)
        print("ATLAS: Item has been removed from order")             
    

def modify_item(message, menu, orders):
    if not orders:
        print("ATLAS: Your order is currently empty")
        return
    
    food = entity_extractor.extract_food_item(message, menu)
    item = find_menu_item(food, menu)
    count = entity_extractor.extract_quantity(message, default=None)
    combo = entity_extractor.extract_combo(message)
    drink_id = entity_extractor.extract_drink(message, menu)
    
    matched_items = entity_extractor.extract_all_items(message, menu)
    if not combo and len(matched_items) > 1:
        print("ATLAS: I can only modify one type of menu item at a time. Please modify each item separately.")
        return
        
    allowed = {food}
    if drink_id is not None:
        allowed.add(drink_id)
    extra_items = matched_items - allowed
                            
    if len(extra_items) > 0:
        print("ATLAS: Please modify a combo that contains one main, fries and one drink.")
        print("Please modify any additional items separately.")
        return
    
    if count is None:
        print(f"ATLAS: Invalid amount was entered. Please enter an amount within 0-{MAX_QUANTITY}")
        return
    
    if count < 0 or count > MAX_QUANTITY:
        print(f"ATLAS: Please choose a whole number between 0 and {MAX_QUANTITY}.")
        return
    
    if not food or not item:
        print("ATLAS: Could not find the food requested")
        return

    matches = []
    
    for dish in orders:
        if food == dish["item_id"] and dish["combo"] == combo:
            if not combo:
                matches.append(dish)
            elif drink_id is None:
                matches.append(dish)
            elif drink_id == dish["drink"]:
                matches.append(dish)
  
    if not matches:
        print("ATLAS: That item is not currently in your order.")
        return      
       
    dish = matches[0]
       
    if len(matches) > 1:
        print("ATLAS: Please specify which drink is included in the combo you want to modify.")
        return

    dish['quantity'] = count
    print(f"ATLAS: Updated {item['name']} count to {count}")
    if dish['quantity'] == 0:
        print(f"ATLAS: Removed {item['name']} from order")
        orders.remove(dish)   

def checkout(orders, menu):
    if not orders:
        print("ATLAS: Your order is currently empty")
        return False
    
    view_order(orders, menu, True)
    
    print("ATLAS: Is this what you want to order? Please type yes to confirm or no/cancel to deny")
    return True

def add_combo(item_id, drink_id, amount, menu, orders): 
    item = find_menu_item(item_id, menu)
    drink = find_menu_item(drink_id, menu)
    
    if not item or drink not in menu["drinks"] or not item.get("combo_available", False):
        return "ATLAS: This item is not available as a combo."
    
    if amount is None or amount <= 0:
        return "ATLAS: Invalid amount"
    
    if amount > MAX_QUANTITY:
        return f"ATLAS: Max order amount is {MAX_QUANTITY}"
    
    #Add current combo to item in order if it already exists
    for dish in orders:
        if (dish["item_id"] == item_id and dish["combo"] and dish["drink"] == drink_id): 
            if dish['quantity'] + amount <= MAX_QUANTITY:
                dish['quantity'] += amount
                return "ATLAS: Combo has been successfully added"
            else:
                return f"ATLAS: Only order max amount of {MAX_QUANTITY}"
        
    orders.append({
        "item_id": item_id,
        "quantity": amount,
        "combo": True,
        "side": "fries",
        "drink": drink_id
    })
    return "ATLAS: Combo has been successfully added"