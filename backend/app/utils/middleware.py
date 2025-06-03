import time
import uuid
from typing import Callable
from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from app.utils.logger import app_logger, set_correlation_id, set_request_id


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for request/response logging with correlation ID tracking"""
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Generate correlation and request IDs
        correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
        request_id = str(uuid.uuid4())
        
        # Set context variables
        set_correlation_id(correlation_id)
        set_request_id(request_id)
        
        # Start timing
        start_time = time.time()
        
        # Get request info
        method = request.method
        path = request.url.path
        query_params = str(request.query_params) if request.query_params else None
        client_ip = request.client.host if request.client else "unknown"
        user_agent = request.headers.get("user-agent", "unknown")
        
        # Log request start
        request_extra = {
            'method': method,
            'path': path,
            'query_params': query_params,
            'client_ip': client_ip,
            'user_agent': user_agent,
            'event': 'request_start'
        }
        
        app_logger.info(f"Request started: {method} {path}", extra=request_extra)
        
        # Process request
        try:
            response = await call_next(request)
            
            # Calculate processing time
            processing_time = time.time() - start_time
            
            # Get file size if it's a file upload
            file_size = None
            if hasattr(request, '_body'):
                file_size = len(request._body) if request._body else None
            
            # Log successful response
            response_extra = {
                'method': method,
                'path': path,
                'status_code': response.status_code,
                'processing_time': processing_time,
                'event': 'request_complete'
            }
            
            if file_size:
                response_extra['file_size'] = file_size
            
            # Add correlation ID to response headers
            response.headers["X-Correlation-ID"] = correlation_id
            response.headers["X-Request-ID"] = request_id
            
            app_logger.log_api_request(method, path, response.status_code, processing_time, file_size)
            
            return response
            
        except Exception as e:
            # Calculate processing time for error case
            processing_time = time.time() - start_time
            
            # Log error
            error_extra = {
                'method': method,
                'path': path,
                'processing_time': processing_time,
                'error': str(e),
                'event': 'request_error'
            }
            
            app_logger.error(f"Request failed: {method} {path}", extra=error_extra)
            
            # Return error response with correlation ID
            error_response = JSONResponse(
                status_code=500,
                content={
                    "error": "Internal server error",
                    "correlation_id": correlation_id,
                    "request_id": request_id
                }
            )
            error_response.headers["X-Correlation-ID"] = correlation_id
            error_response.headers["X-Request-ID"] = request_id
            
            return error_response


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Middleware to add security headers"""
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)
        
        # Add security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        return response


class ErrorHandlingMiddleware(BaseHTTPMiddleware):
    """Middleware for centralized error handling"""
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        try:
            return await call_next(request)
        except Exception as e:
            # Log the error
            app_logger.error(f"Unhandled exception: {str(e)}", extra={
                'method': request.method,
                'path': request.url.path,
                'error_type': type(e).__name__,
                'event': 'unhandled_exception'
            })
            
            # Return generic error response
            return JSONResponse(
                status_code=500,
                content={
                    "error": "Internal server error",
                    "message": "An unexpected error occurred",
                    "correlation_id": request.headers.get("X-Correlation-ID"),
                }
            ) 