#!/bin/bash
# EC2 user-data for the BACKEND (app tier). Amazon Linux 2023.
# Edit DB_HOST and DB_PASS first. Copy backend/app.py to /opt/taskapp/ (or bake into an AMI).
DB_HOST="REPLACE_WITH_RDS_ENDPOINT"
DB_PASS="REPLACE_WITH_PASSWORD"

dnf install -y python3-pip mariadb105 git
mkdir -p /opt/taskapp && cd /opt/taskapp
# Put app.py here (scp, S3 copy, or git clone of your repo):
#   aws s3 cp s3://YOUR-BUCKET/backend/app.py /opt/taskapp/app.py
pip3 install flask pymysql cryptography gunicorn python-dotenv

cat > /etc/systemd/system/taskapp.service <<SVC
[Unit]
Description=Task App
After=network.target

[Service]
WorkingDirectory=/opt/taskapp
Environment=DB_HOST=${DB_HOST}
Environment=DB_USER=admin
Environment=DB_PASS=${DB_PASS}
Environment=DB_NAME=taskdb
ExecStart=/usr/local/bin/gunicorn -w 2 -b 0.0.0.0:5000 app:app
Restart=always

[Install]
WantedBy=multi-user.target
SVC

systemctl daemon-reload
systemctl enable --now taskapp
