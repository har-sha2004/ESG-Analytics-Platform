import pdfplumber
import re
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class PDFExtractor:
    """Service for extracting text from PDF files"""
    
    @staticmethod
    def extract_text(file_path: str) -> Optional[str]:
        """
        Extract text from a PDF file
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            Extracted text or None if extraction fails
        """
        try:
            text_content = []
            
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        text_content.append(text)
            
            if not text_content:
                logger.warning(f"No text extracted from {file_path}")
                return None
            
            # Join all pages
            full_text = "\n\n".join(text_content)
            
            # Clean and preprocess
            cleaned_text = PDFExtractor.clean_text(full_text)
            
            return cleaned_text
            
        except Exception as e:
            logger.error(f"Error extracting text from PDF {file_path}: {e}")
            return None
    
    @staticmethod
    def clean_text(text: str) -> str:
        """
        Clean and preprocess extracted text
        
        Args:
            text: Raw extracted text
            
        Returns:
            Cleaned text
        """
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,;:!?()-]', '', text)
        
        # Remove multiple consecutive periods
        text = re.sub(r'\.{2,}', '.', text)
        
        # Normalize line breaks
        text = re.sub(r'\n+', '\n', text)
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        return text
    
    @staticmethod
    def extract_metadata(file_path: str) -> dict:
        """
        Extract metadata from PDF
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            Dictionary with metadata
        """
        try:
            with pdfplumber.open(file_path) as pdf:
                metadata = {
                    "num_pages": len(pdf.pages),
                    "metadata": pdf.metadata or {}
                }
                return metadata
        except Exception as e:
            logger.error(f"Error extracting metadata from {file_path}: {e}")
            return {"num_pages": 0, "metadata": {}}
