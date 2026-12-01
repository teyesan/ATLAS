import pandas as pd
import numpy as np 
import sklearn
import nltk

from sklearn.feature_extraction.text import CountVectorizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import pairwise_distances
from preprocess import lemminize
from sklearn.metrics.pairwise import cosine_similarity

df = pd.read_csv('QA_Dataset/COMP3074-CW1-Dataset.csv')

questions = df["Question"].tolist()
answers = df["Answer"].tolist()
processed_questions = [lemminize(question) for question in questions]

vectorizer = TfidfVectorizer()
question_vectors = vectorizer.fit_transform(processed_questions)

#Update to use TF-IDF
def find_answer(question):
    processed_question = lemminize(question)
        
    question_vector = vectorizer.transform([processed_question])
    
    scores = cosine_similarity(question_vector, question_vectors)
    
    best_index = np.argmax(scores)
    best_score = scores[0][best_index]
    
    print("Matched question:", questions[best_index])
    print("Similarity:", best_score)
        
    return (questions[best_index], answers[best_index], best_score)