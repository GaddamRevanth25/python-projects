"""
app.py — Flask Web Application
SMS Spam Detection using NLP + SVM (Polynomial Kernel)

Run locally:
    python app.py

On AWS EC2:
    gunicorn -w 2 -b 0.0.0.0:8000 app:app
"""

import os
import pickle
import logging
from flask import Flask, render_template, request, jsonify

# Import shared preprocessor — MUST be imported here so pickle can
# deserialize TextPreprocessor objects saved by train_model.py
from preprocessor import TextPreprocessor  # noqa: F401

# ─── Setup ────────────────────────────────────────────────────────────────────

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'model', 'spam_model.pkl')

# ─── Load Model ───────────────────────────────────────────────────────────────

def load_model():
    if not os.path.exists(MODEL_PATH):
        logger.warning("Model file not found. Run: python model/train_model.py")
        return None, None
    with open(MODEL_PATH, 'rb') as f:
        obj = pickle.load(f)
    logger.info("Model loaded successfully.")
    return obj['pipeline'], obj['preprocessor']

pipeline, preprocessor = load_model()


# ─── Routes ───────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    if pipeline is None:
        return jsonify({'error': 'Model not loaded. Run python model/train_model.py first.'}), 500

    data = request.get_json(force=True)
    message = data.get('message', '').strip()

    if not message:
        return jsonify({'error': 'Empty message.'}), 400

    try:
        clean = preprocessor.clean(message)
        prob = pipeline.predict_proba([clean])[0]   # [ham_prob, spam_prob]
        pred = 'spam' if prob[1] >= 0.5 else 'ham'

        tfidf = pipeline.named_steps['tfidf']
        feature_names = tfidf.get_feature_names_out()
        vec = tfidf.transform([clean]).toarray()[0]
        top_idx = vec.argsort()[::-1][:8]
        top_features = [feature_names[i] for i in top_idx if vec[i] > 0]

        return jsonify({
            'prediction':   pred,
            'spam_prob':    round(float(prob[1]) * 100, 1),
            'ham_prob':     round(float(prob[0]) * 100, 1),
            'top_features': top_features,
            'clean_text':   clean
        })

    except Exception as e:
        logger.error(f"Prediction error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/health')
def health():
    return jsonify({'status': 'ok', 'model_loaded': pipeline is not None})


# ─── Entry Point ──────────────────────────────────────────────────────────────

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=False)
