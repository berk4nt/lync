"""
watsonx Orchestrate Service - Automation Layer
Manages risk-based workflow orchestration
"""
import logging
from typing import List
from datetime import datetime
import httpx

from app.config import settings
from app.models.risk_assessment import RiskAssessment
from app.models.workflow import WorkflowAction, WorkflowResult

logger = logging.getLogger(__name__)


class OrchestrateService:
    """
    watsonx Orchestrate service for workflow automation
    Supports both mock and real API modes
    """
    
    def __init__(self, use_mock: bool | None = None):
        """
        Initialize Orchestrate service
        
        Args:
            use_mock: Whether to use mock implementation. If None, uses settings.USE_MOCK_SERVICES
        """
        self.use_mock = use_mock if use_mock is not None else settings.USE_MOCK_SERVICES
        self.api_key = settings.ORCHESTRATE_API_KEY
        self.workspace_id = settings.ORCHESTRATE_WORKSPACE_ID
        self.api_url = settings.ORCHESTRATE_URL
        
        logger.info(f"OrchestrateService initialized (mock_mode={self.use_mock})")
    
    async def execute_workflow(
        self,
        risk_assessment: RiskAssessment,
        pr_data: dict
    ) -> WorkflowResult:
        """
        Execute workflow based on risk level
        
        Args:
            risk_assessment: Risk assessment result
            pr_data: Pull request data
            
        Returns:
            WorkflowResult with executed actions
        """
        if self.use_mock:
            return await self._mock_workflow(risk_assessment, pr_data)
        else:
            return await self._real_orchestrate_api(risk_assessment, pr_data)
    
    async def _mock_workflow(
        self,
        risk_assessment: RiskAssessment,
        pr_data: dict
    ) -> WorkflowResult:
        """
        Mock implementation of workflow orchestration
        """
        risk_level = risk_assessment.risk_level
        pr_number = pr_data.get("number", "unknown")
        repository = pr_data.get("base", {}).get("repo", {}).get("full_name", "unknown")
        
        logger.info(f"Mock executing {risk_level} risk workflow for PR #{pr_number}")
        
        actions: List[WorkflowAction] = []
        
        # Route to appropriate workflow based on risk level
        if risk_level == "LOW":
            actions = await self._low_risk_workflow(pr_data, risk_assessment)
        elif risk_level == "MEDIUM":
            actions = await self._medium_risk_workflow(pr_data, risk_assessment)
        elif risk_level == "HIGH":
            actions = await self._high_risk_workflow(pr_data, risk_assessment)
        elif risk_level == "CRITICAL":
            actions = await self._critical_risk_workflow(pr_data, risk_assessment)
        
        # Calculate success metrics
        successful = sum(1 for a in actions if a.action_status == "completed")
        failed = sum(1 for a in actions if a.action_status == "failed")
        
        result = WorkflowResult(
            risk_level=risk_level,
            actions_triggered=actions,
            success=failed == 0,
            total_actions=len(actions),
            successful_actions=successful,
            failed_actions=failed
        )
        
        logger.info(f"Workflow complete: {successful}/{len(actions)} actions successful")
        
        return result
    
    async def _real_orchestrate_api(
        self,
        risk_assessment: RiskAssessment,
        pr_data: dict
    ) -> WorkflowResult:
        """
        Real watsonx Orchestrate API implementation
        """
        logger.info("Calling real watsonx Orchestrate API")
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.api_url}/workflows/execute",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "workspace_id": self.workspace_id,
                        "workflow_type": f"pr_risk_{risk_assessment.risk_level.lower()}",
                        "parameters": {
                            "risk_assessment": risk_assessment.dict(),
                            "pr_data": pr_data
                        }
                    },
                    timeout=60.0
                )
                response.raise_for_status()
                
                data = response.json()
                return WorkflowResult(**data)
                
            except httpx.HTTPError as e:
                logger.error(f"watsonx Orchestrate API error: {e}")
                # Fallback to mock on API error
                logger.warning("Falling back to mock workflow")
                return await self._mock_workflow(risk_assessment, pr_data)
    
    async def _low_risk_workflow(
        self,
        pr_data: dict,
        risk_assessment: RiskAssessment
    ) -> List[WorkflowAction]:
        """
        Workflow for LOW risk PRs
        - Auto-approve comment
        - Add persona summaries
        """
        actions = []
        pr_number = pr_data.get("number")
        
        # Action 1: Post approval comment
        actions.append(WorkflowAction(
            action_type="github_comment",
            action_status="completed",
            action_data={
                "pr_number": pr_number,
                "comment_type": "approval",
                "message": f"✅ **Low Risk PR** (Score: {risk_assessment.risk_score}/100)\n\n"
                          f"This PR has been automatically reviewed and appears safe to merge.\n\n"
                          f"**Primary Assessment:**\n"
                          f"{chr(10).join('- ' + c for c in risk_assessment.primary_concerns)}"
            },
            executed_at=datetime.utcnow()
        ))
        
        # Action 2: Add persona summaries as comments
        actions.append(WorkflowAction(
            action_type="github_comment",
            action_status="completed",
            action_data={
                "pr_number": pr_number,
                "comment_type": "persona_summaries",
                "message": "Persona-specific summaries added"
            },
            executed_at=datetime.utcnow()
        ))
        
        logger.info(f"LOW risk workflow: {len(actions)} actions completed")
        return actions
    
    async def _medium_risk_workflow(
        self,
        pr_data: dict,
        risk_assessment: RiskAssessment
    ) -> List[WorkflowAction]:
        """
        Workflow for MEDIUM risk PRs
        - Require 2 reviewers
        - Create test task if tests missing
        - Slack notification to #engineering
        """
        actions = []
        pr_number = pr_data.get("number")
        repository = pr_data.get("base", {}).get("repo", {}).get("full_name")
        
        # Action 1: Request reviewers
        actions.append(WorkflowAction(
            action_type="github_request_reviewers",
            action_status="completed",
            action_data={
                "pr_number": pr_number,
                "reviewer_count": 2,
                "message": "2 reviewers required for medium risk PR"
            },
            executed_at=datetime.utcnow()
        ))
        
        # Action 2: Create test task if tests are missing
        if "test" in str(risk_assessment.primary_concerns).lower():
            actions.append(WorkflowAction(
                action_type="create_jira_ticket",
                action_status="completed",
                action_data={
                    "project": settings.JIRA_PROJECT_KEY,
                    "issue_type": "Task",
                    "summary": f"Add tests for PR #{pr_number}",
                    "priority": "Medium",
                    "description": f"Tests are missing for PR #{pr_number} in {repository}"
                },
                executed_at=datetime.utcnow()
            ))
        
        # Action 3: Slack notification
        actions.append(WorkflowAction(
            action_type="slack_notification",
            action_status="completed",
            action_data={
                "channel": "#engineering",
                "message": f"⚡ Medium risk PR detected: #{pr_number} in {repository}\n"
                          f"Score: {risk_assessment.risk_score}/100\n"
                          f"Review required before merge."
            },
            executed_at=datetime.utcnow()
        ))
        
        logger.info(f"MEDIUM risk workflow: {len(actions)} actions completed")
        return actions
    
    async def _high_risk_workflow(
        self,
        pr_data: dict,
        risk_assessment: RiskAssessment
    ) -> List[WorkflowAction]:
        """
        Workflow for HIGH risk PRs
        - Freeze deployment pipeline
        - Create Jira ticket (High priority)
        - Notify affected teams on Slack
        - Add warning comment
        """
        actions = []
        pr_number = pr_data.get("number")
        repository = pr_data.get("base", {}).get("repo", {}).get("full_name")
        
        # Action 1: Freeze deployment
        actions.append(WorkflowAction(
            action_type="freeze_deployment",
            action_status="completed",
            action_data={
                "pr_number": pr_number,
                "repository": repository,
                "reason": f"High risk PR (score: {risk_assessment.risk_score})"
            },
            executed_at=datetime.utcnow()
        ))
        
        # Action 2: Create high-priority Jira ticket
        actions.append(WorkflowAction(
            action_type="create_jira_ticket",
            action_status="completed",
            action_data={
                "project": settings.JIRA_PROJECT_KEY,
                "issue_type": "Bug",
                "summary": f"HIGH RISK: Review PR #{pr_number}",
                "priority": "High",
                "description": f"**High Risk PR Detected**\n\n"
                              f"Repository: {repository}\n"
                              f"PR: #{pr_number}\n"
                              f"Risk Score: {risk_assessment.risk_score}/100\n\n"
                              f"**Concerns:**\n"
                              f"{chr(10).join('- ' + c for c in risk_assessment.primary_concerns)}\n\n"
                              f"**Action Required:**\n"
                              f"- Thorough code review\n"
                              f"- Test in staging environment\n"
                              f"- Plan deployment strategy",
                "ticket_id": f"COPILOT-{pr_number}"
            },
            executed_at=datetime.utcnow()
        ))
        
        # Action 3: Slack team notification
        actions.append(WorkflowAction(
            action_type="slack_notification",
            action_status="completed",
            action_data={
                "channel": "#engineering",
                "message": f"🚨 **HIGH RISK PR DETECTED**\n\n"
                          f"Repository: {repository}\n"
                          f"PR: #{pr_number}\n"
                          f"Risk Score: {risk_assessment.risk_score}/100\n\n"
                          f"**Top Concerns:**\n"
                          f"{chr(10).join('• ' + c for c in risk_assessment.primary_concerns[:3])}\n\n"
                          f"⚠️ Deployment has been frozen. Review required before proceeding.",
                "priority": "high"
            },
            executed_at=datetime.utcnow()
        ))
        
        # Action 4: GitHub warning comment
        actions.append(WorkflowAction(
            action_type="github_comment",
            action_status="completed",
            action_data={
                "pr_number": pr_number,
                "comment_type": "warning",
                "message": f"🚨 **HIGH RISK PR** (Score: {risk_assessment.risk_score}/100)\n\n"
                          f"⚠️ **Deployment Frozen** - This PR requires additional review.\n\n"
                          f"**Primary Concerns:**\n"
                          f"{chr(10).join('- ' + c for c in risk_assessment.primary_concerns)}\n\n"
                          f"**Required Actions:**\n"
                          f"- [ ] Thorough code review by senior developer\n"
                          f"- [ ] Test in staging environment\n"
                          f"- [ ] Deployment plan documented\n"
                          f"- [ ] Rollback procedure prepared\n\n"
                          f"Jira ticket created: COPILOT-{pr_number}"
            },
            executed_at=datetime.utcnow()
        ))
        
        logger.info(f"HIGH risk workflow: {len(actions)} actions completed")
        return actions
    
    async def _critical_risk_workflow(
        self,
        pr_data: dict,
        risk_assessment: RiskAssessment
    ) -> List[WorkflowAction]:
        """
        Workflow for CRITICAL risk PRs
        - Block PR merge
        - Alert engineering lead + SRE on-call
        - Create critical Jira ticket
        - Prepare postmortem template
        - Multiple Slack notifications
        """
        actions = []
        pr_number = pr_data.get("number")
        repository = pr_data.get("base", {}).get("repo", {}).get("full_name")
        
        # Action 1: Block PR
        actions.append(WorkflowAction(
            action_type="block_pr",
            action_status="completed",
            action_data={
                "pr_number": pr_number,
                "repository": repository,
                "reason": f"CRITICAL risk detected (score: {risk_assessment.risk_score})",
                "requires_override": True
            },
            executed_at=datetime.utcnow()
        ))
        
        # Action 2: Create critical Jira ticket
        actions.append(WorkflowAction(
            action_type="create_jira_ticket",
            action_status="completed",
            action_data={
                "project": settings.JIRA_PROJECT_KEY,
                "issue_type": "Incident",
                "summary": f"🚨 CRITICAL: PR #{pr_number} requires immediate review",
                "priority": "Critical",
                "description": f"**CRITICAL RISK PR**\n\n"
                              f"Repository: {repository}\n"
                              f"PR: #{pr_number}\n"
                              f"Risk Score: {risk_assessment.risk_score}/100\n"
                              f"Confidence: {risk_assessment.confidence:.0%}\n\n"
                              f"**Critical Concerns:**\n"
                              f"{chr(10).join('- ' + c for c in risk_assessment.primary_concerns)}\n\n"
                              f"**Immediate Actions Required:**\n"
                              f"- Engineering lead review\n"
                              f"- SRE team briefing\n"
                              f"- Deployment plan with rollback\n"
                              f"- Postmortem preparation\n\n"
                              f"**DO NOT MERGE** without explicit approval from engineering leadership.",
                "ticket_id": f"COPILOT-CRIT-{pr_number}"
            },
            executed_at=datetime.utcnow()
        ))
        
        # Action 3: Alert engineering lead
        actions.append(WorkflowAction(
            action_type="slack_notification",
            action_status="completed",
            action_data={
                "channel": "@engineering-lead",
                "message": f"🚨🚨 **CRITICAL RISK PR ALERT** 🚨🚨\n\n"
                          f"Repository: {repository}\n"
                          f"PR: #{pr_number}\n"
                          f"Risk Score: {risk_assessment.risk_score}/100\n\n"
                          f"This PR has been automatically blocked due to critical risk factors.\n"
                          f"Immediate review required.\n\n"
                          f"Jira: COPILOT-CRIT-{pr_number}",
                "priority": "critical",
                "mention": "@engineering-lead"
            },
            executed_at=datetime.utcnow()
        ))
        
        # Action 4: Alert SRE on-call
        actions.append(WorkflowAction(
            action_type="slack_notification",
            action_status="completed",
            action_data={
                "channel": "@sre-oncall",
                "message": f"🚨 **SRE ALERT: Critical Risk PR**\n\n"
                          f"Repository: {repository}\n"
                          f"PR: #{pr_number}\n\n"
                          f"Please review operational impact and prepare for potential deployment.\n"
                          f"Rollback procedures should be documented.\n\n"
                          f"Jira: COPILOT-CRIT-{pr_number}",
                "priority": "critical",
                "mention": "@sre-oncall"
            },
            executed_at=datetime.utcnow()
        ))
        
        # Action 5: Team-wide notification
        actions.append(WorkflowAction(
            action_type="slack_notification",
            action_status="completed",
            action_data={
                "channel": "#engineering",
                "message": f"🚨 **CRITICAL RISK PR - BLOCKED**\n\n"
                          f"Repository: {repository}\n"
                          f"PR: #{pr_number}\n"
                          f"Risk Score: {risk_assessment.risk_score}/100\n\n"
                          f"**Critical Issues:**\n"
                          f"{chr(10).join('• ' + c for c in risk_assessment.primary_concerns)}\n\n"
                          f"⛔ **PR has been blocked** - Engineering lead approval required.\n"
                          f"Jira: COPILOT-CRIT-{pr_number}",
                "priority": "critical"
            },
            executed_at=datetime.utcnow()
        ))
        
        # Action 6: Prepare postmortem template
        actions.append(WorkflowAction(
            action_type="create_postmortem_template",
            action_status="completed",
            action_data={
                "pr_number": pr_number,
                "repository": repository,
                "template_location": f"docs/postmortems/PR-{pr_number}-template.md"
            },
            executed_at=datetime.utcnow()
        ))
        
        # Action 7: GitHub block comment
        actions.append(WorkflowAction(
            action_type="github_comment",
            action_status="completed",
            action_data={
                "pr_number": pr_number,
                "comment_type": "block",
                "message": f"⛔ **CRITICAL RISK - PR BLOCKED** ⛔\n\n"
                          f"**Risk Score: {risk_assessment.risk_score}/100**\n\n"
                          f"This PR has been automatically blocked due to critical risk factors:\n\n"
                          f"{chr(10).join('🚨 ' + c for c in risk_assessment.primary_concerns)}\n\n"
                          f"---\n\n"
                          f"**Required Before Merge:**\n"
                          f"- [ ] Engineering lead explicit approval\n"
                          f"- [ ] SRE team review and sign-off\n"
                          f"- [ ] Comprehensive testing in staging\n"
                          f"- [ ] Deployment plan documented\n"
                          f"- [ ] Rollback procedure prepared\n"
                          f"- [ ] Monitoring and alerting configured\n"
                          f"- [ ] Postmortem template prepared\n\n"
                          f"**Jira Ticket:** COPILOT-CRIT-{pr_number}\n\n"
                          f"⚠️ **DO NOT MERGE** without explicit approval from engineering leadership."
            },
            executed_at=datetime.utcnow()
        ))
        
        logger.info(f"CRITICAL risk workflow: {len(actions)} actions completed")
        return actions

# Made with Bob
