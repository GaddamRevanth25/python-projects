#!/bin/bash
# =============================================================================
# deploy_aws.sh — Deploy SMS Spam Detector on AWS EC2 (Free Tier)
# Amazon Linux 2023 · t2.micro / t3.micro
#
# Run this script ON your EC2 instance after SSH-ing in:
#   chmod +x deploy_aws.sh && ./deploy_aws.sh
# =============================================================================

set -e

PROJECT_DIR="/home/ec2-user/sms_spam_project"
SERVICE_NAME="sms_spam"
PORT=8000

echo "============================================"
echo "  SMS Spam Detector — AWS EC2 Deployment"
echo "============================================"

# ── 1. System packages ───────────────────────────────────────────────────────
echo "[1/7] Installing system packages..."
sudo dnf update -y -q
sudo dnf install -y python3 python3-pip python3-devel git nginx -q

# ── 2. Upload project ─────────────────────────────────────────────────────────
echo "[2/7] Project should already be uploaded to $PROJECT_DIR"
echo "      (Use 'scp -r sms_spam_project ec2-user@<PUBLIC-IP>:~/' before running this)"
cd $PROJECT_DIR

# ── 3. Python virtual environment ────────────────────────────────────────────
echo "[3/7] Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

echo "[3/7] Installing Python dependencies..."
pip install --upgrade pip -q
pip install -r requirements.txt -q

# ── 4. NLTK data & train model ────────────────────────────────────────────────
echo "[4/7] Downloading NLTK data and training model..."
python3 -c "import nltk; nltk.download('stopwords', quiet=True)"
python3 model/train_model.py

# ── 5. Gunicorn systemd service ───────────────────────────────────────────────
echo "[5/7] Creating systemd service for Gunicorn..."
sudo tee /etc/systemd/system/${SERVICE_NAME}.service > /dev/null <<EOF
[Unit]
Description=SMS Spam Detection Flask App
After=network.target

[Service]
User=ec2-user
WorkingDirectory=$PROJECT_DIR
Environment="PATH=$PROJECT_DIR/venv/bin"
ExecStart=$PROJECT_DIR/venv/bin/gunicorn -w 2 -b 127.0.0.1:$PORT app:app
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable ${SERVICE_NAME}
sudo systemctl start ${SERVICE_NAME}
echo "   Gunicorn service started."

# ── 6. Nginx reverse proxy ────────────────────────────────────────────────────
echo "[6/7] Configuring Nginx reverse proxy..."
sudo tee /etc/nginx/conf.d/${SERVICE_NAME}.conf > /dev/null <<EOF
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass         http://127.0.0.1:$PORT;
        proxy_http_version 1.1;
        proxy_set_header   Host \$host;
        proxy_set_header   X-Real-IP \$remote_addr;
        proxy_set_header   X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_read_timeout 120;
    }

    location /static/ {
        alias $PROJECT_DIR/static/;
        expires 7d;
    }
}
EOF

sudo systemctl enable nginx
sudo systemctl restart nginx
echo "   Nginx configured and started."

# ── 7. Security group reminder ────────────────────────────────────────────────
echo "[7/7] Done!"
echo ""
echo "============================================"
echo "  IMPORTANT: AWS Security Group Settings"
echo "============================================"
echo "  In EC2 Console → Security Groups → Inbound Rules, add:"
echo "    Type: HTTP  | Port: 80  | Source: 0.0.0.0/0"
echo "    Type: HTTPS | Port: 443 | Source: 0.0.0.0/0"
echo "    Type: SSH   | Port: 22  | Source: Your IP"
echo ""
PUBLIC_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4 2>/dev/null || echo "<your-ec2-public-ip>")
echo "  Your app URL: http://$PUBLIC_IP"
echo "  Health check: http://$PUBLIC_IP/health"
echo "============================================"
