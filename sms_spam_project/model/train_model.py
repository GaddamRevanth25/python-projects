"""
SMS Spam Detection — Train SVM with Polynomial Kernel
Dataset: UCI SMS Spam Collection (Kaggle)
https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset

Steps:
  1. Load dataset
  2. Preprocess text (clean, tokenize, stem)
  3. TF-IDF Vectorization
  4. SVM with Polynomial Kernel (degree=3)
  5. Evaluate & save model
"""

import re
import string
import pickle
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

import nltk

from nltk.corpus import stopwords
from nltk.stem import PorterStemmer

from sklearn.svm import SVC
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report, confusion_matrix,
    accuracy_score, roc_auc_score
)

# Download required NLTK corpora (safe to run multiple times)
for _pkg in ('stopwords', 'punkt', 'punkt_tab'):
    try:
        nltk.download(_pkg, quiet=False)
    except Exception as _e:
        print(f"[WARN] Could not download NLTK package '{_pkg}': {_e}")


# ─── Preprocessor ────────────────────────────────────────────────────────────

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


# ─── Load Data ────────────────────────────────────────────────────────────────

def load_data(filepath='spam.csv'):
    """
    Load the Kaggle SMS Spam Collection dataset.
    Download from: https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset
    Place spam.csv in the same directory as this script.
    """
    try:
        df = pd.read_csv(filepath, encoding='latin-1')[['v1', 'v2']]
        df.columns = ['label', 'text']
        print(f"[INFO] Loaded {len(df)} records from {filepath}")
    except FileNotFoundError:
        print("[WARN] spam.csv not found — using built-in sample dataset.")
        df = _sample_dataset()

    df['label_num'] = df['label'].map({'ham': 0, 'spam': 1})
    print(f"[INFO] Class distribution:\n{df['label'].value_counts()}\n")
    return df


def _sample_dataset():
    """Fallback sample dataset for testing without Kaggle file."""
    records = [
        ("spam", "WINNER!! You have been selected to receive a £900 prize reward! Call 09061743810 now!"),
        ("spam", "Free entry in 2 a wkly comp to win FA Cup final tkts 21st May 2005. Text FA to 87121"),
        ("spam", "URGENT! Your mobile was awarded a £2,000 bonus prize! Call 09058095201 S1"),
        ("spam", "Congratulations ur awarded 500 of bonus points. call 09061743810 from landline"),
        ("spam", "You have 1 new voicemail. Please call 08719181503"),
        ("spam", "SIX chances to win CASH! £100 to £20,000! Txt CSH11 to 87575 now!"),
        ("spam", "Please call our customer service representative on 0800 169 6031 you WON £1000!"),
        ("spam", "Urgent! call 09061749602 from landline your complimentary 4* holiday await collection"),
        ("spam", "Win a £1000 cash prize or a prize worth £5000 call 08718738001"),
        ("spam", "FREE POLYPHONIC RINGTONE Text POLY to 8007 today! FunForFone Ltd helpline 08700621170"),
        ("spam", "PRIVATE! 2003 Account Statement shows 800 un-redeemed points call 08715203649"),
        ("spam", "Todays Voda numbers ending 7634 are selected to receive a $350 award. Speak live 08000930705"),
        ("spam", "As a valued customer you have been selected to receive a £500 award! Call 09066362231"),
        ("spam", "You are entitled to a guaranteed FREE Camera phone click WAP link www.sms.ac/u/popmessages"),
        ("spam", "Had your mobile 11 months? You are entitled to update to a latest colour mobile with camera for FREE"),
        ("ham", "Hey, are you coming to dinner tonight? Mom made your favourite pasta!"),
        ("ham", "Meeting moved to 3pm. Let me know if that works for you."),
        ("ham", "Don't forget to pick up milk on your way home. Thanks!"),
        ("ham", "I'll be there in 10 minutes, just stuck in traffic."),
        ("ham", "Can you send me the notes from yesterday's lecture?"),
        ("ham", "Happy birthday! Hope you have a wonderful day."),
        ("ham", "The project deadline has been extended to Friday."),
        ("ham", "Are you free this weekend? We should catch up."),
        ("ham", "Thanks for helping me move, I really appreciate it."),
        ("ham", "Just finished the report, sending it over now."),
        ("ham", "Can we reschedule our call to tomorrow afternoon?"),
        ("ham", "Dinner was amazing, we should go back there again."),
        ("ham", "Let me know when you land safely."),
        ("ham", "The kids had a great time at the park today."),
        ("ham", "I left my charger at your place, can I pick it up tomorrow?"),
    ]
    return pd.DataFrame(records, columns=['label', 'text'])


# ─── Train ────────────────────────────────────────────────────────────────────

def train(df):
    preprocessor = TextPreprocessor()
    df['clean_text'] = preprocessor.transform(df['text'].tolist())

    X_train, X_test, y_train, y_test = train_test_split(
        df['clean_text'], df['label_num'],
        test_size=0.2, random_state=42, stratify=df['label_num']
    )

    print(f"[INFO] Train size: {len(X_train)} | Test size: {len(X_test)}")

    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=5000,
            sublinear_tf=True,
            min_df=2
        )),
        ('svm', SVC(
            kernel='poly',
            degree=3,
            C=1.0,
            gamma='scale',
            coef0=1,
            probability=True,
            random_state=42
        ))
    ])

    print("[INFO] Training SVM (Polynomial Kernel, degree=3) ...")
    pipeline.fit(X_train, y_train)
    print("[INFO] Training complete.\n")

    # ── Evaluate
    y_pred = pipeline.predict(X_test)
    y_prob = pipeline.predict_proba(X_test)[:, 1]

    acc = accuracy_score(y_test, y_pred)
    auc = roc_auc_score(y_test, y_prob)

    print(f"Accuracy : {acc:.4f}")
    print(f"ROC-AUC  : {auc:.4f}\n")
    print("Classification Report:")
    print(classification_report(y_test, y_pred, target_names=['Ham', 'Spam']))

    # ── Confusion matrix plot
    cm = confusion_matrix(y_test, y_pred)
    fig, ax = plt.subplots(figsize=(5, 4))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=['Ham', 'Spam'],
                yticklabels=['Ham', 'Spam'], ax=ax)
    ax.set_xlabel('Predicted')
    ax.set_ylabel('Actual')
    ax.set_title('Confusion Matrix — SVM Poly Kernel')
    plt.tight_layout()
    plt.savefig('static/confusion_matrix.png', dpi=100)
    plt.close()
    print("[INFO] Saved confusion_matrix.png")

    return pipeline, preprocessor, acc, auc


# ─── Save Model ───────────────────────────────────────────────────────────────

def save_model(pipeline, preprocessor, filepath='model/spam_model.pkl'):
    with open(filepath, 'wb') as f:
        pickle.dump({'pipeline': pipeline, 'preprocessor': preprocessor}, f)
    print(f"[INFO] Model saved to {filepath}")


# ─── Main ─────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    df = load_data('spam.csv')
    pipeline, preprocessor, acc, auc = train(df)
    save_model(pipeline, preprocessor)
    print(f"\n✓ Done. Accuracy={acc:.2%}  AUC={auc:.4f}")
