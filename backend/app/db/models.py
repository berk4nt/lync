"""
SQLAlchemy database models
"""
from sqlalchemy import Column, Integer, String, DateTime, JSON, Float, ForeignKey, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class PullRequest(Base):
    """Pull request model"""
    __tablename__ = "pull_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    pr_number = Column(Integer, nullable=False)
    repository = Column(String(255), nullable=False, index=True)
    title = Column(Text)
    author = Column(String(100))
    status = Column(String(50), default="open")  # open, merged, closed
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    analyses = relationship("PRAnalysis", back_populates="pull_request", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<PullRequest(pr_number={self.pr_number}, repository={self.repository})>"


class PRAnalysis(Base):
    """PR analysis result model"""
    __tablename__ = "pr_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    pr_id = Column(Integer, ForeignKey("pull_requests.id"), nullable=False)
    analysis_timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Risk assessment
    risk_score = Column(Integer)  # 0-100
    risk_level = Column(String(20), index=True)  # LOW, MEDIUM, HIGH, CRITICAL
    confidence = Column(Float)  # 0-1
    
    # Analysis data (JSON)
    bob_analysis = Column(JSON)  # Full Bob output
    watsonx_analysis = Column(JSON)  # Full watsonx output
    primary_concerns = Column(JSON)  # List of concerns
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    pull_request = relationship("PullRequest", back_populates="analyses")
    risk_indicators = relationship("RiskIndicator", back_populates="analysis", cascade="all, delete-orphan")
    persona_explanations = relationship("PersonaExplanation", back_populates="analysis", cascade="all, delete-orphan")
    workflow_actions = relationship("WorkflowAction", back_populates="analysis", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<PRAnalysis(pr_id={self.pr_id}, risk_level={self.risk_level}, risk_score={self.risk_score})>"


class RiskIndicator(Base):
    """Risk indicator model"""
    __tablename__ = "risk_indicators"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("pr_analyses.id"), nullable=False)
    
    indicator_type = Column(String(100), nullable=False)  # critical_path_touched, missing_tests, etc.
    indicator_value = Column(Boolean, nullable=False)
    weight = Column(Float)
    description = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    analysis = relationship("PRAnalysis", back_populates="risk_indicators")
    
    def __repr__(self):
        return f"<RiskIndicator(type={self.indicator_type}, value={self.indicator_value})>"


class PersonaExplanation(Base):
    """Persona-specific explanation model"""
    __tablename__ = "persona_explanations"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("pr_analyses.id"), nullable=False)
    
    persona = Column(String(50), nullable=False)  # junior_developer, senior_developer, etc.
    explanation = Column(Text, nullable=False)
    action_items = Column(JSON)  # List of action items
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    analysis = relationship("PRAnalysis", back_populates="persona_explanations")
    
    def __repr__(self):
        return f"<PersonaExplanation(persona={self.persona})>"


class WorkflowAction(Base):
    """Workflow action model"""
    __tablename__ = "workflow_actions"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("pr_analyses.id"), nullable=False)
    
    action_type = Column(String(50), nullable=False)  # slack_notify, jira_ticket, etc.
    action_status = Column(String(20), nullable=False)  # pending, completed, failed
    action_data = Column(JSON)  # Action-specific data
    error_message = Column(Text)
    
    executed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    analysis = relationship("PRAnalysis", back_populates="workflow_actions")
    
    def __repr__(self):
        return f"<WorkflowAction(type={self.action_type}, status={self.action_status})>"


class AuditLog(Base):
    """Audit log model for compliance"""
    __tablename__ = "audit_log"
    
    id = Column(Integer, primary_key=True, index=True)
    pr_id = Column(Integer, ForeignKey("pull_requests.id"))
    
    event_type = Column(String(100), nullable=False, index=True)
    event_data = Column(JSON)
    user_id = Column(String(100))
    
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f"<AuditLog(event_type={self.event_type}, timestamp={self.timestamp})>"

# Made with Bob
