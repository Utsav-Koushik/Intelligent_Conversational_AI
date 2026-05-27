# AWS Deployment Guide – SmartCalc AI Platform

This document details the production deployment architecture and steps for hosting **SmartCalc AI** on Amazon Web Services (AWS) using **EC2**, **RDS (PostgreSQL)**, **ElastiCache (Redis)**, **S3**, and **Certbot/Nginx SSL**.

---

## 🏗️ Production Architecture on AWS

```text
[Internet Client] 
       │ (HTTPS - Port 443)
       ▼
[AWS Route 53 (DNS)]
       │
       ▼
[AWS EC2 Instance (Ubuntu 22.04 LTS)]
  ├── Nginx Container (Reverse Proxy, SSL termination)
  ├── Frontend Container (React static compilation build)
  ├── Backend Container (Django running via Gunicorn production WSGI)
  └── Celery Worker Container (Background calculations logger)
       │
       ├─── Writes static/media files ────► [Amazon S3 Bucket]
       ├─── Connects to database ─────────► [Amazon RDS PostgreSQL]
       └─── Connects to cache/broker ─────► [Amazon ElastiCache Redis]
```

---

## 📋 Step 1: AWS Services Configuration

### 1. Amazon RDS PostgreSQL
Create a PostgreSQL instance:
- **Engine**: PostgreSQL 15+
- **Template**: Dev/Test (or Production for multi-AZ)
- **DB Instance Class**: `db.t3.micro` or `db.t3.small`
- **Connectivity**: Private subnet, allow traffic on port `5432` only from the EC2 security group.

### 2. Amazon S3 static/media bucket
Create an S3 bucket for file storage:
- **Name**: `smartcalc-static-media`
- **Block Public Access**: Disable (to serve public assets/media files).
- **CORS Configuration**:
  ```json
  [
    {
      "AllowedHeaders": ["*"],
      "AllowedMethods": ["GET", "HEAD", "PUT", "POST"],
      "AllowedOrigins": ["*"],
      "ExposeHeaders": []
    }
  ]
  ```

### 3. Amazon EC2 Instance
Launch an EC2 instance:
- **AMI**: Ubuntu 22.04 LTS (HVM)
- **Instance Type**: `t3.medium` (recommended for running Django + React + Celery + Nginx)
- **Security Groups**:
  - Inbound HTTP (80) from Anywhere
  - Inbound HTTPS (443) from Anywhere
  - Inbound SSH (22) from your IP
  - Outbound: All traffic

---

## 🚀 Step 2: EC2 Instance Provisioning

1. SSH into your EC2 instance:
   ```bash
   ssh -i "your-key.pem" ubuntu@your-ec2-ip
   ```
2. Update system and install Docker & Docker Compose:
   ```bash
   sudo apt-get update && sudo apt-get upgrade -y
   sudo apt-get install -y docker.io docker-compose git curl
   sudo systemctl start docker
   sudo systemctl enable docker
   sudo usermod -aG docker ubuntu
   ```
3. Exit and log back in to apply Docker group privileges.

---

## 📁 Step 3: Code Deployment & Environment Settings

1. Clone your repository:
   ```bash
   git clone https://github.com/Utsav-Koushik/Intelligent_Conversational_AI.git
   cd Intelligent_Conversational_AI/smartcalc-ai
   ```
2. Create the production `.env` file:
   ```bash
   nano .env
   ```
3. Populate with production-ready credentials:
   ```env
   SECRET_KEY=generate-a-secure-random-64-character-string
   DEBUG=False
   
   # PostgreSQL RDS Configurations
   DB_NAME=smartcalc_db
   DB_USER=rds_master_username
   DB_PASSWORD=rds_secure_password
   DB_HOST=your-rds-endpoint.amazonaws.com
   DB_PORT=5432
   
   # ElastiCache Redis
   REDIS_URL=redis://your-elasticache-endpoint.amazonaws.com:6379/0
   CELERY_BROKER_URL=redis://your-elasticache-endpoint.amazonaws.com:6379/1
   CELERY_RESULT_BACKEND=redis://your-elasticache-endpoint.amazonaws.com:6379/2
   
   # S3 AWS Storage Integration
   AWS_ACCESS_KEY_ID=your-aws-access-key-id
   AWS_SECRET_ACCESS_KEY=your-aws-secret-access-key
   AWS_STORAGE_BUCKET_NAME=smartcalc-static-media
   
   # OpenAI (Optional)
   OPENAI_API_KEY=your-openai-api-key
   ```

---

## 🛡️ Step 4: SSL Certificate Setup (Certbot & Let's Encrypt)

To secure the application with HTTPS:
1. Point your domain (e.g. `smartcalc.example.com`) to the EC2 elastic IP.
2. Install Certbot on EC2:
   ```bash
   sudo apt-get install -y certbot python3-certbot-nginx
   ```
3. Request SSL credentials:
   ```bash
   sudo certbot certonly --standalone -d smartcalc.example.com
   ```
4. Bind Let's Encrypt certificates directly into the Nginx container:
   Update Nginx production configurations to map SSL paths:
   ```text
   /etc/letsencrypt/live/smartcalc.example.com/fullchain.pem
   /etc/letsencrypt/live/smartcalc.example.com/privkey.pem
   ```

---

## 🔄 Step 5: Run Production Containers

Run Docker Compose in production mode:
```bash
docker-compose -f docker-compose.yml up --build -d
```

Verify service telemetry logs:
```bash
docker-compose logs -f backend
docker-compose logs -f celery
```

---

## 🚀 Step 6: GitHub Actions CI/CD Configuration

To automate updates on merge to `main`:
1. Add AWS variables to GitHub repository secrets:
   - `EC2_SSH_KEY`: Private key (.pem) of the EC2 instance.
   - `EC2_IP`: Public IP or domain of your EC2.
   - `EC2_USER`: `ubuntu`
2. Create a CD step in `.github/workflows/ci.yml` that SSHes into the server, pulls the repository, and triggers rebuilds:
   ```yaml
   deploy:
     runs-on: ubuntu-latest
     needs: [docker-build]
     steps:
       - name: SSH and deploy
         uses: appleboy/ssh-action@master
         with:
           host: ${{ secrets.EC2_IP }}
           username: ${{ secrets.EC2_USER }}
           key: ${{ secrets.EC2_SSH_KEY }}
           script: |
             cd Intelligent_Conversational_AI/smartcalc-ai
             git pull origin main
             docker-compose down
             docker-compose -f docker-compose.yml up --build -d
   ```
