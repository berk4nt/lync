"""
Slack API client for notifications
"""
import logging
from typing import Optional
import httpx

from app.config import settings

logger = logging.getLogger(__name__)


class SlackClient:
    """
    Slack API client for sending notifications
    """
    
    def __init__(self, webhook_url: Optional[str] = None):
        """
        Initialize Slack client
        
        Args:
            webhook_url: Slack webhook URL. If None, uses settings.SLACK_WEBHOOK_URL
        """
        self.webhook_url = webhook_url or settings.SLACK_WEBHOOK_URL
        self.bot_token = settings.SLACK_BOT_TOKEN
    
    async def send_message(
        self,
        channel: str,
        text: str,
        blocks: Optional[list] = None,
        thread_ts: Optional[str] = None
    ) -> dict:
        """
        Send a message to Slack channel
        
        Args:
            channel: Channel name (e.g., "#engineering") or user (e.g., "@username")
            text: Message text (fallback for notifications)
            blocks: Optional Block Kit blocks for rich formatting
            thread_ts: Optional thread timestamp to reply in thread
            
        Returns:
            Response from Slack API
        """
        logger.info(f"Sending Slack message to {channel}")
        
        payload = {
            "channel": channel,
            "text": text
        }
        
        if blocks:
            payload["blocks"] = blocks
        
        if thread_ts:
            payload["thread_ts"] = thread_ts
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    self.webhook_url,
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
                
                logger.info(f"Slack message sent successfully to {channel}")
                return {"ok": True, "channel": channel}
                
            except httpx.HTTPError as e:
                logger.error(f"Failed to send Slack message: {e}")
                raise
    
    async def send_risk_alert(
        self,
        channel: str,
        pr_number: int,
        repository: str,
        risk_level: str,
        risk_score: int,
        concerns: list[str]
    ) -> dict:
        """
        Send a formatted risk alert to Slack
        
        Args:
            channel: Slack channel
            pr_number: Pull request number
            repository: Repository name
            risk_level: Risk level (LOW, MEDIUM, HIGH, CRITICAL)
            risk_score: Risk score (0-100)
            concerns: List of primary concerns
            
        Returns:
            Response from Slack API
        """
        # Risk level emoji and color
        risk_config = {
            "LOW": {"emoji": "✅", "color": "#36a64f"},
            "MEDIUM": {"emoji": "⚡", "color": "#ff9900"},
            "HIGH": {"emoji": "⚠️", "color": "#ff6600"},
            "CRITICAL": {"emoji": "🚨", "color": "#ff0000"}
        }
        
        config = risk_config.get(risk_level, risk_config["MEDIUM"])
        
        # Build Block Kit message
        blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"{config['emoji']} {risk_level} Risk PR Detected"
                }
            },
            {
                "type": "section",
                "fields": [
                    {
                        "type": "mrkdwn",
                        "text": f"*Repository:*\n{repository}"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*PR Number:*\n#{pr_number}"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*Risk Score:*\n{risk_score}/100"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*Risk Level:*\n{risk_level}"
                    }
                ]
            }
        ]
        
        # Add concerns
        if concerns:
            concerns_text = "\n".join(f"• {c}" for c in concerns[:5])
            blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*Primary Concerns:*\n{concerns_text}"
                }
            })
        
        # Add action buttons
        blocks.append({
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "text": {
                        "type": "plain_text",
                        "text": "View PR"
                    },
                    "url": f"https://github.com/{repository}/pull/{pr_number}",
                    "style": "primary"
                }
            ]
        })
        
        text = f"{config['emoji']} {risk_level} risk PR #{pr_number} in {repository}"
        
        return await self.send_message(channel, text, blocks)
    
    async def send_thread_update(
        self,
        channel: str,
        thread_ts: str,
        message: str
    ) -> dict:
        """
        Send an update in an existing thread
        
        Args:
            channel: Slack channel
            thread_ts: Thread timestamp
            message: Update message
            
        Returns:
            Response from Slack API
        """
        logger.info(f"Sending thread update to {channel}")
        
        return await self.send_message(
            channel=channel,
            text=message,
            thread_ts=thread_ts
        )
    
    async def notify_user(
        self,
        user_id: str,
        message: str
    ) -> dict:
        """
        Send a direct message to a user
        
        Args:
            user_id: Slack user ID or @username
            message: Message text
            
        Returns:
            Response from Slack API
        """
        logger.info(f"Sending DM to {user_id}")
        
        return await self.send_message(
            channel=user_id,
            text=message
        )
    
    async def send_critical_alert(
        self,
        pr_number: int,
        repository: str,
        concerns: list[str],
        mentions: list[str] | None = None
    ) -> dict:
        """
        Send a critical alert with mentions
        
        Args:
            pr_number: Pull request number
            repository: Repository name
            concerns: List of concerns
            mentions: List of user IDs to mention
            
        Returns:
            Response from Slack API
        """
        mention_text = ""
        if mentions:
            mention_text = " ".join(f"<@{user}>" for user in mentions) + "\n\n"
        
        concerns_text = "\n".join(f"🚨 {c}" for c in concerns[:3])
        
        blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": "🚨🚨 CRITICAL RISK PR - IMMEDIATE ACTION REQUIRED 🚨🚨"
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"{mention_text}*Repository:* {repository}\n*PR:* #{pr_number}\n\n*Critical Issues:*\n{concerns_text}"
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "⛔ *This PR has been automatically blocked.*\nEngineering lead approval required before proceeding."
                }
            },
            {
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {
                            "type": "plain_text",
                            "text": "View PR"
                        },
                        "url": f"https://github.com/{repository}/pull/{pr_number}",
                        "style": "danger"
                    }
                ]
            }
        ]
        
        text = f"🚨 CRITICAL: PR #{pr_number} in {repository} requires immediate attention"
        
        return await self.send_message("#engineering", text, blocks)

# Made with Bob
