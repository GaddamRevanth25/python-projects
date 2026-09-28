/* main.js — SMS Spam Detector */

function setMsg(text) {
  document.getElementById('smsInput').value = text;
}

function setPipeline(step) {
  for (let i = 1; i <= 5; i++) {
    document.getElementById('ps' + i).classList.toggle('active', i <= step);
  }
}

async function analyze() {
  const msg = document.getElementById('smsInput').value.trim();
  if (!msg) { alert('Please enter an SMS message.'); return; }

  const btn = document.getElementById('analyzeBtn');
  btn.disabled = true;
  btn.textContent = 'Analyzing...';

  document.getElementById('resultCard').style.display = 'none';
  setPipeline(1);

  // Animate pipeline steps
  [2, 3, 4, 5].forEach((s, i) => setTimeout(() => setPipeline(s), (i + 1) * 300));

  try {
    const res = await fetch('/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: msg })
    });

    const data = await res.json();

    if (data.error) {
      alert('Error: ' + data.error);
      return;
    }

    setTimeout(() => renderResult(data), 1400);

  } catch (e) {
    alert('Request failed: ' + e.message);
  } finally {
    setTimeout(() => {
      btn.disabled = false;
      btn.textContent = 'Analyze Message';
    }, 1500);
  }
}

function renderResult(data) {
  const isSpam = data.prediction === 'spam';
  const card = document.getElementById('resultCard');

  card.className = 'card result-card ' + (isSpam ? 'spam-result' : 'ham-result');
  card.style.display = 'block';

  // Icon
  const icon = document.getElementById('resultIcon');
  icon.className = 'result-icon ' + (isSpam ? 'spam-icon' : 'ham-icon');
  icon.textContent = isSpam ? '!' : '✓';

  // Title
  const title = document.getElementById('resultTitle');
  title.className = 'result-title ' + (isSpam ? 'spam-title' : 'ham-title');
  title.textContent = isSpam ? 'SPAM Detected' : 'Legitimate SMS (Ham)';

  document.getElementById('resultSub').textContent =
    `Confidence: ${isSpam ? data.spam_prob : data.ham_prob}% · SVM Polynomial Kernel (degree=3)`;

  // Bars
  document.getElementById('spamBar').style.width = data.spam_prob + '%';
  document.getElementById('hamBar').style.width = data.ham_prob + '%';
  document.getElementById('spamPct').textContent = data.spam_prob + '%';
  document.getElementById('hamPct').textContent = data.ham_prob + '%';

  // Features
  const list = document.getElementById('featuresList');
  list.innerHTML = '';
  (data.top_features || []).forEach(f => {
    const tag = document.createElement('span');
    tag.className = 'feat-tag ' + (isSpam ? 'spam-tag' : 'ham-tag');
    tag.textContent = f;
    list.appendChild(tag);
  });

  // Clean text
  document.getElementById('cleanText').textContent =
    data.clean_text || '(empty after preprocessing)';

  card.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// Allow Enter key shortcut (Ctrl+Enter)
document.addEventListener('DOMContentLoaded', () => {
  document.getElementById('smsInput').addEventListener('keydown', e => {
    if (e.key === 'Enter' && e.ctrlKey) analyze();
  });
});
