#!/bin/bash
# EC2 user-data for the FRONTEND (web tier). Amazon Linux 2023.
# Copy frontend/index.html, style.css, app.js to /usr/share/nginx/html/
# and frontend/nginx.aws.conf to /etc/nginx/conf.d/default.conf (edit the ALB DNS in it).
dnf install -y nginx
# Example (if files are in S3):
#   aws s3 cp s3://YOUR-BUCKET/frontend/ /usr/share/nginx/html/ --recursive --exclude "nginx*"
#   aws s3 cp s3://YOUR-BUCKET/frontend/nginx.aws.conf /etc/nginx/conf.d/default.conf
systemctl enable --now nginx
