"""
Enhanced logging configuration with structured logging
"""
import logging
import sys
import json
from datetime import datetime
from typing import Any, Dict
from pathlib import Path

from app.config import settings


class StructuredFormatter(logging.Formatter):
    """Custom formatter for structured JSON logging"""
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON"""
        log_data = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # Add extra fields
        if hasattr(record, "extra_data"):
            log_data["extra"] = record.extra_data
        
        # Add context fields
        if hasattr(record, "pr_number"):
            log_data["pr_number"] = record.pr_number
        if hasattr(record, "repository"):
            log_data["repository"] = record.repository
        if hasattr(record, "risk_level"):
            log_data["risk_level"] = record.risk_level
        
        return json.dumps(log_data)


class ColoredFormatter(logging.Formatter):
    """Colored formatter for console output"""
    
    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[32m',       # Green
        'WARNING': '\033[33m',    # Yellow
        'ERROR': '\033[31m',      # Red
        'CRITICAL': '\033[35m',   # Magenta
        'RESET': '\033[0m'        # Reset
    }
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record with colors"""
        color = self.COLORS.get(record.levelname, self.COLORS['RESET'])
        reset = self.COLORS['RESET']
        
        # Format timestamp
        timestamp = datetime.fromtimestamp(record.created).strftime('%Y-%m-%d %H:%M:%S')
        
        # Build message
        message = f"{color}[{record.levelname}]{reset} {timestamp} - {record.name} - {record.getMessage()}"
        
        # Add exception if present
        if record.exc_info:
            message += f"\n{self.formatException(record.exc_info)}"
        
        return message


def setup_logging():
    """Setup application logging"""
    
    # Create logs directory
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG if settings.DEBUG else logging.INFO)
    
    # Remove existing handlers
    root_logger.handlers.clear()
    
    # Console handler with colored output
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG if settings.DEBUG else logging.INFO)
    console_handler.setFormatter(ColoredFormatter())
    root_logger.addHandler(console_handler)
    
    # File handler with JSON structured logging
    file_handler = logging.FileHandler(log_dir / "app.log")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(StructuredFormatter())
    root_logger.addHandler(file_handler)
    
    # Error file handler
    error_handler = logging.FileHandler(log_dir / "error.log")
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(StructuredFormatter())
    root_logger.addHandler(error_handler)
    
    # Reduce noise from third-party libraries
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    
    return root_logger


class PRAnalysisLogger:
    """Context-aware logger for PR analysis"""
    
    def __init__(self, pr_number: int, repository: str):
        self.pr_number = pr_number
        self.repository = repository
        self.logger = logging.getLogger("pr_analysis")
    
    def _add_context(self, extra: Dict[str, Any] | None = None) -> Dict[str, Any]:
        """Add PR context to log record"""
        context = {
            "pr_number": self.pr_number,
            "repository": self.repository
        }
        if extra:
            context.update(extra)
        return context
    
    def debug(self, message: str, **kwargs):
        """Log debug message with PR context"""
        self.logger.debug(message, extra=self._add_context(kwargs))
    
    def info(self, message: str, **kwargs):
        """Log info message with PR context"""
        self.logger.info(message, extra=self._add_context(kwargs))
    
    def warning(self, message: str, **kwargs):
        """Log warning message with PR context"""
        self.logger.warning(message, extra=self._add_context(kwargs))
    
    def error(self, message: str, exc_info: bool = False, **kwargs):
        """Log error message with PR context"""
        self.logger.error(message, exc_info=exc_info, extra=self._add_context(kwargs))
    
    def critical(self, message: str, exc_info: bool = False, **kwargs):
        """Log critical message with PR context"""
        self.logger.critical(message, exc_info=exc_info, extra=self._add_context(kwargs))


def log_api_call(service: str, endpoint: str, duration: float, status: str):
    """Log external API call"""
    logger = logging.getLogger("api_calls")
    logger.info(
        f"API call to {service}",
        extra={
            "service": service,
            "endpoint": endpoint,
            "duration_ms": round(duration * 1000, 2),
            "status": status
        }
    )


def log_workflow_action(action_type: str, status: str, pr_number: int, details: Dict[str, Any] | None = None):
    """Log workflow action"""
    logger = logging.getLogger("workflow")
    logger.info(
        f"Workflow action: {action_type}",
        extra={
            "action_type": action_type,
            "status": status,
            "pr_number": pr_number,
            "details": details or {}
        }
    )


def log_risk_assessment(pr_number: int, risk_score: int, risk_level: str, confidence: float):
    """Log risk assessment result"""
    logger = logging.getLogger("risk_assessment")
    logger.info(
        f"Risk assessment complete for PR #{pr_number}",
        extra={
            "pr_number": pr_number,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "confidence": confidence
        }
    )


# Made with Bob