import pytest
import asyncio
import io
from unittest.mock import patch, Mock
from fastapi.testclient import TestClient

from app.models.schemas import ConversionStatus


class TestConversionAPI:
    """Integration tests for conversion API endpoints"""

    def test_health_check(self, test_client):
        """Test the health check endpoint"""
        response = test_client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "pdf-to-markdown-converter"

    def test_convert_pdf_no_file(self, test_client):
        """Test conversion endpoint with no file"""
        response = test_client.post("/api/convert")
        assert response.status_code == 422  # Validation error

    def test_convert_pdf_invalid_file_type(self, test_client, sample_text_file):
        """Test conversion with invalid file type"""
        with open(sample_text_file, 'rb') as f:
            files = {"file": ("test.txt", f, "text/plain")}
            response = test_client.post("/api/convert", files=files)
        
        assert response.status_code == 400
        assert "File must have .pdf extension" in response.json()["detail"]

    def test_convert_pdf_invalid_content(self, test_client):
        """Test conversion with invalid PDF content"""
        fake_pdf = io.BytesIO(b"Not a PDF file" + b"x" * 200)  # Make it large enough to pass size check
        files = {"file": ("test.pdf", fake_pdf, "application/pdf")}
        response = test_client.post("/api/convert", files=files)
        
        assert response.status_code == 400
        assert "File is not a valid PDF" in response.json()["detail"]

    def test_convert_pdf_too_large(self, test_client):
        """Test conversion with file too large"""
        # Create a large fake PDF (over 50MB)
        large_content = b'%PDF-1.4' + b'x' * (51 * 1024 * 1024)
        fake_pdf = io.BytesIO(large_content)
        files = {"file": ("large.pdf", fake_pdf, "application/pdf")}
        response = test_client.post("/api/convert", files=files)
        
        assert response.status_code == 400
        assert "File too large" in response.json()["detail"]

    @patch('app.api.routes.conversion.pdf_converter.convert_pdf_to_markdown')
    def test_convert_pdf_success(self, mock_convert, test_client, sample_pdf_file):
        """Test successful PDF conversion"""
        # Mock the conversion
        mock_convert.return_value = ("# Test Markdown\n\nContent", 1.5)
        
        with open(sample_pdf_file, 'rb') as f:
            files = {"file": ("test.pdf", f, "application/pdf")}
            response = test_client.post("/api/convert", files=files)
        
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data
        assert data["status"] == ConversionStatus.PENDING
        assert data["filename"] == "test.pdf"
        assert data["file_size"] > 0

    def test_get_conversion_status_not_found(self, test_client):
        """Test getting status for non-existent job"""
        response = test_client.get("/api/convert/nonexistent-job-id")
        assert response.status_code == 404
        assert "Job not found" in response.json()["detail"]

    @patch('app.api.routes.conversion.pdf_converter.convert_pdf_to_markdown')
    def test_get_conversion_status_success(self, mock_convert, test_client, sample_pdf_file):
        """Test getting status for existing job"""
        # Mock the conversion
        mock_convert.return_value = ("# Test Markdown\n\nContent", 1.5)
        
        # First, create a job
        with open(sample_pdf_file, 'rb') as f:
            files = {"file": ("test.pdf", f, "application/pdf")}
            response = test_client.post("/api/convert", files=files)
        
        assert response.status_code == 200
        job_id = response.json()["job_id"]
        
        # Then check its status
        response = test_client.get(f"/api/convert/{job_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["job_id"] == job_id
        assert data["filename"] == "test.pdf"

    def test_get_conversion_progress_not_found(self, test_client):
        """Test getting progress for non-existent job"""
        response = test_client.get("/api/convert/nonexistent-job-id/progress")
        assert response.status_code == 404
        assert "Job not found" in response.json()["detail"]

    @patch('app.api.routes.conversion.pdf_converter.convert_pdf_to_markdown')
    def test_get_conversion_progress_success(self, mock_convert, test_client, sample_pdf_file):
        """Test getting progress for existing job"""
        # Mock the conversion
        mock_convert.return_value = ("# Test Markdown\n\nContent", 1.5)
        
        # First, create a job
        with open(sample_pdf_file, 'rb') as f:
            files = {"file": ("test.pdf", f, "application/pdf")}
            response = test_client.post("/api/convert", files=files)
        
        assert response.status_code == 200
        job_id = response.json()["job_id"]
        
        # Then check its progress
        response = test_client.get(f"/api/convert/{job_id}/progress")
        assert response.status_code == 200
        data = response.json()
        assert data["job_id"] == job_id
        assert "progress_percentage" in data
        assert "current_step" in data

    def test_delete_conversion_job_not_found(self, test_client):
        """Test deleting non-existent job"""
        response = test_client.delete("/api/convert/nonexistent-job-id")
        assert response.status_code == 404
        assert "Job not found" in response.json()["detail"]

    @patch('app.api.routes.conversion.pdf_converter.convert_pdf_to_markdown')
    def test_delete_conversion_job_success(self, mock_convert, test_client, sample_pdf_file):
        """Test deleting existing job"""
        # Mock the conversion
        mock_convert.return_value = ("# Test Markdown\n\nContent", 1.5)
        
        # First, create a job
        with open(sample_pdf_file, 'rb') as f:
            files = {"file": ("test.pdf", f, "application/pdf")}
            response = test_client.post("/api/convert", files=files)
        
        assert response.status_code == 200
        job_id = response.json()["job_id"]
        
        # Then delete it
        response = test_client.delete(f"/api/convert/{job_id}")
        assert response.status_code == 200
        
        # Verify it's deleted
        response = test_client.get(f"/api/convert/{job_id}")
        assert response.status_code == 404

    def test_list_conversion_jobs(self, test_client):
        """Test listing conversion jobs"""
        response = test_client.get("/api/jobs")
        assert response.status_code == 200
        data = response.json()
        assert "jobs" in data
        assert isinstance(data["jobs"], list)

    @patch('app.api.routes.conversion.pdf_converter.convert_pdf_to_markdown')
    def test_conversion_workflow_end_to_end(self, mock_convert, test_client, sample_pdf_file):
        """Test complete conversion workflow"""
        # Mock the conversion
        mock_convert.return_value = ("# Test Document\n\nThis is a test.", 2.0)
        
        # Step 1: Upload and start conversion
        with open(sample_pdf_file, 'rb') as f:
            files = {"file": ("test.pdf", f, "application/pdf")}
            response = test_client.post("/api/convert", files=files)
        
        assert response.status_code == 200
        job_data = response.json()
        job_id = job_data["job_id"]
        assert job_data["status"] == ConversionStatus.PENDING
        
        # Step 2: Check initial status
        response = test_client.get(f"/api/convert/{job_id}")
        assert response.status_code == 200
        
        # Step 3: Check progress
        response = test_client.get(f"/api/convert/{job_id}/progress")
        assert response.status_code == 200
        progress_data = response.json()
        assert progress_data["job_id"] == job_id
        
        # Step 4: Wait a moment for background task (in real scenario)
        # In tests, we can't easily wait for background tasks
        # but we can verify the job structure is correct
        
        # Step 5: List all jobs
        response = test_client.get("/api/jobs")
        assert response.status_code == 200
        jobs_data = response.json()
        job_ids = [job["job_id"] for job in jobs_data["jobs"]]
        assert job_id in job_ids


class TestConversionAPIErrorHandling:
    """Test error handling in conversion API"""

    @patch('app.api.routes.conversion.pdf_converter.validate_pdf_file')
    def test_validation_error_handling(self, mock_validate, test_client, sample_pdf_file):
        """Test handling of validation errors"""
        mock_validate.side_effect = ValueError("Custom validation error")
        
        with open(sample_pdf_file, 'rb') as f:
            files = {"file": ("test.pdf", f, "application/pdf")}
            response = test_client.post("/api/convert", files=files)
        
        assert response.status_code == 400
        assert "Custom validation error" in response.json()["detail"]

    @patch('app.api.routes.conversion.pdf_converter.convert_pdf_to_markdown')
    def test_conversion_error_handling(self, mock_convert, test_client, sample_pdf_file):
        """Test handling of conversion errors"""
        mock_convert.side_effect = Exception("Conversion failed")
        
        with open(sample_pdf_file, 'rb') as f:
            files = {"file": ("test.pdf", f, "application/pdf")}
            response = test_client.post("/api/convert", files=files)
        
        # Should still create job successfully
        assert response.status_code == 200
        job_id = response.json()["job_id"]
        
        # But the job should eventually fail
        # (In real scenario, we'd wait for background task to complete)
        # For testing, we can check that the job was created properly 