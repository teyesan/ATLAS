import pandas as pd
import numpy as np 

from sklearn.feature_extraction.text import TfidfVectorizer
from preprocess import lemminize
from sklearn.metrics.pairwise import cosine_similarity

#Load COMP3074 Lab QA Dataset
df = pd.read_csv('QA_Dataset/COMP3074-CW1-Dataset.csv')

questions = df["Question"].tolist()
answers = df["Answer"].tolist()

#Preprocess each question
processed_questions = [lemminize(question) for question in questions]

vectorizer = TfidfVectorizer()

#Fit the TF-IDF vectoriser to the question bank
question_vectors = vectorizer.fit_transform(processed_questions)

#Find highest scoring answer on TF-IDF
def find_answer(question):
    processed_question = lemminize(question)
        
    #Fit user quesiton to vector
    question_vector = vectorizer.transform([processed_question])
    
    scores = cosine_similarity(question_vector, question_vectors)
    
    best_index = np.argmax(scores)
    best_score = scores[0][best_index]
    
        
    #Return highest matching answer, question and score to user question
    return (questions[best_index], answers[best_index], best_score)