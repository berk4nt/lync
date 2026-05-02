"""
Pydantic models for workflow orchestration
"""
from pydantic import BaseModel, Field
from typing import List, Dict, Any
from datetime import datetime


class WorkflowAction(BaseModel):
    """Represents a single workflow action"""
    action_type: str = Field(..., description="Type of action: slack_notification, jira_ticket, freeze_deployment, etc.")
    action_status: str = Field(..., description="Status: pending, completed, failed")
    action_data: Dict[str, Any] = Field(default_factory=dict, description="Action-specific data")
    executed_at: datetime | None = Field(default=None, description="When the action was executed")
    error_message: str | None = Field(default=None, description="Error message if action failed")
    
    class Config:
        json_schema_extra = {
            "example": {
                "action_type": "slack_notification",
                "action_status": "completed",
                "action_data": {
                    "channel": "#engineering",
                    "message": "High risk PR detected: #1247"
                },
                "executed_at": "2026-05-01T22:00:00Z",
                "error_message": None
            }
        }


class WorkflowResult(BaseModel):
    """Result of workflow execution"""
    risk_level: str = Field(..., description="Risk level that triggered the workflow")
    actions_triggered: List[WorkflowAction] = Field(default_factory=list, description="List of actions triggered")
    success: bool = Field(..., description="Whether all actions completed successfully")
    total_actions: int = Field(default=0, description="Total number of actions")
    successful_actions: int = Field(default=0, description="Number of successful actions")
    failed_actions: int = Field(default=0, description="Number of failed actions")
    
    class Config:
        json_schema_extra = {
            "example": {
                "risk_level": "HIGH",
                "actions_triggered": [
                    {
                        "action_type": "freeze_deployment",
                        "action_status": "completed",
                        "action_data": {"pr_number": 1247}
                    },
                    {
                        "action_type": "create_jira_ticket",
                        "action_status": "completed",
                        "action_data": {"ticket_id": "COPILOT-123"}
                    }
                ],
                "success": True,
                "total_actions": 2,
                "successful_actions": 2,
                "failed_actions": 0
            }
        }

# Made with Bob
