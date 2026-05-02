"""
Pydantic models for PR analysis (IBM Bob output)
"""
from pydantic import BaseModel, Field
from typing import List, Optional


class ChangedFile(BaseModel):
    """Represents a file changed in the PR"""
    path: str = Field(..., description="File path relative to repository root")
    type: str = Field(..., description="File type: core_business_logic, config, test, documentation")
    lines_added: int = Field(0, ge=0, description="Number of lines added")
    lines_removed: int = Field(0, ge=0, description="Number of lines removed")
    has_corresponding_test: bool = Field(False, description="Whether corresponding test file exists")
    functions_modified: List[str] = Field(default_factory=list, description="List of modified function names")


class DependencyImpact(BaseModel):
    """Represents the dependency impact of changes"""
    direct: int = Field(default=0, ge=0, description="Number of directly affected modules")
    transitive: int = Field(default=0, ge=0, description="Number of transitively affected modules")


class RiskIndicators(BaseModel):
    """Binary risk indicators from code analysis"""
    critical_path_touched: bool = Field(default=False, description="Whether critical business logic is modified")
    missing_tests: bool = Field(default=False, description="Whether tests are missing for changes")
    config_changed: bool = Field(default=False, description="Whether configuration files are changed")
    env_variable_changed: List[str] = Field(default_factory=list, description="List of changed environment variables")


class BobAnalysisResult(BaseModel):
    """Complete analysis result from IBM Bob"""
    pr_id: str = Field(..., description="Pull request identifier")
    repository: str = Field(..., description="Repository name")
    changed_files: List[ChangedFile] = Field(default_factory=list, description="List of changed files")
    affected_services: List[str] = Field(default_factory=list, description="List of affected service names")
    dependency_impact: DependencyImpact = Field(default_factory=lambda: DependencyImpact(), description="Dependency impact analysis")
    risk_indicators: RiskIndicators = Field(default_factory=lambda: RiskIndicators(), description="Binary risk indicators")
    
    class Config:
        json_schema_extra = {
            "example": {
                "pr_id": "PR-1247",
                "repository": "org/repo",
                "changed_files": [
                    {
                        "path": "src/services/paymentService.js",
                        "type": "core_business_logic",
                        "lines_added": 47,
                        "lines_removed": 12,
                        "has_corresponding_test": False,
                        "functions_modified": ["processPayment", "validateCard"]
                    }
                ],
                "affected_services": ["payment", "order", "notification"],
                "dependency_impact": {
                    "direct": 3,
                    "transitive": 11
                },
                "risk_indicators": {
                    "critical_path_touched": True,
                    "missing_tests": True,
                    "config_changed": True,
                    "env_variable_changed": ["PAYMENT_GATEWAY_URL"]
                }
            }
        }

# Made with Bob
