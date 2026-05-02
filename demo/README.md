# AI DevOps Co-Pilot - Demo Scenarios

This directory contains demo scenarios to test the AI DevOps Co-Pilot system.

## Prerequisites

1. **Backend Running**: Make sure the FastAPI backend is running
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

2. **Install Dependencies**: Install httpx for making API calls
   ```bash
   pip install httpx
   ```

## Running Demo Scenarios

### Run All Scenarios
```bash
python demo/test_scenarios.py
```

This will run all 5 scenarios sequentially:
1. **LOW RISK** - Documentation update
2. **MEDIUM RISK** - Utility function with tests
3. **HIGH RISK** - Authentication service refactor
4. **CRITICAL RISK** - Payment service without tests
5. **EDGE CASE** - Multiple services impact

### Run Single Scenario
```bash
python demo/test_scenarios.py 1  # Run scenario 1
python demo/test_scenarios.py 4  # Run scenario 4
```

## Scenario Details

### Scenario 1: LOW RISK (Score: ~15)
- **PR**: Documentation update
- **Files**: README.md
- **Risk Indicators**: None
- **Expected Actions**:
  - ✅ Slack notification to team channel

### Scenario 2: MEDIUM RISK (Score: ~40)
- **PR**: Add structured logging utility
- **Files**: logger.js + test file
- **Risk Indicators**: None (has tests)
- **Expected Actions**:
  - ✅ Slack notification
  - ✅ Jira ticket created

### Scenario 3: HIGH RISK (Score: ~65)
- **PR**: JWT token validation refactor
- **Files**: authService.js
- **Risk Indicators**: Critical path touched
- **Expected Actions**:
  - ✅ Slack alert
  - ✅ Jira ticket created
  - ✅ Senior developer review requested

### Scenario 4: CRITICAL RISK (Score: ~78)
- **PR**: Payment retry logic + env variable
- **Files**: paymentService.js + production.yml
- **Risk Indicators**:
  - ❌ Critical path touched
  - ❌ Missing tests
  - ❌ Config changed
  - ❌ Environment variable: PAYMENT_GATEWAY_URL
- **Expected Actions**:
  - ✅ Slack alert to #critical-alerts
  - ✅ Jira ticket created (High Priority)
  - ✅ Senior developer review requested
  - ⏸️ Deployment freeze activated
  - 📧 Engineering manager notified

### Scenario 5: EDGE CASE (Score: ~60)
- **PR**: Update shared API client library
- **Files**: Multiple files across services
- **Risk Indicators**: High dependency impact (11 transitive dependencies)
- **Expected Actions**:
  - ✅ Slack alert
  - ✅ Jira ticket created
  - ✅ Senior developer review requested

## Expected Output

Each scenario will display:
- PR details (number, title, author)
- API response status
- Expected analysis results
- Risk score and level
- Triggered actions

Example output:
```
================================================================================
SCENARIO 4: CRITICAL RISK - Payment Service Without Tests
================================================================================

📝 PR #1004: feat: Add payment retry logic with new env variable
👤 Author: junior-dev

🚀 Sending webhook...

✅ Response Status: 200
📊 Response: {
  "status": "accepted",
  "message": "PR #1004 queued for analysis",
  "action": "opened"
}

📋 Expected Analysis:
  - Risk Score: ~78
  - Risk Level: CRITICAL
  - Files Changed: 2 (paymentService.js + config)
  - Critical Path: YES
  - Missing Tests: YES
  - Config Changed: YES
  - Env Variable: PAYMENT_GATEWAY_URL
  - Actions: Slack alert + Jira + Senior review + Deployment freeze + Manager notification
```

## Monitoring Results

### 1. Backend Logs
Check the backend terminal for detailed analysis pipeline logs:
```
INFO - Processing PR #1004 from demo-org/demo-repo
INFO - Step 1/4: Analyzing code with IBM Bob...
INFO - Bob analysis complete: 2 files analyzed
INFO - Step 2/4: Calculating risk score with watsonx.ai...
INFO - Risk assessment complete: CRITICAL (78/100)
INFO - Step 3/4: Generating persona-aware explanations...
INFO - Generated 4 persona explanations
INFO - Step 4/4: Executing CRITICAL risk workflow...
INFO - Workflow complete: 5/5 actions successful
INFO - ✅ PR #1004 analysis completed successfully
```

### 2. Streamlit Dashboard
Open the dashboard to visualize results:
```bash
cd dashboard
streamlit run app.py
```

Navigate to:
- **Dashboard**: See real-time metrics and charts
- **PR Analysis**: View detailed analysis for each PR
- **Settings**: Configure thresholds and notifications

### 3. Integration Logs
If Slack/Jira are configured, check:
- Slack channels for notifications
- Jira for created tickets
- GitHub for PR comments and status checks

## Troubleshooting

### API Not Available
```
❌ API is not available: Connection refused
```
**Solution**: Start the backend first
```bash
cd backend
uvicorn app.main:app --reload
```

### Import Errors
```
ModuleNotFoundError: No module named 'httpx'
```
**Solution**: Install dependencies
```bash
pip install httpx
```

### Database Errors
If you see database connection errors, make sure PostgreSQL is running:
```bash
docker-compose up -d postgres
```

## Next Steps

After running the demos:

1. **Review Logs**: Check backend logs for the complete analysis pipeline
2. **Explore Dashboard**: Open Streamlit dashboard to visualize results
3. **Test Integrations**: Configure Slack/Jira and test real notifications
4. **Customize Scenarios**: Modify `test_scenarios.py` to create your own test cases
5. **Production Setup**: Follow `docs/ibm-services-setup.md` to connect real IBM services

## Custom Scenarios

You can create custom scenarios by modifying the payload:

```python
payload = {
    "action": "opened",
    "pull_request": {
        "number": 9999,
        "title": "Your custom PR title",
        "user": {"login": "your-username"},
        "html_url": "https://github.com/org/repo/pull/9999",
        "created_at": datetime.utcnow().isoformat() + "Z",
        "base": {
            "repo": {"full_name": "your-org/your-repo"}
        }
    }
}
```

The risk score is calculated based on the PR number modulo 4:
- `PR % 4 == 0`: CRITICAL risk (payment service scenario)
- `PR % 4 == 1`: HIGH risk (auth service scenario)
- `PR % 4 == 2`: MEDIUM risk (utility function scenario)
- `PR % 4 == 3`: LOW risk (documentation scenario)

## Support

For issues or questions:
- Check the main [README.md](../README.md)
- Review [Architecture Documentation](../docs/architecture.md)
- See [Implementation Plan](../docs/implementation-plan.md)

---

Made with ❤️ using IBM Watson