"""
Text extraction service for multiple document formats.
Supports PDF, DOCX, PPTX, images (with OCR), and plain text files.
"""
import os
from pathlib import Path
from typing import Dict, Optional

from pypdf import PdfReader
from docx import Document as DocxDocument
from pptx import Presentation
from PIL import Image
import pytesseract


class TextExtractor:
    """Service for extracting text from various document formats."""
    
    def __init__(self):
        """Initialize text extractor with optional Tesseract configuration."""
        # Configure Tesseract path if specified in environment
        tesseract_path = os.getenv('TESSERACT_PATH')
        if tesseract_path and os.path.exists(tesseract_path):
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
        
        self._extracted_texts = {}  # In-memory storage: {file_path: extracted_text}
    
    def extract_text(self, file_path: str) -> str:
        """
        Unified function to extract text from any supported file format.
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Extracted text as string
            
        Raises:
            ValueError: If file type is not supported
            FileNotFoundError: If file doesn't exist
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_extension = Path(file_path).suffix.lower()
        
        # Route to appropriate extraction method
        extractors = {
            '.pdf': self._extract_from_pdf,
            '.docx': self._extract_from_docx,
            '.pptx': self._extract_from_pptx,
            '.txt': self._extract_from_txt,
            '.png': self._extract_from_image,
            '.jpg': self._extract_from_image,
            '.jpeg': self._extract_from_image
        }
        
        extractor = extractors.get(file_extension)
        if not extractor:
            raise ValueError(
                f"Unsupported file type: {file_extension}. "
                f"Supported types: {', '.join(extractors.keys())}"
            )
        
        # Extract text and store in memory
        text = extractor(file_path)
        self._extracted_texts[file_path] = text
        
        return text
    
    def _extract_from_pdf(self, file_path: str) -> str:
        """
        Extract text from PDF file using PyPDF.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Extracted text
        """
        try:
            reader = PdfReader(file_path)
            text_parts = []
            
            for page_num, page in enumerate(reader.pages, start=1):
                page_text = page.extract_text()
                if page_text.strip():
                    text_parts.append(f"--- Page {page_num} ---\n{page_text}")
            
            return "\n\n".join(text_parts)
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")
    
    def _extract_from_docx(self, file_path: str) -> str:
        """
        Extract text from DOCX file using python-docx.
        
        Args:
            file_path: Path to DOCX file
            
        Returns:
            Extracted text
        """
        try:
            doc = DocxDocument(file_path)
            paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
            
            # Also extract text from tables
            table_texts = []
            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells)
                    if row_text.strip():
                        table_texts.append(row_text)
            
            all_text = paragraphs
            if table_texts:
                all_text.append("\n--- Tables ---")
                all_text.extend(table_texts)
            
            return "\n".join(all_text)
        except Exception as e:
            raise Exception(f"Error extracting text from DOCX: {str(e)}")
    
    def _extract_from_pptx(self, file_path: str) -> str:
        """
        Extract text from PPTX file using python-pptx.
        
        Args:
            file_path: Path to PPTX file
            
        Returns:
            Extracted text
        """
        try:
            prs = Presentation(file_path)
            text_parts = []
            
            for slide_num, slide in enumerate(prs.slides, start=1):
                slide_texts = []
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        slide_texts.append(shape.text.strip())
                
                if slide_texts:
                    text_parts.append(
                        f"--- Slide {slide_num} ---\n" + "\n".join(slide_texts)
                    )
            
            return "\n\n".join(text_parts)
        except Exception as e:
            raise Exception(f"Error extracting text from PPTX: {str(e)}")
    
    def _extract_from_image(self, file_path: str) -> str:
        """
        Extract text from image using Tesseract OCR.
        
        Args:
            file_path: Path to image file (PNG, JPG, JPEG)
            
        Returns:
            Extracted text
        """
        try:
            image = Image.open(file_path)
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Perform OCR
            text = pytesseract.image_to_string(image)
            
            if not text.strip():
                return "[No text detected in image]"
            
            return text.strip()
        except pytesseract.TesseractNotFoundError:
            raise Exception(
                "Tesseract OCR is not installed or not found. "
                "Please install Tesseract and set TESSERACT_PATH in .env"
            )
        except Exception as e:
            raise Exception(f"Error extracting text from image: {str(e)}")
    
    def _extract_from_txt(self, file_path: str) -> str:
        """
        Extract text from plain text file.
        
        Args:
            file_path: Path to text file
            
        Returns:
            File contents
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            # Try with different encoding
            try:
                with open(file_path, 'r', encoding='latin-1') as f:
                    return f.read()
            except Exception as e:
                raise Exception(f"Error reading text file: {str(e)}")
    
    def get_cached_text(self, file_path: str) -> Optional[str]:
        """
        Retrieve previously extracted text from memory.
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Cached text if available, None otherwise
        """
        return self._extracted_texts.get(file_path)
    
    def clear_cache(self, file_path: Optional[str] = None):
        """
        Clear cached extracted text from memory.
        
        Args:
            file_path: Specific file path to clear, or None to clear all
        """
        if file_path:
            self._extracted_texts.pop(file_path, None)
        else:
            self._extracted_texts.clear()
    
    def get_extraction_stats(self, file_path: str) -> Dict:
        """
        Get statistics about extracted text.
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Dictionary with text statistics
        """
        text = self.get_cached_text(file_path)
        if not text:
            text = self.extract_text(file_path)
        
        return {
            'file_path': file_path,
            'file_type': Path(file_path).suffix.lower(),
            'character_count': len(text),
            'word_count': len(text.split()),
            'line_count': len(text.splitlines()),
            'is_empty': len(text.strip()) == 0
        }
