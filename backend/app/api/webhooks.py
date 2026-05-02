"""
GitHub webhook handler
"""
from fastapi import APIRouter, Request, HTTPException, BackgroundTasks, Header
from typing import Optional
import hmac
import hashlib
import logging

from app.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)


def verify_github_signature(payload: bytes, signature: str) -> bool:
    """
    Verify GitHub webhook signature
    
    Args:
        payload: Raw request body
        signature: X-Hub-Signature-256 header value
        
    Returns:
        True if signature is valid, False otherwise
    """
    if not settings.GITHUB_WEBHOOK_SECRET:
        logger.warning("GitHub webhook secret not configured, skipping signature verification")
        return True
    
    if not signature:
        return False
    
    # GitHub sends signature as "sha256=<hash>"
    if not signature.startswith("sha256="):
        return False
    
    expected_signature = signature.split("=")[1]
    
    # Calculate HMAC
    mac = hmac.new(
        settings.GITHUB_WEBHOOK_SECRET.encode(),
        msg=payload,
        digestmod=hashlib.sha256
    )
    calculated_signature = mac.hexdigest()
    
    # Constant-time comparison
    return hmac.compare_digest(calculated_signature, expected_signature)


async def process_pull_request(pr_data: dict):
    """
    Background task to process pull request
    
    Args:
        pr_data: Pull request data from GitHub webhook
    """
    from app.services import BobService, WatsonxService, OrchestrateService
    from app.db import async_session
    from app.db.models import PullRequest, PRAnalysis, RiskIndicator, PersonaExplanation, WorkflowAction
    from datetime import datetime
    
    pr_number = pr_data.get("number", 0)
    repository = pr_data.get("base", {}).get("repo", {}).get("full_name", "unknown/repo")
    
    logger.info(f"Processing PR #{pr_number} from {repository}")
    
    try:
        # Step 1: Get PR diff (mock for now - would fetch from GitHub API)
        diff = await fetch_pr_diff(pr_data)
        
        # Step 2: Call Bob service for code analysis
        logger.info(f"Step 1/4: Analyzing code with IBM Bob...")
        bob_service = BobService()
        bob_result = await bob_service.analyze_pr(diff, pr_number, repository)
        logger.info(f"Bob analysis complete: {len(bob_result.changed_files)} files analyzed")
        
        # Step 3: Call watsonx.ai for risk scoring
        logger.info(f"Step 2/4: Calculating risk score with watsonx.ai...")
        watsonx_service = WatsonxService()
        risk_assessment = await watsonx_service.calculate_risk_score(bob_result)
        logger.info(f"Risk assessment complete: {risk_assessment.risk_level} ({risk_assessment.risk_score}/100)")
        
        # Step 4: Generate persona explanations
        logger.info(f"Step 3/4: Generating persona-aware explanations...")
        persona_explanations = await watsonx_service.generate_persona_explanations(
            bob_result,
            risk_assessment
        )
        logger.info(f"Generated {len(persona_explanations)} persona explanations")
        
        # Step 5: Call Orchestrate for workflow execution
        logger.info(f"Step 4/4: Executing {risk_assessment.risk_level} risk workflow...")
        orchestrate_service = OrchestrateService()
        workflow_result = await orchestrate_service.execute_workflow(
            risk_assessment,
            pr_data
        )
        logger.info(f"Workflow complete: {workflow_result.successful_actions}/{workflow_result.total_actions} actions successful")
        
        # Step 6: Store results in database
        logger.info(f"Step 5/5: Storing analysis results in database...")
        async with async_session() as session:
            # Create or update PR record
            pr_record = PullRequest(
                pr_number=pr_number,
                repository=repository,
                title=pr_data.get("title", ""),
                author=pr_data.get("user", {}).get("login", "unknown"),
                url=pr_data.get("html_url", ""),
                status="analyzed",
                created_at=datetime.fromisoformat(pr_data.get("created_at", datetime.utcnow().isoformat()).replace("Z", "+00:00"))
            )
            session.add(pr_record)
            await session.flush()
            
            # Create analysis record
            analysis_record = PRAnalysis(
                pull_request_id=pr_record.id,
                risk_score=risk_assessment.risk_score,
                risk_level=risk_assessment.risk_level,
                confidence=risk_assessment.confidence,
                files_changed=len(bob_result.changed_files),
                lines_added=sum(f.lines_added for f in bob_result.changed_files),
                lines_deleted=sum(f.lines_removed for f in bob_result.changed_files),
                analysis_data={
                    "bob_result": bob_result.model_dump(),
                    "risk_assessment": risk_assessment.model_dump()
                }
            )
            session.add(analysis_record)
            await session.flush()
            
            # Store risk indicators (from RiskIndicators model fields)
            risk_ind = bob_result.risk_indicators
            if risk_ind.critical_path_touched:
                session.add(RiskIndicator(
                    analysis_id=analysis_record.id,
                    indicator_type="critical_path",
                    severity="high",
                    description="Critical business logic path touched"
                ))
            if risk_ind.missing_tests:
                session.add(RiskIndicator(
                    analysis_id=analysis_record.id,
                    indicator_type="missing_tests",
                    severity="medium",
                    description="Changes made without corresponding tests"
                ))
            if risk_ind.config_changed:
                session.add(RiskIndicator(
                    analysis_id=analysis_record.id,
                    indicator_type="config_change",
                    severity="medium",
                    description="Configuration files modified"
                ))
            for env_var in risk_ind.env_variable_changed:
                session.add(RiskIndicator(
                    analysis_id=analysis_record.id,
                    indicator_type="env_variable",
                    severity="high",
                    description=f"Environment variable changed: {env_var}"
                ))
            
            # Store persona explanations
            for persona_exp in persona_explanations:
                persona_record = PersonaExplanation(
                    analysis_id=analysis_record.id,
                    persona_type=persona_exp.persona,
                    summary=persona_exp.explanation,
                    key_points=persona_exp.action_items,
                    recommendations=persona_exp.action_items,
                    tone=persona_exp.persona
                )
                session.add(persona_record)
            
            # Store workflow actions
            for action in workflow_result.actions_triggered:
                workflow_action = WorkflowAction(
                    analysis_id=analysis_record.id,
                    action_type=action.action_type,
                    status=action.action_status,
                    details=action.action_data,
                    error_message=action.error_message
                )
                session.add(workflow_action)
            
            await session.commit()
            logger.info(f"Database storage complete: PR #{pr_number} analysis saved")
        
        logger.info(f"✅ PR #{pr_number} analysis completed successfully")
        logger.info(f"Summary: {risk_assessment.risk_level} risk, {workflow_result.total_actions} actions triggered")
        
    except Exception as e:
        logger.error(f"❌ Error processing PR #{pr_number}: {e}", exc_info=True)


