import uuid
import datetime
import time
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
from app.utils.logger import app_logger

router = APIRouter()

# In-memory storage for conversion jobs (will be replaced with Redis in Phase 3)
conversion_jobs: Dict[str, Dict[str, Any]] = {}

async def process_conversion(job_id: str, pdf_content: bytes, filename: str):
    """Background task to process PDF conversion"""
    start_time = time.time()
    
    try:
        # Log conversion start
        app_logger.log_conversion_start(job_id, filename, len(pdf_content))
        
        # Update job status to processing
        conversion_jobs[job_id]["status"] = ConversionStatus.PROCESSING
        conversion_jobs[job_id]["current_step"] = "Converting PDF to Markdown"
        conversion_jobs[job_id]["progress_percentage"] = 50
        
        # Log progress
        app_logger.log_conversion_progress(job_id, "Converting PDF to Markdown", 50)
        
        # Perform the conversion
        markdown_content, processing_time = await pdf_converter.convert_pdf_to_markdown(
            pdf_content, filename, job_id
        )
        
        # Calculate total processing time
        total_processing_time = time.time() - start_time
        
        # Update job with results
        conversion_jobs[job_id].update({
            "status": ConversionStatus.COMPLETED,
            "markdown_content": markdown_content,
            "processing_time": total_processing_time,
            "completed_at": datetime.datetime.utcnow(),
            "progress_percentage": 100,
            "current_step": "Completed"
        })
        
        # Log completion
        app_logger.log_conversion_complete(
            job_id, 
            total_processing_time, 
            len(markdown_content) if markdown_content else None
        )
        
    except Exception as e:
        # Calculate processing time for error case
        total_processing_time = time.time() - start_time
        
        # Update job with error
        conversion_jobs[job_id].update({
            "status": ConversionStatus.FAILED,
            "error_message": str(e),
            "completed_at": datetime.datetime.utcnow(),
            "progress_percentage": 0,
            "current_step": "Failed"
        })
        
        # Log error
        app_logger.log_conversion_error(job_id, str(e), total_processing_time)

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
            app_logger.warning("File upload attempted without filename")
            raise HTTPException(status_code=400, detail="No file provided")
        
        app_logger.info(f"File upload started: {file.filename}")
        
        # Read file content
        pdf_content = await file.read()
        file_size = len(pdf_content)
        
        app_logger.info(f"File read successfully", extra={
            'file_name': file.filename,
            'file_size': file_size
        })
        
        # Validate PDF file
        try:
            pdf_converter.validate_pdf_file(pdf_content, file.filename)
            app_logger.info(f"PDF validation successful: {file.filename}")
        except ValueError as e:
            app_logger.warning(f"PDF validation failed: {file.filename}", extra={
                'error': str(e),
                'file_size': file_size
            })
            raise HTTPException(status_code=400, detail=str(e))
        
        # Generate job ID
        job_id = str(uuid.uuid4())
        
        # Create job record
        job_data = {
            "job_id": job_id,
            "status": ConversionStatus.PENDING,
            "filename": file.filename,
            "file_size": file_size,
            "created_at": datetime.datetime.utcnow(),
            "progress_percentage": 0,
            "current_step": "Queued for processing"
        }
        
        conversion_jobs[job_id] = job_data
        
        app_logger.info(f"Conversion job created", extra={
            'job_id': job_id,
            'file_name': file.filename,
            'file_size': file_size,
            'event': 'job_created'
        })
        
        # Start background conversion
        background_tasks.add_task(process_conversion, job_id, pdf_content, file.filename)
        
        # Return immediate response
        return ConversionResponse(**job_data)
        
    except HTTPException:
        raise
    except Exception as e:
        app_logger.error(f"Unexpected error in convert_pdf", extra={
            'file_name': getattr(file, 'filename', 'unknown'),
            'error': str(e)
        })
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/convert/{job_id}", response_model=ConversionResponse)
async def get_conversion_status(job_id: str):
    """
    Get the status of a conversion job
    """
    app_logger.debug(f"Status check requested for job: {job_id}")
    
    if job_id not in conversion_jobs:
        app_logger.warning(f"Job not found: {job_id}")
        raise HTTPException(status_code=404, detail="Job not found")
    
    job_data = conversion_jobs[job_id]
    
    app_logger.debug(f"Status returned for job: {job_id}", extra={
        'status': job_data['status'],
        'progress': job_data.get('progress_percentage', 0)
    })
    
    return ConversionResponse(**job_data)

@router.get("/convert/{job_id}/progress", response_model=ConversionProgress)
async def get_conversion_progress(job_id: str):
    """
    Get detailed progress information for a conversion job
    """
    app_logger.debug(f"Progress check requested for job: {job_id}")
    
    if job_id not in conversion_jobs:
        app_logger.warning(f"Job not found for progress check: {job_id}")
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
    app_logger.info(f"Job deletion requested: {job_id}")
    
    if job_id not in conversion_jobs:
        app_logger.warning(f"Job not found for deletion: {job_id}")
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Log job details before deletion
    job_data = conversion_jobs[job_id]
    app_logger.info(f"Deleting job: {job_id}", extra={
        'file_name': job_data.get('filename'),
        'status': job_data.get('status'),
        'event': 'job_deleted'
    })
    
    del conversion_jobs[job_id]
    return {"message": "Job deleted successfully"}

@router.get("/jobs")
async def list_conversion_jobs():
    """
    List all conversion jobs (for debugging/admin purposes)
    """
    app_logger.debug(f"Job list requested, total jobs: {len(conversion_jobs)}")
    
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