# AWS 3-Tier Project: Task Manager

```
aws-3tier-project/
├── frontend/     HTML + CSS + JS, served by Nginx (web tier)
├── backend/      Flask REST API (app tier)
├── database/     MySQL schema + seed data (database tier)
├── deploy/       EC2 user-data scripts for AWS
├── docs/         Architecture and network plan
└── docker-compose.yml   Run everything locally
```

Flow: Browser -> Public ALB -> Nginx (frontend) -> Internal ALB -> Flask (backend) -> RDS MySQL

## API
| Method | Path             | Body              | Purpose        |
|--------|------------------|-------------------|----------------|
| GET    | /api/tasks       |                   | List tasks     |
| POST   | /api/tasks       | {"title": "..."}  | Create task    |
| PUT    | /api/tasks/<id>  | {"done": true}    | Mark done      |
| DELETE | /api/tasks/<id>  |                   | Delete task    |
| GET    | /health          |                   | Health check   |

## 1. Test locally first (needs Docker)
```
docker compose up --build
```
Open http://localhost:8080

## 2. Deploy on AWS
1. Build the network and security groups (docs/architecture.md)
2. Create RDS MySQL (private, db-sg). Load the schema from a backend instance:
   `mysql -h <rds-endpoint> -u admin -p < database/schema.sql`
3. Launch a backend EC2 in a private app subnet. Put backend/app.py on it and run deploy/backend-user-data.sh
4. Create the internal ALB (target port 5000, health check /health)
5. Create an AMI + Launch Template + Auto Scaling Group for the backend (min 2)
6. Launch a frontend EC2 in a public subnet. Copy the frontend files, set the internal ALB DNS in
   frontend/nginx.aws.conf, and run deploy/frontend-user-data.sh
7. Create the public ALB (target port 80), then an AMI + Launch Template + Auto Scaling Group (min 2)
8. Open the public ALB DNS name in your browser

## Settings file
`backend/config.env` holds DB_HOST, DB_USER, DB_PASS, DB_NAME. The backend loads it automatically.
Docker Compose overrides these values, so you only edit config.env for AWS or manual runs.

## Cleanup
Delete in order: ASGs -> ALBs/target groups -> RDS -> NAT Gateway -> Elastic IP -> VPC

## Tips
- Store the DB password in AWS Secrets Manager for production
- Add HTTPS with ACM + Route 53
- Use SSM Session Manager instead of SSH
