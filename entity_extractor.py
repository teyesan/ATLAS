from preprocess import lemminize

import re

#Map written numbers to integers
numbers = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
    "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
    "eighteen": 18, "nineteen": 19, "twenty": 20
}

def extract_food_item(message, menu):
    processed_message = lemminize(message)
    for course in ["mains", "sides", "drinks"]:
        for dish in menu[course]:
            for word in dish["alternate_name"]:
                word = lemminize(word)
                if f" {word} " in f" {processed_message} ":
                    return dish["id"]
    return None

def extract_quantity(message, default=1):
    #Reject negative and decimal quantities using regex before preprocessing
    if re.search(r"-\d+", message) or re.search(r"\d+\.\d+", message):
        return None
    
    processed_message = lemminize(message)
    processed_message = processed_message.split()
    
    for word in processed_message:
        if word.isdigit():
            return int(word)
        if word in numbers:
            return numbers[word]
        
    return default

def extract_combo(message):
    processed_message = lemminize(message)

    keyWords = {"combo"}

    phrases = {"meal deal", "value meal", "set meal",
               "combo meal", "meal offer"}

    for word in processed_message.split():
        if word in keyWords:
            return True

    for phrase in phrases:
        if f" {phrase} " in f" {processed_message} ":
            return True

    return False

def extract_drink(message, menu):
    processed_message = lemminize(message)
    for course in ["drinks"]:
        for dish in menu[course]:
            for word in dish["alternate_name"]:
                word = lemminize(word)
                if f" {word} " in f" {processed_message} ":
                    return dish["id"]
    return None

def normalize_entities(message, menu):
    processed_message = lemminize(message)
    aliases = []
    for course in ["mains", "sides", "drinks"]:
        replace = "drinkitem" if course == "drinks" else "fooditem" 
        for dish in menu[course]:      
            for alias in dish["alternate_name"]:
                alias = lemminize(alias)
                aliases.append((alias, replace))
                
    #Check for a match with longer alternative names first
    aliases.sort(key=lambda x: len(x[0]), reverse=True)
    
    #Replace recognised items with generic tokens for intent matching
    for alias, replace in aliases:
        processed_message = re.sub(rf"\b{re.escape(alias)}\b", replace, processed_message)    
        
    return processed_message 

#Generalize quantity across different training patterns
def normalize_quantities(message):
    processed_message = message.split()
    
    for i, token in enumerate(processed_message):
        if token.isdigit() or token in numbers:
            processed_message[i] = "quantity"
            
    return " ".join(processed_message)

def normalize_message(message, menu):
    normalizedMessage = normalize_entities(message, menu)
    normalizedMessage = normalize_quantities(normalizedMessage)
    
    return normalizedMessage

#Use a set of distinct item IDs to detect multiple-item requests
def extract_all_items(message, menu):
    processed_message = lemminize(message)
    matched_items = set()
    
    for course in ["mains", "sides", "drinks"]:
        for dish in menu[course]:
            for word in dish["alternate_name"]:
                word = lemminize(word)
                if f" {word} " in f" {processed_message} ":
                    matched_items.add(dish["id"])
                            
    return matched_items