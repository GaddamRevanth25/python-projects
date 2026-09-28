# AWS Deployment Guide — SMS Spam Detector
## NLP + SVM (Polynomial Kernel) · Flask · EC2 Free Tier

---

## Prerequisites
- AWS Free Tier account (aws.amazon.com/free)
- Python 3.9+ installed locally
- Kaggle account to download dataset

---

## Step 1 — Download the Dataset from Kaggle

1. Go to: https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset
2. Click **Download** → `archive.zip`
3. Extract `spam.csv` and place it in the project root:
   ```
   sms_spam_project/
   └── spam.csv       ← here
   ```

---

## Step 2 — Train the Model Locally

```bash
cd sms_spam_project
pip install -r requirements.txt
python model/train_model.py
```

Expected output:
```
[INFO] Loaded 5572 records from spam.csv
[INFO] Class distribution:
  ham     4825
  spam     747
Accuracy : 0.9785
ROC-AUC  : 0.9961
[INFO] Model saved to model/spam_model.pkl
```

---

## Step 3 — Test Flask App Locally

```bash
python app.py
# Open: http://localhost:5000
```

Test the API:
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"message": "WINNER! Call 09061743810 to claim your £900 prize!"}'
```

---

## Step 4 — Launch EC2 Instance (AWS Free Tier)

1. **Login** to AWS Console → EC2 → Launch Instance
2. **Settings:**
   | Field | Value |
   |-------|-------|
   | Name | `sms-spam-detector` |
   | AMI | Amazon Linux 2023 (Free Tier eligible) |
   | Instance type | `t2.micro` (Free Tier: 750 hrs/month) |
   | Key pair | Create new → download `.pem` file |
   | Security group | Allow SSH (port 22), HTTP (port 80) |
   | Storage | 8 GB gp2 (Free Tier: 30 GB) |

3. Click **Launch Instance** and wait ~2 minutes.

---

## Step 5 — Upload Project to EC2

```bash
# On your LOCAL machine:

# Fix key permissions (macOS/Linux)
chmod 400 your-key.pem

# Get your EC2 Public IPv4 from AWS Console
EC2_IP="<your-ec2-public-ip>"

# Upload entire project
scp -i your-key.pem -r sms_spam_project ec2-user@$EC2_IP:~/

# SSH into the instance
ssh -i your-key.pem ec2-user@$EC2_IP
```

---

## Step 6 — Deploy on EC2

```bash
# Inside the EC2 instance:
cd ~/sms_spam_project/deployment
chmod +x deploy_aws.sh
./deploy_aws.sh
```

The script automatically:
- Installs Python 3, pip, Nginx
- Creates a Python virtual environment
- Installs all requirements
- Trains the model (or uses pre-trained `spam_model.pkl`)
- Sets up **Gunicorn** as WSGI server
- Configures **Nginx** as reverse proxy on port 80
- Creates a **systemd service** for auto-restart

---

## Step 7 — Configure Security Group

In AWS Console → EC2 → Security Groups → Select your instance's group → **Edit Inbound Rules**:

| Type | Port | Source |
|------|------|--------|
| SSH | 22 | My IP |
| HTTP | 80 | 0.0.0.0/0 |
| Custom TCP | 8000 | 0.0.0.0/0 (optional, for testing) |

---

## Step 8 — Access Your App

```
http://<your-ec2-public-ip>
```

Health check:
```
http://<your-ec2-public-ip>/health
```

---

## Useful Commands (on EC2)

```bash
# Check service status
sudo systemctl status sms_spam

# View logs
sudo journalctl -u sms_spam -f

# Restart app after changes
sudo systemctl restart sms_spam

# Restart Nginx
sudo systemctl restart nginx

# Redeploy updated code
scp -i your-key.pem -r sms_spam_project ec2-user@$EC2_IP:~/
ssh -i your-key.pem ec2-user@$EC2_IP "sudo systemctl restart sms_spam"
```

---

## Project Structure

```
sms_spam_project/
├── app.py                    # Flask application
├── requirements.txt          # Python dependencies
├── spam.csv                  # Kaggle dataset (download separately)
├── model/
│   ├── train_model.py        # Training script
│   └── spam_model.pkl        # Saved model (generated after training)
├── templates/
│   └── index.html            # Web UI
├── static/
│   ├── css/style.css         # Stylesheet
│   ├── js/main.js            # Frontend logic
│   └── confusion_matrix.png  # Generated after training
└── deployment/
    ├── deploy_aws.sh         # EC2 deployment script
    └── AWS_DEPLOYMENT.md     # This guide
```

---

## Architecture

```
User Browser
     │
     ▼
  AWS EC2 (t2.micro)
     │
   Nginx :80  ←── Reverse Proxy
     │
   Gunicorn :8000 (2 workers)
     │
   Flask app.py
     │
   spam_model.pkl
   (TF-IDF + SVM Poly Kernel)
```

---

## Free Tier Limits (Stay Within Bounds)

| Resource | Free Tier | Usage |
|----------|-----------|-------|
| EC2 t2.micro | 750 hrs/month | ~31 days continuous |
| EBS Storage | 30 GB | 8 GB used |
| Data Transfer Out | 1 GB/month | Very low for demo |
| Elastic IP | 1 free (when attached) | Recommended for stable URL |

> **Stop your EC2 instance when not in use** to conserve Free Tier hours.

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| App not accessible | Check Security Group has port 80 open |
| 502 Bad Gateway | `sudo systemctl status sms_spam` — check Gunicorn logs |
| Model not found | Run `python model/train_model.py` on EC2 |
| Permission denied (SSH) | `chmod 400 your-key.pem` |
| Port 5000 not responding | Use port 80 via Nginx, not direct 5000 |
