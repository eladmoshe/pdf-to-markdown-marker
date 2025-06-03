import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
import tempfile
import os

from app.services.pdf_converter import PDFConverter, pdf_converter


class TestPDFConverter:
    """Test cases for PDFConverter class"""
    
    @pytest.fixture
    def converter(self):
        """Create a fresh PDFConverter instance for testing"""
        return PDFConverter()
    
    @pytest.fixture
    def valid_pdf_content(self):
        """Valid PDF content for testing"""
        return b"""%PDF-1.4
1 0 obj
<<
/Type /Catalog
/Pages 2 0 R
>>
endobj

2 0 obj
<<
/Type /Pages
/Kids [3 0 R]
/Count 1
>>
endobj

3 0 obj
<<
/Type /Page
/Parent 2 0 R
/MediaBox [0 0 612 792]
/Contents 4 0 R
>>
endobj

4 0 obj
<<
/Length 44
>>
stream
BT
/F1 12 Tf
72 720 Td
(Hello World) Tj
ET
endstream
endobj

xref
0 5
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000206 00000 n 
trailer
<<
/Size 5
/Root 1 0 R
>>
startxref
300
%%EOF"""

    def test_init(self, converter):
        """Test PDFConverter initialization"""
        assert converter._converter is None
        assert converter._models_loaded is False

    @pytest.mark.asyncio
    @patch('app.services.pdf_converter.PdfConverter')
    @patch('app.services.pdf_converter.create_model_dict')
    async def test_load_models_success(self, mock_create_model_dict, mock_pdf_converter, converter):
        """Test successful model loading"""
        mock_create_model_dict.return_value = {"model": "dict"}
        mock_converter_instance = Mock()
        mock_pdf_converter.return_value = mock_converter_instance
        
        await converter.load_models()
        
        assert converter._models_loaded is True
        assert converter._converter == mock_converter_instance
        mock_create_model_dict.assert_called_once()
        mock_pdf_converter.assert_called_once_with(artifact_dict={"model": "dict"})

    @pytest.mark.asyncio
    @patch('app.services.pdf_converter.PdfConverter')
    @patch('app.services.pdf_converter.create_model_dict')
    async def test_load_models_failure(self, mock_create_model_dict, mock_pdf_converter, converter):
        """Test model loading failure"""
        mock_create_model_dict.side_effect = Exception("Model loading failed")
        
        with pytest.raises(Exception, match="Model loading failed"):
            await converter.load_models()
        
        assert converter._models_loaded is False
        assert converter._converter is None

    @pytest.mark.asyncio
    @patch('app.services.pdf_converter.text_from_rendered')
    @patch('app.services.pdf_converter.PdfConverter')
    @patch('app.services.pdf_converter.create_model_dict')
    async def test_convert_pdf_to_markdown_success(
        self, mock_create_model_dict, mock_pdf_converter, mock_text_from_rendered, 
        converter, valid_pdf_content
    ):
        """Test successful PDF to markdown conversion"""
        # Setup mocks
        mock_create_model_dict.return_value = {"model": "dict"}
        mock_converter_instance = Mock()
        mock_pdf_converter.return_value = mock_converter_instance
        mock_converter_instance.return_value = "rendered_content"
        mock_text_from_rendered.return_value = ("# Test Markdown", None, [])
        
        # Test conversion
        markdown, processing_time = await converter.convert_pdf_to_markdown(
            valid_pdf_content, "test.pdf", "job123"
        )
        
        assert markdown == "# Test Markdown"
        assert isinstance(processing_time, float)
        assert processing_time >= 0
        assert converter._models_loaded is True
        mock_text_from_rendered.assert_called_once_with("rendered_content")

    @pytest.mark.asyncio
    @patch('app.services.pdf_converter.PdfConverter')
    @patch('app.services.pdf_converter.create_model_dict')
    async def test_convert_pdf_to_markdown_conversion_failure(
        self, mock_create_model_dict, mock_pdf_converter, converter, valid_pdf_content
    ):
        """Test PDF conversion failure"""
        # Setup mocks
        mock_create_model_dict.return_value = {"model": "dict"}
        mock_converter_instance = Mock()
        mock_pdf_converter.return_value = mock_converter_instance
        mock_converter_instance.side_effect = Exception("Conversion failed")
        
        # Test conversion failure
        with pytest.raises(Exception, match="PDF conversion failed: Conversion failed"):
            await converter.convert_pdf_to_markdown(valid_pdf_content, "test.pdf")

    def test_validate_pdf_file_valid(self, converter, valid_pdf_content):
        """Test validation of valid PDF file"""
        # Should not raise any exception
        converter.validate_pdf_file(valid_pdf_content, "test.pdf")

    def test_validate_pdf_file_too_large(self, converter):
        """Test validation failure for file too large"""
        large_content = b'%PDF-1.4' + b'x' * (51 * 1024 * 1024)  # 51MB
        
        with pytest.raises(ValueError, match="File too large"):
            converter.validate_pdf_file(large_content, "test.pdf")

    def test_validate_pdf_file_too_small(self, converter):
        """Test validation failure for file too small"""
        small_content = b'%PDF-1.4'  # Less than 100 bytes
        
        with pytest.raises(ValueError, match="File too small"):
            converter.validate_pdf_file(small_content, "test.pdf")

    def test_validate_pdf_file_invalid_magic_number(self, converter):
        """Test validation failure for invalid PDF magic number"""
        invalid_content = b'Not a PDF file' + b'x' * 200
        
        with pytest.raises(ValueError, match="File is not a valid PDF"):
            converter.validate_pdf_file(invalid_content, "test.pdf")

    def test_validate_pdf_file_invalid_extension(self, converter, valid_pdf_content):
        """Test validation failure for invalid file extension"""
        with pytest.raises(ValueError, match="File must have .pdf extension"):
            converter.validate_pdf_file(valid_pdf_content, "test.txt")

    @pytest.mark.asyncio
    async def test_models_loaded_only_once(self, converter):
        """Test that models are loaded only once"""
        with patch('app.services.pdf_converter.PdfConverter') as mock_pdf_converter, \
             patch('app.services.pdf_converter.create_model_dict') as mock_create_model_dict:
            
            mock_create_model_dict.return_value = {"model": "dict"}
            mock_converter_instance = Mock()
            mock_pdf_converter.return_value = mock_converter_instance
            
            # Load models twice
            await converter.load_models()
            await converter.load_models()
            
            # Should only be called once
            mock_create_model_dict.assert_called_once()
            mock_pdf_converter.assert_called_once()

    @pytest.mark.asyncio
    @patch('app.services.pdf_converter.text_from_rendered')
    @patch('app.services.pdf_converter.PdfConverter')
    @patch('app.services.pdf_converter.create_model_dict')
    async def test_convert_loads_models_if_needed(
        self, mock_create_model_dict, mock_pdf_converter, mock_text_from_rendered,
        converter, valid_pdf_content
    ):
        """Test that convert_pdf_to_markdown loads models if not already loaded"""
        # Setup mocks
        mock_create_model_dict.return_value = {"model": "dict"}
        mock_converter_instance = Mock()
        mock_pdf_converter.return_value = mock_converter_instance
        mock_converter_instance.return_value = "rendered_content"
        mock_text_from_rendered.return_value = ("# Test Markdown", None, [])
        
        # Ensure models are not loaded
        assert not converter._models_loaded
        
        # Convert should load models automatically
        await converter.convert_pdf_to_markdown(valid_pdf_content, "test.pdf")
        
        assert converter._models_loaded is True
        mock_create_model_dict.assert_called_once()


class TestGlobalConverterInstance:
    """Test cases for the global pdf_converter instance"""
    
    def test_global_instance_exists(self):
        """Test that global pdf_converter instance exists"""
        assert pdf_converter is not None
        assert isinstance(pdf_converter, PDFConverter)

    def test_global_instance_is_singleton(self):
        """Test that we're using the same global instance"""
        from app.services.pdf_converter import pdf_converter as another_import
        assert pdf_converter is another_import 