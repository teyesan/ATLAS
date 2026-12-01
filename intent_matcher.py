from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

import json
import numpy as np

from entity_extractor import normalize_message


with open("food.json", "r", encoding="utf-8") as file:
    menu = json.load(file)

with open("intents.json", "r", encoding="utf-8") as file:
    intents = json.load(file)
    
threshold = 0.65
patterns = []
tag = []

#Extract Patterns
for i in intents["intents"]:
    for pattern in i["patterns"]:
        patterns.append(pattern)
        tag.append(i["tag"])


#Tokenize
processed_patterns = [normalize_message(pattern, menu) for pattern in patterns]

vectorizer = TfidfVectorizer()

#Fit to vector
pattern_vectors = vectorizer.fit_transform(processed_patterns)

def match_intent(message):
    processed_message = normalize_message(message, menu)
    
    message_vector = vectorizer.transform([processed_message])

    # print("Pattern vectors:", pattern_vectors.shape)
    # print("Message vector:", message_vector.shape)

    scores = cosine_similarity(message_vector, pattern_vectors)
    # print(scores)

    best_index = np.argmax(scores)
    print("Matched pattern:", patterns[best_index])
    print("Normalized pattern:", processed_patterns[best_index])
    print("Normalized message:", processed_message)
    best_score = scores[0][best_index]
    
    return (tag[best_index], best_score) if best_score > 0 else (None, 0.0)
    # if best_score >= threshold:
    #     # print(patterns[best_index])
    #     # print(tag[best_index])
    #     # print(best_score)
    #     
    # else:
    #     # print("No match")
    #     # print(best_score)
    #     return None