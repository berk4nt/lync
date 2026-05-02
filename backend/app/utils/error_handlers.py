"""
Error handling utilities and custom exceptions
"""
from typing import Any, Dict
from fastapi import Request, status
from fastapi.responses import JSONResponse
import logging

logger = logging.getLogger(__name__)


class AIDevOpsError(Exception):
    """Base exception for AI DevOps Co-Pilot"""
    def __init__(self, message: str, details: Dict[str, Any] | None = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class ServiceUnavailableError(AIDevOpsError):
    """Raised when an external service is unavailable"""
    pass


class AnalysisError(AIDevOpsError):
    """Raised when PR analysis fails"""
    pass


class WorkflowError(AIDevOpsError):
    """Raised when workflow execution fails"""
    pass


class ConfigurationError(AIDevOpsError):
    """Raised when configuration is invalid"""
    pass


class RateLimitError(AIDevOpsError):
    """Raised when rate limit is exceeded"""
    pass


async def service_unavailable_handler(request: Request, exc: ServiceUnavailableError) -> JSONResponse:
    """Handle service unavailable errors"""
    logger.error(f"Service unavailable: {exc.message}", extra={"details": exc.details})
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={
            "error": "Service Unavailable",
            "message": exc.message,
            "details": exc.details
        }
    )


async def analysis_error_handler(request: Request, exc: AnalysisError) -> JSONResponse:
    """Handle analysis errors"""
    logger.error(f"Analysis error: {exc.message}", extra={"details": exc.details})
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Analysis Failed",
            "message": exc.message,
            "details": exc.details
        }
    )


async def workflow_error_handler(request: Request, exc: WorkflowError) -> JSONResponse:
    """Handle workflow errors"""
    logger.error(f"Workflow error: {exc.message}", extra={"details": exc.details})
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Workflow Failed",
            "message": exc.message,
            "details": exc.details
        }
    )


async def configuration_error_handler(request: Request, exc: ConfigurationError) -> JSONResponse:
    """Handle configuration errors"""
    logger.error(f"Configuration error: {exc.message}", extra={"details": exc.details})
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Configuration Error",
            "message": exc.message,
            "details": exc.details
        }
    )


async def rate_limit_error_handler(request: Request, exc: RateLimitError) -> JSONResponse:
    """Handle rate limit errors"""
    logger.warning(f"Rate limit exceeded: {exc.message}", extra={"details": exc.details})
    return JSONResponse(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        content={
            "error": "Rate Limit Exceeded",
            "message": exc.message,
            "details": exc.details
        }
    )


def register_error_handlers(app):
    """Register all custom error handlers with FastAPI app"""
    app.add_exception_handler(ServiceUnavailableError, service_unavailable_handler)
    app.add_exception_handler(AnalysisError, analysis_error_handler)
    app.add_exception_handler(WorkflowError, workflow_error_handler)
    app.add_exception_handler(ConfigurationError, configuration_error_handler)
    app.add_exception_handler(RateLimitError, rate_limit_error_handler)


class ErrorContext:
    """Context manager for error handling with fallback"""
    
    def __init__(
        self,
        operation: str,
        fallback_value: Any = None,
        raise_on_error: bool = False,
        log_level: str = "error"
    ):
        self.operation = operation
        self.fallback_value = fallback_value
        self.raise_on_error = raise_on_error
        self.log_level = log_level
        self.logger = logging.getLogger(__name__)
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            # Log the error
            log_method = getattr(self.logger, self.log_level, self.logger.error)
            log_method(
                f"Error in {self.operation}: {exc_val}",
                exc_info=True
            )
            
            # Raise or return fallback
            if self.raise_on_error:
                return False  # Re-raise the exception
            else:
                return True  # Suppress the exception
        
        return False


async def safe_api_call(
    func,
    *args,
    fallback_value: Any = None,
    error_message: str = "API call failed",
    **kwargs
) -> Any:
    """
    Safely execute an API call with error handling
    
    Args:
        func: Async function to call
        *args: Positional arguments for func
        fallback_value: Value to return on error
        error_message: Error message to log
        **kwargs: Keyword arguments for func
    
    Returns:
        Result of func or fallback_value on error
    """
    try:
        return await func(*args, **kwargs)
    except Exception as e:
        logger.error(f"{error_message}: {e}", exc_info=True)
        return fallback_value


def validate_config(config: Dict[str, Any], required_fields: list[str]) -> None:
    """
    Validate configuration has required fields
    
    Args:
        config: Configuration dictionary
        required_fields: List of required field names
    
    Raises:
        ConfigurationError: If required fields are missing
    """
    missing_fields = [field for field in required_fields if field not in config or not config[field]]
    
    if missing_fields:
        raise ConfigurationError(
            f"Missing required configuration fields: {', '.join(missing_fields)}",
            details={"missing_fields": missing_fields}
        )


# Made with Bob