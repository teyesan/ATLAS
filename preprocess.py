import nltk
nltk.download("punkt_tab", quiet=True)
nltk.download("wordnet", quiet=True)
from nltk.tokenize import word_tokenize
from nltk.stem.wordnet import WordNetLemmatizer

lemmatizer = WordNetLemmatizer()

import string


def lemminize(text):
    tokens = tokenize(text)
    
    #Reduce words to their base forms
    lemmatized_tokens = [lemmatizer.lemmatize(word) for word in tokens]
    
    processed_text = " ".join(lemmatized_tokens)
    
    return processed_text

def tokenize(text):
    text = text.lower()
    
    #Replacing punctuation with spaces to preserve word boundaries
    cleaned = text.translate(
        str.maketrans(
            string.punctuation,
            " " * len(string.punctuation)
        )
    )
    
    #Splitting cleaned text into individual tokens
    text_tokens = word_tokenize(cleaned)
    return text_tokens