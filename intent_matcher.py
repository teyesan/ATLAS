from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

import json
import numpy as np

from entity_extractor import normalize_message


with open("food.json") as file:
    menu = json.load(file)

with open("intents.json") as file:
    intents = json.load(file)
    
patterns = []
tag = []

#Extract training patterns and the corresponding tag for tf-idf
for i in intents["intents"]:
    for pattern in i["patterns"]:
        patterns.append(pattern)
        tag.append(i["tag"])


#Normalize food entities and quantities in training patterns
processed_patterns = [normalize_message(pattern, menu) for pattern in patterns]

vectorizer = TfidfVectorizer()

#Fit the TF-IDF vectoriser to the normalised training patterns
pattern_vectors = vectorizer.fit_transform(processed_patterns)

def match_intent(message):
    processed_message = normalize_message(message, menu)
    
    #Represent user input using the existing TF-IDF vocabulary
    message_vector = vectorizer.transform([processed_message])

    #Comparing user input against all training patterns
    scores = cosine_similarity(message_vector, pattern_vectors)

    #Selecting the highest-scoring training pattern
    best_index = np.argmax(scores)
    best_score = scores[0][best_index]
    
    #Select highest match within training data along with match score
    return (tag[best_index], best_score) if best_score > 0 else (None, 0.0)