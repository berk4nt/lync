"""
Configuration management for AI DevOps Co-Pilot
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""
    
    # App
    APP_NAME: str = "AI DevOps Co-Pilot"
    VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # IBM Services
    USE_MOCK_SERVICES: bool = True
    IBM_BOB_API_KEY: str = ""
    IBM_BOB_API_URL: str = "https://api.ibm.com/bob"
    
    WATSONX_API_KEY: str = ""
    WATSONX_PROJECT_ID: str = ""
    WATSONX_URL: str = "https://us-south.ml.cloud.ibm.com"
    
    ORCHESTRATE_API_KEY: str = ""
    ORCHESTRATE_WORKSPACE_ID: str = ""
    ORCHESTRATE_URL: str = "https://orchestrate.ibm.com/api"
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://copilot:copilot123@localhost:5432/copilot"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    REDIS_TTL: int = 3600  # 1 hour
    
    # GitHub
    GITHUB_WEBHOOK_SECRET: str = ""
    GITHUB_TOKEN: str = ""
    GITHUB_API_URL: str = "https://api.github.com"
    
    # GitHub OAuth
    GITHUB_CLIENT_ID: str = ""
    GITHUB_CLIENT_SECRET: str = ""
    GITHUB_OAUTH_REDIRECT_URI: str = "http://localhost:8000/auth/github/callback"
    
    # Slack
    SLACK_WEBHOOK_URL: str = ""
    SLACK_BOT_TOKEN: str = ""
    
    # Jira
    JIRA_URL: str = ""
    JIRA_EMAIL: str = ""
    JIRA_API_TOKEN: str = ""
    JIRA_PROJECT_KEY: str = "COPILOT"
    
    # Risk Scoring Weights
    RISK_WEIGHT_CRITICAL_PATH: int = 30
    RISK_WEIGHT_MISSING_TESTS: int = 25
    RISK_WEIGHT_CONFIG_CHANGED: int = 20
    RISK_WEIGHT_HIGH_DEPENDENCY: int = 15
    RISK_WEIGHT_ENV_VARIABLE: int = 10
    
    # Risk Thresholds
    RISK_THRESHOLD_LOW: int = 30
    RISK_THRESHOLD_MEDIUM: int = 65
    RISK_THRESHOLD_HIGH: int = 85
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

# Made with Bob
