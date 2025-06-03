from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from enum import Enum
import datetime

class ConversionStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class ConversionRequest(BaseModel):
    filename: str = Field(..., description="Original filename of the PDF")
    file_size: int = Field(..., description="Size of the file in bytes")

class ConversionResponse(BaseModel):
    job_id: str = Field(..., description="Unique identifier for the conversion job")
    status: ConversionStatus = Field(..., description="Current status of the conversion")
    filename: str = Field(..., description="Original filename")
    file_size: int = Field(..., description="Size of the file in bytes")
    created_at: datetime.datetime = Field(..., description="When the job was created")
    completed_at: Optional[datetime.datetime] = Field(None, description="When the job was completed")
    markdown_content: Optional[str] = Field(None, description="Converted markdown content")
    error_message: Optional[str] = Field(None, description="Error message if conversion failed")
    processing_time: Optional[float] = Field(None, description="Time taken for conversion in seconds")

class ConversionProgress(BaseModel):
    job_id: str
    status: ConversionStatus
    progress_percentage: int = Field(..., ge=0, le=100)
    current_step: str
    estimated_time_remaining: Optional[int] = Field(None, description="Estimated seconds remaining")

class ErrorResponse(BaseModel):
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")

class HealthResponse(BaseModel):
    status: str
    service: str
    timestamp: datetime.datetime = Field(default_factory=datetime.datetime.utcnow) 