async def fetch_pr_diff(pr_data: dict) -> str:
    """
    Fetch PR diff from GitHub API
    For now, returns a mock diff for testing
    
    Args:
        pr_data: Pull request data
        
    Returns:
        Git diff content
    """
    # TODO: Implement real GitHub API call
    # For now, return a mock diff based on PR data
    
    pr_number = pr_data.get("number", 1)
    
    # Mock diff - simulates different scenarios based on PR number
    if pr_number % 4 == 0:
        # Critical risk scenario
        return """diff --git a/src/services/paymentService.js b/src/services/paymentService.js
index 1234567..abcdefg 100644
--- a/src/services/paymentService.js
+++ b/src/services/paymentService.js
@@ -10,6 +10,15 @@ const processPayment = async (orderId, amount) => {
+  // New retry logic without tests
+  const maxRetries = process.env.MAX_PAYMENT_RETRIES || 3;
+  for (let i = 0; i < maxRetries; i++) {
+    try {
+      return await gateway.charge(amount);
+    } catch (error) {
+      if (i === maxRetries - 1) throw error;
+    }
+  }
 };
 
diff --git a/config/production.yml b/config/production.yml
index 2345678..bcdefgh 100644
--- a/config/production.yml
+++ b/config/production.yml
@@ -5,3 +5,4 @@ database:
+payment_gateway_url: ${PAYMENT_GATEWAY_URL}
"""
    elif pr_number % 4 == 1:
        # High risk scenario
        return """diff --git a/src/services/authService.js b/src/services/authService.js
index 3456789..cdefghi 100644
--- a/src/services/authService.js
+++ b/src/services/authService.js
@@ -20,5 +20,10 @@ const validateToken = (token) => {
+  // Refactored token validation
+  const decoded = jwt.verify(token, process.env.JWT_SECRET);
+  return decoded.userId;
 };
"""
    elif pr_number % 4 == 2:
        # Medium risk scenario
        return """diff --git a/src/utils/logger.js b/src/utils/logger.js
index 4567890..defghij 100644
--- a/src/utils/logger.js
+++ b/src/utils/logger.js
@@ -5,3 +5,8 @@ const log = (message) => {
+  // Added structured logging
+  console.log(JSON.stringify({
+    timestamp: new Date().toISOString(),
+    message: message
+  }));
 };
 
diff --git a/tests/utils/logger.test.js b/tests/utils/logger.test.js
new file mode 100644
index 0000000..0000000
--- /dev/null
+++ b/tests/utils/logger.test.js
@@ -0,0 +1,10 @@
+describe('Logger', () => {
+  it('should log structured messages', () => {
+    // Test implementation
+  });
+});
"""
    else:
        # Low risk scenario
        return """diff --git a/README.md b/README.md
index 5678901..efghijk 100644
--- a/README.md
+++ b/README.md
@@ -10,3 +10,5 @@ AI DevOps Co-Pilot
 ## Installation
 
+Run `npm install` to install dependencies.
+
"""


