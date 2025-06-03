import logging
import uuid
import time
from typing import Optional, Dict, Any
from contextvars import ContextVar
from functools import wraps

# Context variables for request tracking
correlation_id_var: ContextVar[Optional[str]] = ContextVar('correlation_id', default=None)
request_id_var: ContextVar[Optional[str]] = ContextVar('request_id', default=None)


class AppLogger:
    """Centralized logger with correlation ID and performance tracking"""
    
    def __init__(self, name: str = "app"):
        self.logger = logging.getLogger(name)
    
    def _add_context(self, extra: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Add correlation ID and request ID to log context"""
        context = extra or {}
        
        correlation_id = correlation_id_var.get()
        if correlation_id:
            context['correlation_id'] = correlation_id
            
        request_id = request_id_var.get()
        if request_id:
            context['request_id'] = request_id
            
        return context
    
    def debug(self, message: str, extra: Optional[Dict[str, Any]] = None):
        """Log debug message with context"""
        self.logger.debug(message, extra=self._add_context(extra))
    
    def info(self, message: str, extra: Optional[Dict[str, Any]] = None):
        """Log info message with context"""
        self.logger.info(message, extra=self._add_context(extra))
    
    def warning(self, message: str, extra: Optional[Dict[str, Any]] = None):
        """Log warning message with context"""
        self.logger.warning(message, extra=self._add_context(extra))
    
    def error(self, message: str, extra: Optional[Dict[str, Any]] = None, exc_info: bool = True):
        """Log error message with context and exception info"""
        self.logger.error(message, extra=self._add_context(extra), exc_info=exc_info)
    
    def critical(self, message: str, extra: Optional[Dict[str, Any]] = None, exc_info: bool = True):
        """Log critical message with context and exception info"""
        self.logger.critical(message, extra=self._add_context(extra), exc_info=exc_info)
    
    def log_api_request(self, method: str, path: str, status_code: int, 
                       processing_time: float, file_size: Optional[int] = None):
        """Log API request with performance metrics"""
        extra = {
            'method': method,
            'path': path,
            'status_code': status_code,
            'processing_time': processing_time
        }
        
        if file_size:
            extra['file_size'] = file_size
            
        self.info(f"{method} {path} - {status_code} - {processing_time:.3f}s", extra=extra)
    
    def log_conversion_start(self, job_id: str, filename: str, file_size: int):
        """Log conversion job start"""
        extra = {
            'job_id': job_id,
            'file_name': filename,
            'file_size': file_size,
            'event': 'conversion_start'
        }
        self.info(f"Starting conversion for {filename} (job: {job_id})", extra=extra)
    
    def log_conversion_progress(self, job_id: str, step: str, progress: int):
        """Log conversion progress"""
        extra = {
            'job_id': job_id,
            'step': step,
            'progress': progress,
            'event': 'conversion_progress'
        }
        self.info(f"Conversion progress: {step} ({progress}%)", extra=extra)
    
    def log_conversion_complete(self, job_id: str, processing_time: float, 
                              output_size: Optional[int] = None):
        """Log conversion completion"""
        extra = {
            'job_id': job_id,
            'processing_time': processing_time,
            'event': 'conversion_complete'
        }
        
        if output_size:
            extra['output_size'] = output_size
            
        self.info(f"Conversion completed (job: {job_id}) in {processing_time:.3f}s", extra=extra)
    
    def log_conversion_error(self, job_id: str, error: str, processing_time: Optional[float] = None):
        """Log conversion error"""
        extra = {
            'job_id': job_id,
            'error': error,
            'event': 'conversion_error'
        }
        
        if processing_time:
            extra['processing_time'] = processing_time
            
        self.error(f"Conversion failed (job: {job_id}): {error}", extra=extra)


def set_correlation_id(correlation_id: Optional[str] = None) -> str:
    """Set correlation ID for request tracking"""
    if correlation_id is None:
        correlation_id = str(uuid.uuid4())
    
    correlation_id_var.set(correlation_id)
    return correlation_id


def set_request_id(request_id: Optional[str] = None) -> str:
    """Set request ID for request tracking"""
    if request_id is None:
        request_id = str(uuid.uuid4())
    
    request_id_var.set(request_id)
    return request_id


def get_correlation_id() -> Optional[str]:
    """Get current correlation ID"""
    return correlation_id_var.get()


def get_request_id() -> Optional[str]:
    """Get current request ID"""
    return request_id_var.get()


def log_performance(logger: AppLogger, operation: str):
    """Decorator to log function performance"""
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                processing_time = time.time() - start_time
                logger.info(f"{operation} completed", extra={
                    'operation': operation,
                    'processing_time': processing_time,
                    'success': True
                })
                return result
            except Exception as e:
                processing_time = time.time() - start_time
                logger.error(f"{operation} failed: {str(e)}", extra={
                    'operation': operation,
                    'processing_time': processing_time,
                    'success': False,
                    'error': str(e)
                })
                raise
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                processing_time = time.time() - start_time
                logger.info(f"{operation} completed", extra={
                    'operation': operation,
                    'processing_time': processing_time,
                    'success': True
                })
                return result
            except Exception as e:
                processing_time = time.time() - start_time
                logger.error(f"{operation} failed: {str(e)}", extra={
                    'operation': operation,
                    'processing_time': processing_time,
                    'success': False,
                    'error': str(e)
                })
                raise
        
        # Return appropriate wrapper based on function type
        if hasattr(func, '__code__') and func.__code__.co_flags & 0x80:  # CO_COROUTINE
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator


# Global logger instance
app_logger = AppLogger("app") 