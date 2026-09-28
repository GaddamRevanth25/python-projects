"""
preprocessor.py — Shared SMS text preprocessing class
Imported by both train_model.py and app.py
"""

import re
import string
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer

for _pkg in ('stopwords', 'punkt', 'punkt_tab'):
    try:
        nltk.download(_pkg, quiet=True)
    except Exception:
        pass




class TextPreprocessor:
    def __init__(self):
        self.stemmer = PorterStemmer()
        self.stop_words = set(stopwords.words('english'))

    def clean(self, text):
        text = str(text).lower()
        text = re.sub(r'http\S+|www\S+', 'url', text)
        text = re.sub(r'\S+@\S+', 'email', text)
        text = re.sub(r'\b\d[\d\s\-\(\)]{6,}\d\b', 'phonenumber', text)
        text = re.sub(r'[£$€¥]', 'currency', text)
        text = text.translate(str.maketrans('', '', string.punctuation))
        text = re.sub(r'\d+', '', text)
        tokens = text.split()
        tokens = [
            self.stemmer.stem(t)
            for t in tokens
            if t not in self.stop_words and len(t) > 1
        ]
        return ' '.join(tokens)

    def transform(self, texts):
        return [self.clean(t) for t in texts]
