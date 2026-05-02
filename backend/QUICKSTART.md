# 🚀 AI DevOps Co-Pilot - Quick Start Guide

## ✅ Prerequisites

- Python 3.11 or higher
- pip (Python package manager)

## 📦 Installation

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env file (optional - defaults work for testing)
# For testing, keep USE_MOCK_SERVICES=true
```

## 🧪 Test the Services

Run the test script to verify all services are working:

```bash
python test_api.py
```

Expected output:
```
🧪 Testing AI DevOps Co-Pilot Services
============================================================

1️⃣  Testing IBM Bob Service (Code Analysis)
------------------------------------------------------------
✅ Bob Analysis Complete
   PR ID: PR-1247
   Files Changed: 1
   Critical Path Touched: True
   Missing Tests: True

2️⃣  Testing watsonx.ai Service (Risk Assessment)
------------------------------------------------------------
✅ Risk Assessment Complete
   Risk Score: 75/100
   Risk Level: HIGH
   Confidence: 85%

3️⃣  Testing Persona-Aware Explanations
------------------------------------------------------------
✅ Generated 4 Persona Explanations

4️⃣  Testing watsonx Orchestrate Service (Workflow)
------------------------------------------------------------
✅ Workflow Execution Complete
   Total Actions: 4
   Successful: 4

🎉 All Tests Passed!
```

## 🚀 Start the API Server

```bash
# Start with auto-reload (development)
python -m app.main

# Or use uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The server will start at: http://localhost:8000

## 📚 API Documentation

Once the server is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🧪 Test the API

### Health Check

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "app": "AI DevOps Co-Pilot",
  "version": "1.0.0"
}
```

### Test Webhook Endpoint

```bash
curl http://localhost:8000/webhook/test
```

Expected response:
```json
{
  "status": "ok",
  "message": "Webhook router is working",
  "mock_mode": true
}
```

### Simulate GitHub Webhook (Pull Request)

```bash
curl -X POST http://localhost:8000/webhook/github \
  -H "Content-Type: application/json" \
  -H "X-GitHub-Event: pull_request" \
  -d '{
    "action": "opened",
    "number": 1247,
    "pull_request": {
      "number": 1247,
      "title": "Add payment retry logic",
      "base": {
        "repo": {
          "full_name": "test-org/test-repo"
        }
      }
    }
  }'
```

Expected response:
```json
{
  "status": "accepted",
  "message": "PR #1247 queued for analysis",
  "action": "opened"
}
```

Check the server logs to see the full analysis pipeline in action!

## 📊 Understanding the Output

When a PR is analyzed, you'll see logs like:

```
INFO - Processing PR #1247 from test-org/test-repo
INFO - Step 1/4: Analyzing code with IBM Bob...
INFO - Bob analysis complete: 1 files analyzed
INFO - Step 2/4: Calculating risk score with watsonx.ai...
INFO - Risk assessment complete: HIGH (75/100)
INFO - Step 3/4: Generating persona-aware explanations...
INFO - Generated 4 persona explanations
INFO - Step 4/4: Executing HIGH risk workflow...
INFO - Workflow complete: 4/4 actions successful
INFO - ✅ PR #1247 analysis completed successfully
```

## 🎯 Risk Levels and Actions

| Risk Level | Score Range | Actions Triggered |
|------------|-------------|-------------------|
| **LOW** | 0-30 | Auto-approve comment |
| **MEDIUM** | 31-65 | 2 reviewers + Slack notification |
| **HIGH** | 66-85 | Deployment freeze + Jira ticket + Team alert |
| **CRITICAL** | 86-100 | PR block + Lead alert + SRE notification |

## 🔧 Configuration

Edit `.env` file to customize:

```bash
# Use mock services (recommended for testing)
USE_MOCK_SERVICES=true

# Risk scoring weights
RISK_WEIGHT_CRITICAL_PATH=30
RISK_WEIGHT_MISSING_TESTS=25
RISK_WEIGHT_CONFIG_CHANGED=20

# Risk thresholds
RISK_THRESHOLD_LOW=30
RISK_THRESHOLD_MEDIUM=65
RISK_THRESHOLD_HIGH=85
```

## 🐛 Troubleshooting

### Import Errors

```bash
# Make sure you're in the backend directory
cd backend

# Install dependencies again
pip install -r requirements.txt
```

### Port Already in Use

```bash
# Use a different port
uvicorn app.main:app --reload --port 8001
```

### Module Not Found

```bash
# Run from backend directory
cd backend
python -m app.main
```

## 📖 Next Steps

1. ✅ **Test the API** - Run `python test_api.py`
2. ✅ **Start the server** - Run `python -m app.main`
3. ✅ **Check API docs** - Visit http://localhost:8000/docs
4. 🔄 **Simulate webhooks** - Use curl commands above
5. 📊 **View logs** - Watch the analysis pipeline in action

## 🎓 Learn More

- [Architecture Documentation](../docs/architecture.md)
- [IBM Services Setup](../docs/ibm-services-setup.md)
- [Implementation Plan](../docs/implementation-plan.md)
- [Project Summary](../docs/project-summary.md)

## 🤝 Need Help?

- Check the logs for detailed error messages
- Review the API documentation at `/docs`
- Ensure all dependencies are installed
- Verify Python version (3.11+)

---

**Happy Testing! 🚀**