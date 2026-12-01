import json
import entity_extractor

with open("food.json", "r", encoding="utf-8") as file:
    menu = json.load(file)
    
MAX_QUANTITY = 20

def show_help():
    return ("ATLAS: My primary purpose is to help you order food from our resturant. I can also remember your name "
            "answer general knowledge questions and engage in small talk. Try asking me a question!")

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
    
    name = None
    for prefix in prefixes:
        if message.lower() == prefix or message.lower().startswith(prefix + " "):
            result = message[len(prefix):].strip()
            name = result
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
        return "ATLAS: Invalid amount was entered"
    
    if not item or amount <= 0:
        return "ATLAS: I couldn't add that item. Please try again."
    
    if amount > MAX_QUANTITY:
        return f"ATLAS: Max item amount is {MAX_QUANTITY}"
    for dish in orders:
        if item_id == dish["item_id"] and not dish["combo"]:
            if dish['quantity'] + amount <= MAX_QUANTITY:
                dish['quantity'] += amount
                return f"ATLAS: Added {amount} x {item['name']} to your order."
            else:
                return f"ATLAS: Only order max amount of {MAX_QUANTITY}"
        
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
            print(f"{dish['quantity']} x {food['name']} -- {price:.2f}") # TODO: Display food names rather than IDs
            total += price
        
    
    print()
    print(f"Total: ${total:.2f}")
    if checkout:
            return
    print()
    print("ATLAS: Would you like anything else?")
    print()
    return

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
        print('ATLAS: You currently have less items than you wish to remove please select an amount in range')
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
    
    return

def checkout(orders, menu):
    if not orders:
        print("ATLAS: Your order is currently empty")
        return False
    
    view_order(orders, menu, True)
    
    print("ATLAS: Is this what you want to order")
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