@router.post("/github")
async def github_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    x_github_event: Optional[str] = Header(None),
    x_hub_signature_256: Optional[str] = Header(None)
):
    """
    GitHub webhook endpoint
    
    Handles pull_request events and triggers analysis pipeline
    """
    # Get raw body for signature verification
    body = await request.body()
    
    # Verify signature
    if not verify_github_signature(body, x_hub_signature_256 or ""):
        logger.warning("Invalid GitHub webhook signature")
        raise HTTPException(status_code=401, detail="Invalid signature")
    
    # Parse JSON
    try:
        payload = await request.json()
    except Exception as e:
        logger.error(f"Failed to parse webhook payload: {e}")
        raise HTTPException(status_code=400, detail="Invalid JSON payload")
    
    # Log event
    logger.info(f"Received GitHub webhook: {x_github_event}")
    
    # Handle pull_request events
    if x_github_event == "pull_request":
        action = payload.get("action")
        
        # Process on opened or synchronized (updated)
        if action in ["opened", "synchronize"]:
            pr_data = payload.get("pull_request", {})
            
            # Queue background task
            background_tasks.add_task(process_pull_request, pr_data)
            
            return {
                "status": "accepted",
                "message": f"PR #{pr_data.get('number')} queued for analysis",
                "action": action
            }
        else:
            return {
                "status": "ignored",
                "message": f"Action '{action}' not processed",
                "action": action
            }
    
    # Ping event (GitHub sends this when webhook is first configured)
    elif x_github_event == "ping":
        return {
            "status": "ok",
            "message": "Webhook configured successfully"
        }
    
    # Other events
    else:
        return {
            "status": "ignored",
            "message": f"Event '{x_github_event}' not processed"
        }


@router.get("/test")
async def test_webhook():
    """Test endpoint to verify webhook router is working"""
    return {
        "status": "ok",
        "message": "Webhook router is working",
        "mock_mode": settings.USE_MOCK_SERVICES
    }

# Made with Bob
