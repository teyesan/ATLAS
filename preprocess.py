import nltk
nltk.download("punkt_tab")
nltk.download("wordnet")
from nltk.corpus import stopwords
from nltk.stem.snowball import SnowballStemmer
from nltk.tokenize import word_tokenize
from nltk.stem.wordnet import WordNetLemmatizer

lemmatizer = WordNetLemmatizer()

import datetime as dt
import random
import re, collections 
import string

message = "Customers are ordering burgers!"

def lemminize(text):
    tokens = tokenize(text)
    
    lemmatized_tokens = [lemmatizer.lemmatize(word) for word in tokens]
    
    processed_text = " ".join(lemmatized_tokens)
    
    return processed_text

def tokenize(text):
    text = text.lower()
    cleaned = text.translate(
        str.maketrans(
            string.punctuation,
            " " * len(string.punctuation)
        )
    )
    
    text_tokens = word_tokenize(cleaned)
    return text_tokens