from fastapi import Request
from fastapi.responses import JSONResponse
from shared.exceptions import NexusBaseException
from backend.app.core.logging import logger


async def nexus_exception_handler(request: Request, exc: NexusBaseException):
    """Centralized handler for all custom domain exceptions."""
    logger.error(f"Domain exception on {request.url.path}: {exc.message} | Details: {exc.details}")
    return JSONResponse(
        status_code=400,
        content={
            "error": exc.__class__.__name__,
            "message": exc.message,
            "details": exc.details
        }
    )


async def global_unhandled_exception_handler(request: Request, exc: Exception):
    """Fallback handler to prevent unhandled stack trace leaks to API clients."""
    logger.exception(f"Unhandled server error on {request.url.path}: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "InternalServerError",
            "message": "An unexpected error occurred. Please consult system logs."
        }
    )
