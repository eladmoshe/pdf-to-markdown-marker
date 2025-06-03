import os
import tempfile
import time
import uuid
from typing import Tuple, Optional
import logging
from pathlib import Path

from marker.converters.pdf import PdfConverter
from marker.models import create_model_dict
from marker.output import text_from_rendered

logger = logging.getLogger(__name__)

class PDFConverter:
    def __init__(self):
        self._converter = None
        self._models_loaded = False
    
    async def load_models(self):
        """Load marker models if not already loaded"""
        if not self._models_loaded:
            logger.info("Loading marker models...")
            try:
                self._converter = PdfConverter(
                    artifact_dict=create_model_dict(),
                )
                self._models_loaded = True
                logger.info("Marker models loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load marker models: {e}")
                raise
    
    async def convert_pdf_to_markdown(
        self, 
        pdf_content: bytes, 
        filename: str,
        job_id: Optional[str] = None
    ) -> Tuple[str, float]:
        """
        Convert PDF content to markdown using marker-pdf
        
        Args:
            pdf_content: Raw PDF file content
            filename: Original filename for reference
            job_id: Optional job ID for tracking
            
        Returns:
            Tuple of (markdown_content, processing_time)
        """
        if not self._models_loaded:
            await self.load_models()
        
        start_time = time.time()
        
        # Create temporary file for PDF content
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as temp_pdf:
            temp_pdf.write(pdf_content)
            temp_pdf_path = temp_pdf.name
        
        try:
            logger.info(f"Converting PDF {filename} (job_id: {job_id})")
            
            # Convert PDF to markdown using marker
            rendered = self._converter(temp_pdf_path)
            text, _, images = text_from_rendered(rendered)
            
            processing_time = time.time() - start_time
            
            logger.info(f"Successfully converted {filename} in {processing_time:.2f}s")
            
            return text, processing_time
            
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error(f"Failed to convert {filename}: {e}")
            raise Exception(f"PDF conversion failed: {str(e)}")
        
        finally:
            # Clean up temporary file
            try:
                os.unlink(temp_pdf_path)
            except OSError:
                logger.warning(f"Failed to delete temporary file: {temp_pdf_path}")

    def validate_pdf_file(self, content: bytes, filename: str) -> None:
        """
        Validate PDF file content and metadata
        
        Args:
            content: Raw file content
            filename: Original filename
            
        Raises:
            ValueError: If file is invalid
        """
        # Check file extension first
        if not filename.lower().endswith('.pdf'):
            raise ValueError("File must have .pdf extension")
        
        # Check minimum file size
        if len(content) < 100:
            raise ValueError("File too small to be a valid PDF")
        
        # Check PDF magic number
        if not content.startswith(b'%PDF-'):
            raise ValueError("File is not a valid PDF")
        
        # Check file size (max 50MB)
        max_size = 50 * 1024 * 1024  # 50MB
        if len(content) > max_size:
            raise ValueError(f"File too large. Maximum size is {max_size // (1024*1024)}MB")

# Global converter instance
pdf_converter = PDFConverter() 