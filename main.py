import pandas as pd
import json
from qa import find_answer
from intent_matcher import match_intent
import entity_extractor
import random
import actions

df = pd.read_csv('QA_Dataset/COMP3074-CW1-Dataset.csv')

# print(df.to_string())

with open("food.json", "r", encoding="utf-8") as file:
    menu = json.load(file)
    
with open("intents.json", "r", encoding="utf-8") as file:
    intents = json.load(file)
       
# print(intents)

# message = input("YOU: ")

#Initialize Variables
user_name = None
awaiting_name = True

orders = []
awaiting_confirmation = False
pending_combo = None

high_threshold = 0.75
low_threshold = 0.45

pending_intent = None
confidence = None

pending_qa = None
qa_high_threshold = 0.80
qa_low_threshold = 0.55

pending_clarification = None

intent_lookup = {i["tag"]: i for i in intents["intents"]}

print("Hello I am Atlas, your food ordering assistant.")
print()
print("Type 'exit' to leave convo")
print("Type 'help' to discover my capabilities.")
print()
print("ATLAS: What is your name?")


#TODO: Prioritze show menu intent

while True:
    message = input("USER: ")
    normalized_message = message.lower().strip()
    intent_confirmed = False
    
    intent_tag, best_score = match_intent(message)
    if best_score >= high_threshold :
        confidence = "high"
    elif best_score < low_threshold :
        confidence = "low"
    else:
        confidence = "med"
    print(f"DEBUG: {intent_tag} | {best_score:.3f} | {confidence}")
    
    if normalized_message == 'exit':
        break
    #Save name
    elif awaiting_name and intent_tag != "greeting":
        new_name, awaiting_name = actions.save_user_name(message, awaiting_name)
        if new_name:
            user_name = new_name
            print(actions.greet_user(user_name)[0])
        else:
            print("ATLAS: Please enter a valid name")
        continue
    #Confirm decision
    elif awaiting_confirmation:
        if intent_tag == "confirm" and confidence == "high":
            awaiting_confirmation = False
            print("ATLAS: Your order has been confirmed. Thank you!")
            orders.clear()
        elif intent_tag == "deny" and confidence == "high":
            print("ATLAS: No problem! What would you like to change about your order")
            awaiting_confirmation = False
        else:
            print("ATLAS: Please confirm whether you would like to place your order by saying yes or no.")
        continue
    #If ordering combo finish it
    elif pending_combo:
        matched_items = entity_extractor.extract_all_items(message, menu)
        drink_id = entity_extractor.extract_drink(message, menu)
        if intent_tag == "cancel" and confidence == "high":
            pending_combo = None
            print("ATLAS: No problem! I've cancelled your combo request.")
        elif len(matched_items) > 1:
            print("ATLAS: Please select only one drink for your combo.")
            continue
        elif drink_id is not None:
            print(actions.add_combo(pending_combo["item_id"], drink_id, pending_combo["quantity"], menu, orders))
            pending_combo = None
        else:
            print("ATLAS: Please enter a drink on the menu for the combo")
        continue
    #Confirm user intent
    elif pending_intent:
        if intent_tag == "confirm" and confidence == "high":
            intent_tag = pending_intent["intent_tag"]
            message = pending_intent["message"]
            print(f"DEBUG: Recovered intent: {intent_tag}")
            print(f"DEBUG: Recovered message: {message}")
            pending_intent = None
            intent_confirmed = True
        elif (intent_tag == "deny" or intent_tag == "cancel") and confidence == "high":
            print("ATLAS: No problem! What would you like to do")
            pending_intent = None
            continue
        else:
            print("ATLAS: Please answer yes or no")
            continue
    elif pending_qa:
        if intent_tag == "confirm" and confidence == "high":
            question = pending_qa["question"]
            answer = pending_qa["answer"]
            print(f"DEBUG: Recovered question: {question}")
            print(f"DEBUG: Recovered answer: {answer}")
            pending_qa = None
            print(f"ATLAS: {answer}")
            continue
        elif (intent_tag == "deny" or intent_tag == "cancel") and confidence == "high":
            print("ATLAS: No problem! What would you like to do")
            pending_qa = None
            continue
        else:
            print("ATLAS: Please answer yes or no")
            continue
    elif pending_clarification:
        if normalized_message == "1":
            message = pending_clarification["message"]
            intent_tag = pending_clarification["intent_tag"]
            matched_intent = intent_lookup[intent_tag]
            if "clarification" in matched_intent:
                pending_intent = {
                    "intent_tag": intent_tag,
                    "message": message
                }
            
            print(f"ATLAS: {matched_intent.get('clarification', 'Could you rephrase your request?')}")
            pending_clarification = None
        elif normalized_message == "2":
            answer = pending_clarification["answer"]
            question = pending_clarification["question"]
            pending_qa = {
                "question": question,
                "answer": answer
            }
            
            print(f"ATLAS: Did you mean '{question}'? Please say yes, no or cancel.")
            pending_clarification = None
        elif normalized_message == "3" or normalized_message == "cancel":
            pending_clarification = None
            print("ATLAS: No problem! What would you like to do")
        else:
            print("ATLAS: Please select 1, 2 or 3, or say cancel.")
        continue
    #Check for action or response
    if (intent_confirmed or confidence == "high") and intent_tag is not None:
        matched_intent = intent_lookup[intent_tag]
        if "action" in matched_intent:
            action = matched_intent["action"]
            print(action)
            if action == "show_help":
                print(actions.show_help())
            elif action == "confirm_pending":
                print("ATLAS: There is nothing awaiting confirmation at the moment.")
            elif action == "reject_pending":
                print("ATLAS: There is no pending request to reject.")
            elif action == "cancel_current_task":
                print("ATLAS: There is no active task to cancel.")
            elif action == "get_user_name":
                print(actions.get_user_name(user_name))
            elif action == "greet_user":
                response, awaiting_name = actions.greet_user(user_name)
                print(response)
            elif action == "save_user_name":
                new_name, name_pending = actions.save_user_name(message)
                if new_name:
                    user_name = new_name
                    awaiting_name = False
                    print(f"ATLAS: I'll call you {user_name} from now on.")
                else:
                    print("ATLAS: Name is invalid")
                    if user_name is None:
                        awaiting_name = True
            elif action == "display_menu":
                actions.display_menu()
            elif action == "add_item":
                matched_items = entity_extractor.extract_all_items(message, menu)
                check = entity_extractor.extract_combo(message)
                if not check and len(matched_items) > 1:
                    print("ATLAS: I can process one menu item at a time. Please order each item separately.")
                    continue
                if check:
                    item_id = entity_extractor.extract_food_item(message, menu)
                    item = actions.find_menu_item(item_id, menu)
                    drink_id = entity_extractor.extract_drink(message, menu)
                    amount = entity_extractor.extract_quantity(message)
                    
                    allowed = {item_id}
                    if drink_id is not None:
                        allowed.add(drink_id)
                    extra_items = matched_items - allowed
                    
                    if len(extra_items) > 0:
                        print("ATLAS: A combo contains one main, fries and one drink.")
                        print("Please order any additional items separately.")
                        continue
                        
                    if not item or not item.get("combo_available", False):
                        print("ATLAS: This item is not available as a combo.")
                        continue
                            
                    if amount is None or amount <= 0 or amount > actions.MAX_QUANTITY:
                        print(f"ATLAS: Please enter an amount with 1-{actions.MAX_QUANTITY} ")
                        continue
                            
                    if drink_id is None:
                        pending_combo = {
                            "item_id": item_id,
                            "quantity": amount
                        }
                        print("ATLAS: What drink do you want with this combo")
                    else:
                        print(actions.add_combo(item_id, drink_id, amount, menu, orders))
                    continue
                else:
                    print(actions.add_item(message, menu, orders))
            elif action == "view_order":
                actions.view_order(orders, menu)
            elif action == "remove_item":
                actions.remove_item(message, menu, orders)
            elif action == "modify_item":
                actions.modify_item(message, menu, orders)
            elif action == "checkout":
                awaiting_confirmation = actions.checkout(orders, menu)
        elif "responses" in matched_intent:
            response = random.choice(matched_intent["responses"])
            print("ATLAS: ", response)
    # Search QA dataset
    else:
        # Return answer or fallback
        matched_question, answer, qa_score = find_answer(message)
        if qa_score >= qa_high_threshold:
            print("ATLAS:", answer)
        elif confidence == "med" and qa_score >= qa_low_threshold:
            pending_clarification = {
                "message": message,
                "intent_tag": intent_tag,
                "question": matched_question,
                "answer": answer
            }
            print("ATLAS: I'm unsure what you mean. Please select an option:")
            print("1. Help with ordering or chatbot functionality")
            print("2. General knowledge question")
            print("3. Cancel")
        elif confidence == "med":
            matched_intent = intent_lookup[intent_tag]
            if "clarification" in matched_intent:
                pending_intent = {
                "intent_tag": intent_tag,
                "message": message
                }
            print(f"ATLAS: {matched_intent.get('clarification', 'Could you rephrase your request?')}")
        elif qa_score >= qa_low_threshold:
            pending_qa = {
                "question": matched_question,
                "answer": answer
            }
            print(f"ATLAS: Did you mean '{matched_question}'? Please say yes, no or cancel.")
        else:
            print("ATLAS: Please repeat")