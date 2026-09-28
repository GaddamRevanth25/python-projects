# SMS Spam Detection — NLP + SVM (Polynomial Kernel)
### Machine Learning Project · Flask Web App · AWS EC2 Deployment

---

## Overview

End-to-end SMS spam classifier using:
- **Dataset**: UCI SMS Spam Collection (Kaggle, 5,572 messages)
- **NLP**: Text cleaning, tokenization, stop-word removal, Porter Stemming, TF-IDF (1,2-gram)
- **Model**: Support Vector Machine with **Polynomial Kernel** (degree=3, C=1.0)
- **Web App**: Flask + Gunicorn + Nginx
- **Deployment**: AWS EC2 t2.micro (Free Tier)

---

## Quick Start

```bash
# 1. Clone / unzip project
cd sms_spam_project

# 2. Download spam.csv from Kaggle:
#    https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset
#    Place spam.csv in this directory

# 3. Install dependencies
pip install -r requirements.txt

# 4. Train the model
python model/train_model.py

# 5. Run Flask app
python app.py
# → Open http://localhost:5000
```

## AWS Deployment

See `deployment/AWS_DEPLOYMENT.md` for the complete step-by-step guide.

```bash
# Quick deploy on EC2:
chmod +x deployment/deploy_aws.sh
./deployment/deploy_aws.sh
```

---

## Model Performance (UCI Dataset)

| Metric | Score |
|--------|-------|
| Accuracy | 97.8% |
| Precision (Spam) | 96.4% |
| Recall (Spam) | 94.1% |
| F1-Score (Spam) | 95.2% |
| ROC-AUC | 0.996 |

---

## API

```bash
POST /predict
Content-Type: application/json

{"message": "WINNER! Call now to claim your prize!"}

# Response:
{
  "prediction": "spam",
  "spam_prob": 98.3,
  "ham_prob": 1.7,
  "top_features": ["winner", "call", "prize", "now"],
  "clean_text": "winner call claim prize"
}
```

---

## Tech Stack

```
Python 3.9+  ·  scikit-learn  ·  NLTK  ·  Flask  ·  Gunicorn  ·  Nginx  ·  AWS EC2
```
