import uuid
import datetime
import logging
from typing import Dict, Any
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse

from app.models.schemas import (
    ConversionResponse, 
    ConversionStatus, 
    ErrorResponse,
    ConversionProgress
)
from app.services.pdf_converter import pdf_converter

logger = logging.getLogger(__name__)

router = APIRouter()

# In-memory storage for conversion jobs (will be replaced with Redis in Phase 3)
conversion_jobs: Dict[str, Dict[str, Any]] = {}

async def process_conversion(job_id: str, pdf_content: bytes, filename: str):
    """Background task to process PDF conversion"""
    try:
        # Update job status to processing
        conversion_jobs[job_id]["status"] = ConversionStatus.PROCESSING
        conversion_jobs[job_id]["current_step"] = "Converting PDF to Markdown"
        conversion_jobs[job_id]["progress_percentage"] = 50
        
        # Perform the conversion
        markdown_content, processing_time = await pdf_converter.convert_pdf_to_markdown(
            pdf_content, filename, job_id
        )
        
        # Update job with results
        conversion_jobs[job_id].update({
            "status": ConversionStatus.COMPLETED,
            "markdown_content": markdown_content,
            "processing_time": processing_time,
            "completed_at": datetime.datetime.utcnow(),
            "progress_percentage": 100,
            "current_step": "Completed"
        })
        
        logger.info(f"Conversion job {job_id} completed successfully")
        
    except Exception as e:
        # Update job with error
        conversion_jobs[job_id].update({
            "status": ConversionStatus.FAILED,
            "error_message": str(e),
            "completed_at": datetime.datetime.utcnow(),
            "progress_percentage": 0,
            "current_step": "Failed"
        })
        
        logger.error(f"Conversion job {job_id} failed: {e}")

@router.post("/convert", response_model=ConversionResponse)
async def convert_pdf(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    """
    Upload and convert a PDF file to Markdown
    """
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        # Read file content
        pdf_content = await file.read()
        
        # Validate PDF file
        try:
            pdf_converter.validate_pdf_file(pdf_content, file.filename)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        
        # Generate job ID
        job_id = str(uuid.uuid4())
        
        # Create job record
        job_data = {
            "job_id": job_id,
            "status": ConversionStatus.PENDING,
            "filename": file.filename,
            "file_size": len(pdf_content),
            "created_at": datetime.datetime.utcnow(),
            "progress_percentage": 0,
            "current_step": "Queued for processing"
        }
        
        conversion_jobs[job_id] = job_data
        
        # Start background conversion
        background_tasks.add_task(process_conversion, job_id, pdf_content, file.filename)
        
        # Return immediate response
        return ConversionResponse(**job_data)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in convert_pdf: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/convert/{job_id}", response_model=ConversionResponse)
async def get_conversion_status(job_id: str):
    """
    Get the status of a conversion job
    """
    if job_id not in conversion_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job_data = conversion_jobs[job_id]
    return ConversionResponse(**job_data)

@router.get("/convert/{job_id}/progress", response_model=ConversionProgress)
async def get_conversion_progress(job_id: str):
    """
    Get detailed progress information for a conversion job
    """
    if job_id not in conversion_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job_data = conversion_jobs[job_id]
    
    return ConversionProgress(
        job_id=job_id,
        status=job_data["status"],
        progress_percentage=job_data.get("progress_percentage", 0),
        current_step=job_data.get("current_step", "Unknown"),
        estimated_time_remaining=None  # Will implement in Phase 2
    )

@router.delete("/convert/{job_id}")
async def delete_conversion_job(job_id: str):
    """
    Delete a conversion job and its results
    """
    if job_id not in conversion_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    del conversion_jobs[job_id]
    return {"message": "Job deleted successfully"}

@router.get("/jobs")
async def list_conversion_jobs():
    """
    List all conversion jobs (for debugging/admin purposes)
    """
    return {
        "jobs": [
            {
                "job_id": job_id,
                "filename": job_data["filename"],
                "status": job_data["status"],
                "created_at": job_data["created_at"]
            }
            for job_id, job_data in conversion_jobs.items()
        ]
    } 