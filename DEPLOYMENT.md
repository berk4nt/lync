# AI DevOps Co-Pilot - Deployment Guide

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL 15+
- Redis 7+ (optional, falls back to in-memory cache)
- Docker & Docker Compose (for containerized deployment)

## 📦 Local Development Setup

### 1. Clone and Setup
```bash
git clone <repository-url>
cd ai-devops-copilot
```

### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Edit .env with your configuration
# Required: DATABASE_URL, GITHUB_WEBHOOK_SECRET
# Optional: REDIS_URL, SLACK_WEBHOOK_URL, JIRA_API_TOKEN
```

### 3. Database Setup
```bash
# Start PostgreSQL (if using Docker)
docker run -d \
  --name postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=ai_devops \
  -p 5432:5432 \
  postgres:15

# Database will be auto-initialized on first run
```

### 4. Start Backend
```bash
# Development mode with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 5. Dashboard Setup
```bash
cd dashboard

# Install dependencies
pip install -r requirements.txt

# Start dashboard
streamlit run app.py
```

### 6. Test the System
```bash
# Run demo scenarios
python demo/test_scenarios.py

# Run specific scenario
python demo/test_scenarios.py 4
```

## 🐳 Docker Deployment

### Using Docker Compose (Recommended)
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Rebuild after code changes
docker-compose up -d --build
```

Services will be available at:
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- PostgreSQL: localhost:5432
- Redis: localhost:6379

### Individual Docker Containers

#### Backend
```bash
cd backend
docker build -t ai-devops-backend .
docker run -d \
  --name ai-devops-backend \
  -p 8000:8000 \
  -e DATABASE_URL=postgresql+asyncpg://user:pass@host/db \
  ai-devops-backend
```

#### Dashboard
```bash
cd dashboard
docker build -t ai-devops-dashboard .
docker run -d \
  --name ai-devops-dashboard \
  -p 8501:8501 \
  ai-devops-dashboard
```

## ☁️ Cloud Deployment

### AWS Deployment

#### Using ECS (Elastic Container Service)
```bash
# 1. Push images to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

docker tag ai-devops-backend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/ai-devops-backend:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/ai-devops-backend:latest

# 2. Create ECS task definition
# 3. Create ECS service
# 4. Configure Application Load Balancer
```

#### Using Lambda (Serverless)
```bash
# Install Mangum for AWS Lambda
pip install mangum

# Update main.py to add Lambda handler
# Deploy using AWS SAM or Serverless Framework
```

### Azure Deployment

#### Using Azure Container Instances
```bash
# Create resource group
az group create --name ai-devops-rg --location eastus

# Create container
az container create \
  --resource-group ai-devops-rg \
  --name ai-devops-backend \
  --image <your-registry>/ai-devops-backend:latest \
  --dns-name-label ai-devops-api \
  --ports 8000
```

### Google Cloud Deployment

#### Using Cloud Run
```bash
# Build and push to GCR
gcloud builds submit --tag gcr.io/<project-id>/ai-devops-backend

# Deploy to Cloud Run
gcloud run deploy ai-devops-backend \
  --image gcr.io/<project-id>/ai-devops-backend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

## 🔧 Configuration

### Environment Variables

#### Required
```bash
# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/ai_devops

# GitHub
GITHUB_WEBHOOK_SECRET=your-webhook-secret
GITHUB_TOKEN=ghp_your_github_token
```

#### Optional
```bash
# Redis Cache
REDIS_URL=redis://localhost:6379/0

# Slack Integration
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
SLACK_BOT_TOKEN=xoxb-your-bot-token

# Jira Integration
JIRA_URL=https://your-domain.atlassian.net
JIRA_EMAIL=your-email@example.com
JIRA_API_TOKEN=your-jira-api-token

# IBM Services (when ready)
IBM_BOB_API_KEY=your-bob-api-key
IBM_WATSONX_API_KEY=your-watsonx-api-key
IBM_WATSONX_PROJECT_ID=your-project-id
IBM_ORCHESTRATE_API_KEY=your-orchestrate-api-key

# Application
DEBUG=false
USE_MOCK_SERVICES=true
LOG_LEVEL=INFO
```

### GitHub Webhook Setup

1. Go to your repository settings
2. Navigate to Webhooks → Add webhook
3. Set Payload URL: `https://your-domain.com/webhook/github`
4. Content type: `application/json`
5. Secret: Use the same value as `GITHUB_WEBHOOK_SECRET`
6. Events: Select "Pull requests"
7. Active: ✓

## 📊 Monitoring & Logging

### Application Logs
```bash
# View logs
tail -f backend/logs/app.log

# View error logs
tail -f backend/logs/error.log

# JSON structured logs for log aggregation
cat backend/logs/app.log | jq
```

### Health Checks
```bash
# Backend health
curl http://localhost:8000/health

# Expected response
{
  "status": "healthy",
  "app": "AI DevOps Co-Pilot",
  "version": "1.0.0"
}
```

### Metrics (Future Enhancement)
- Prometheus metrics endpoint: `/metrics`
- Grafana dashboard for visualization
- Alert rules for critical events

## 🔒 Security Considerations

### Production Checklist
- [ ] Change all default passwords
- [ ] Use strong webhook secrets
- [ ] Enable HTTPS/TLS
- [ ] Configure CORS properly (restrict origins)
- [ ] Use environment variables for secrets (never commit)
- [ ] Enable rate limiting
- [ ] Set up firewall rules
- [ ] Regular security updates
- [ ] Enable audit logging
- [ ] Use secrets management (AWS Secrets Manager, Azure Key Vault, etc.)

### SSL/TLS Setup
```bash
# Using Let's Encrypt with Certbot
certbot --nginx -d your-domain.com

# Or use a reverse proxy (nginx, traefik)
```

## 🔄 CI/CD Pipeline

### GitHub Actions Example
```yaml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Build and push Docker image
        run: |
          docker build -t ai-devops-backend ./backend
          docker push your-registry/ai-devops-backend:latest
      
      - name: Deploy to production
        run: |
          # Your deployment commands
```

## 📈 Scaling

### Horizontal Scaling
```bash
# Docker Compose
docker-compose up -d --scale backend=3

# Kubernetes
kubectl scale deployment ai-devops-backend --replicas=3
```

### Database Scaling
- Use connection pooling (already configured in SQLAlchemy)
- Consider read replicas for heavy read workloads
- Use database indexes for frequently queried fields

### Cache Scaling
- Redis Cluster for high availability
- Redis Sentinel for automatic failover

## 🐛 Troubleshooting

### Common Issues

#### Database Connection Error
```bash
# Check PostgreSQL is running
docker ps | grep postgres

# Test connection
psql -h localhost -U postgres -d ai_devops
```

#### Redis Connection Error
```bash
# Check Redis is running
docker ps | grep redis

# Test connection
redis-cli ping
```

#### Import Errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

#### Port Already in Use
```bash
# Find process using port 8000
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# Kill process
kill -9 <PID>
```

## 📞 Support

For issues or questions:
- Check the [README.md](README.md)
- Review [Architecture Documentation](docs/architecture.md)
- See [Implementation Plan](docs/implementation-plan.md)
- Open an issue on GitHub

---

Made with ❤️ using IBM Watson