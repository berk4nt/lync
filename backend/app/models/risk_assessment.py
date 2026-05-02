"""
Pydantic models for risk assessment (watsonx.ai output)
"""
from pydantic import BaseModel, Field
from typing import List


class RiskAssessment(BaseModel):
    """Risk assessment result from watsonx.ai"""
    risk_score: int = Field(..., ge=0, le=100, description="Risk score from 0 to 100")
    risk_level: str = Field(..., description="Risk level: LOW, MEDIUM, HIGH, CRITICAL")
    primary_concerns: List[str] = Field(default_factory=list, description="List of primary risk concerns")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence level of the assessment")
    
    class Config:
        json_schema_extra = {
            "example": {
                "risk_score": 78,
                "risk_level": "HIGH",
                "primary_concerns": [
                    "Critical business logic modified without tests",
                    "Environment variable changed: PAYMENT_GATEWAY_URL",
                    "High dependency impact (11 transitive dependencies)"
                ],
                "confidence": 0.85
            }
        }


class PersonaExplanation(BaseModel):
    """Persona-specific explanation of the risk assessment"""
    persona: str = Field(..., description="Target persona: junior_developer, senior_developer, engineering_manager, sre")
    explanation: str = Field(..., description="Detailed explanation tailored to the persona")
    action_items: List[str] = Field(default_factory=list, description="Recommended action items for this persona")
    
    class Config:
        json_schema_extra = {
            "example": {
                "persona": "junior_developer",
                "explanation": "This PR modifies the payment service which is critical...",
                "action_items": [
                    "Review the changed files in src/services/paymentService.js",
                    "Add unit tests for the new retry logic",
                    "Ask a senior developer to review the changes"
                ]
            }
        }

# Made with Bob
