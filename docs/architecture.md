# AWS Architecture

VPC 10.0.0.0/16 across two Availability Zones.

| Subnet   | CIDR        | AZ | Tier     | Type    |
|----------|-------------|----|----------|---------|
| public-1 | 10.0.1.0/24 | a  | Frontend | Public  |
| public-2 | 10.0.2.0/24 | b  | Frontend | Public  |
| app-1    | 10.0.3.0/24 | a  | Backend  | Private |
| app-2    | 10.0.4.0/24 | b  | Backend  | Private |
| db-1     | 10.0.5.0/24 | a  | Database | Private |
| db-2     | 10.0.6.0/24 | b  | Database | Private |

## Routing
- Public route table: 0.0.0.0/0 -> Internet Gateway
- App route table: 0.0.0.0/0 -> NAT Gateway (placed in public-1)
- DB route table: local only

## Security groups
| SG         | Inbound | Source     |
|------------|---------|------------|
| alb-web-sg | 80/443  | 0.0.0.0/0  |
| web-sg     | 80      | alb-web-sg |
| alb-app-sg | 80      | web-sg     |
| app-sg     | 5000    | alb-app-sg |
| db-sg      | 3306    | app-sg     |

## Load balancers
- Public ALB (public subnets) -> frontend target group, port 80
- Internal ALB (app subnets) -> backend target group, port 5000, health check /health

## RDS
MySQL 8.x, db.t3.micro, private, DB subnet group = db-1 + db-2, initial DB = taskdb.
