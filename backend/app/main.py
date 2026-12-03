from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

# Import logging configuration
from app.config.logging_config import setup_logging
from app.utils.middleware import LoggingMiddleware, SecurityHeadersMiddleware, ErrorHandlingMiddleware
from app.utils.logger import app_logger

from app.api.routes import conversion

# Setup logging before creating the app
setup_logging()

app = FastAPI(
    title="PDF to Markdown Converter",
    description="Convert PDF files to Markdown using marker-pdf",
    version="1.0.0"
)

# Add middleware in order (last added = first executed)
app.add_middleware(ErrorHandlingMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(LoggingMiddleware)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(conversion.router, prefix="/api")

# Health check endpoint
@app.get("/health")
async def health_check():
    """Enhanced health check with system status"""
    app_logger.info("Health check requested")
    
    health_status = {
        "status": "healthy",
        "service": "pdf-to-markdown-converter",
        "version": "1.0.0",
        "environment": os.getenv("ENVIRONMENT", "development")
    }
    
    return health_status

@app.on_event("startup")
async def startup_event():
    """Application startup event"""
    app_logger.info("Application starting up", extra={
        "environment": os.getenv("ENVIRONMENT", "development"),
        "version": "1.0.0",
        "event": "startup"
    })

@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event"""
    app_logger.info("Application shutting down", extra={
        "event": "shutdown"
    })

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
