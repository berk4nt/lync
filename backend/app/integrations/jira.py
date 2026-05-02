"""
Jira API client for ticket management
"""
import logging
from typing import Optional
from base64 import b64encode
import httpx

from app.config import settings

logger = logging.getLogger(__name__)


class JiraClient:
    """
    Jira API client for creating and managing tickets
    """
    
    def __init__(
        self,
        url: Optional[str] = None,
        email: Optional[str] = None,
        api_token: Optional[str] = None
    ):
        """
        Initialize Jira client
        
        Args:
            url: Jira instance URL. If None, uses settings.JIRA_URL
            email: Jira user email. If None, uses settings.JIRA_EMAIL
            api_token: Jira API token. If None, uses settings.JIRA_API_TOKEN
        """
        self.url = url or settings.JIRA_URL
        self.email = email or settings.JIRA_EMAIL
        self.api_token = api_token or settings.JIRA_API_TOKEN
        
        # Create basic auth header
        auth_string = f"{self.email}:{self.api_token}"
        auth_bytes = auth_string.encode('ascii')
        auth_b64 = b64encode(auth_bytes).decode('ascii')
        
        self.headers = {
            "Authorization": f"Basic {auth_b64}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
    
    async def create_ticket(
        self,
        project: str,
        summary: str,
        description: str,
        issue_type: str = "Task",
        priority: str = "Medium",
        labels: list[str] | None = None
    ) -> dict:
        """
        Create a Jira ticket
        
        Args:
            project: Project key (e.g., "COPILOT")
            summary: Ticket summary/title
            description: Ticket description
            issue_type: Issue type (Task, Bug, Story, etc.)
            priority: Priority (Lowest, Low, Medium, High, Highest)
            labels: Optional list of labels
            
        Returns:
            Created ticket data
        """
        url = f"{self.url}/rest/api/3/issue"
        
        logger.info(f"Creating Jira ticket in project {project}")
        
        payload = {
            "fields": {
                "project": {"key": project},
                "summary": summary,
                "description": {
                    "type": "doc",
                    "version": 1,
                    "content": [
                        {
                            "type": "paragraph",
                            "content": [
                                {
                                    "type": "text",
                                    "text": description
                                }
                            ]
                        }
                    ]
                },
                "issuetype": {"name": issue_type},
                "priority": {"name": priority}
            }
        }
        
        if labels:
            payload["fields"]["labels"] = labels
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    url,
                    headers=self.headers,
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
                
                data = response.json()
                ticket_key = data.get("key")
                logger.info(f"Jira ticket created: {ticket_key}")
                return data
                
            except httpx.HTTPError as e:
                logger.error(f"Failed to create Jira ticket: {e}")
                raise
    
    async def create_pr_review_ticket(
        self,
        pr_number: int,
        repository: str,
        risk_level: str,
        risk_score: int,
        concerns: list[str]
    ) -> dict:
        """
        Create a ticket for PR review
        
        Args:
            pr_number: Pull request number
            repository: Repository name
            risk_level: Risk level
            risk_score: Risk score
            concerns: List of concerns
            
        Returns:
            Created ticket data
        """
        # Map risk level to priority
        priority_map = {
            "LOW": "Low",
            "MEDIUM": "Medium",
            "HIGH": "High",
            "CRITICAL": "Highest"
        }
        
        priority = priority_map.get(risk_level, "Medium")
        
        # Build description
        concerns_text = "\n".join(f"* {c}" for c in concerns)
        
        description = f"""
Pull Request Review Required

Repository: {repository}
PR Number: #{pr_number}
Risk Score: {risk_score}/100
Risk Level: {risk_level}

Primary Concerns:
{concerns_text}

Action Required:
* Thorough code review
* Test in staging environment
* Plan deployment strategy
* Document rollback procedure

PR Link: https://github.com/{repository}/pull/{pr_number}
"""
        
        summary = f"{risk_level} Risk: Review PR #{pr_number} in {repository}"
        
        return await self.create_ticket(
            project=settings.JIRA_PROJECT_KEY,
            summary=summary,
            description=description.strip(),
            issue_type="Bug" if risk_level in ["HIGH", "CRITICAL"] else "Task",
            priority=priority,
            labels=["ai-devops-copilot", f"risk-{risk_level.lower()}", "pr-review"]
        )
    
    async def update_ticket(
        self,
        ticket_key: str,
        fields: dict
    ) -> dict:
        """
        Update a Jira ticket
        
        Args:
            ticket_key: Ticket key (e.g., "COPILOT-123")
            fields: Fields to update
            
        Returns:
            Response from Jira API
        """
        url = f"{self.url}/rest/api/3/issue/{ticket_key}"
        
        logger.info(f"Updating Jira ticket {ticket_key}")
        
        payload = {"fields": fields}
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.put(
                    url,
                    headers=self.headers,
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
                
                logger.info(f"Jira ticket {ticket_key} updated")
                return {"success": True, "ticket_key": ticket_key}
                
            except httpx.HTTPError as e:
                logger.error(f"Failed to update Jira ticket: {e}")
                raise
    
    async def add_comment(
        self,
        ticket_key: str,
        comment: str
    ) -> dict:
        """
        Add a comment to a Jira ticket
        
        Args:
            ticket_key: Ticket key
            comment: Comment text
            
        Returns:
            Comment data
        """
        url = f"{self.url}/rest/api/3/issue/{ticket_key}/comment"
        
        logger.info(f"Adding comment to Jira ticket {ticket_key}")
        
        payload = {
            "body": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [
                            {
                                "type": "text",
                                "text": comment
                            }
                        ]
                    }
                ]
            }
        }
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    url,
                    headers=self.headers,
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
                
                data = response.json()
                logger.info(f"Comment added to {ticket_key}")
                return data
                
            except httpx.HTTPError as e:
                logger.error(f"Failed to add comment: {e}")
                raise
    
    async def transition_ticket(
        self,
        ticket_key: str,
        transition_id: str
    ) -> dict:
        """
        Transition a ticket to a different status
        
        Args:
            ticket_key: Ticket key
            transition_id: Transition ID (e.g., "21" for "Done")
            
        Returns:
            Response from Jira API
        """
        url = f"{self.url}/rest/api/3/issue/{ticket_key}/transitions"
        
        logger.info(f"Transitioning Jira ticket {ticket_key}")
        
        payload = {
            "transition": {"id": transition_id}
        }
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    url,
                    headers=self.headers,
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
                
                logger.info(f"Ticket {ticket_key} transitioned")
                return {"success": True, "ticket_key": ticket_key}
                
            except httpx.HTTPError as e:
                logger.error(f"Failed to transition ticket: {e}")
                raise

# Made with Bob
