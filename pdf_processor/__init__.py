"""
PDF Processor for Annual Reports
Adapted from PateProject's PDF extraction service
"""

import re
import logging
from typing import Dict, List, Optional
from pathlib import Path
import pdfplumber

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AnnualReportProcessor:
    """Process annual report PDFs to extract text and key sections"""

    def __init__(self):
        self.md_keywords = [
            "management discussion",
            "management's discussion",
            "md&a",
            "director's report",
            "business outlook",
            "future plans",
            "expansion plans"
        ]

    def extract_text(self, pdf_path: str, max_pages: int = None) -> str:
        """
        Extract all text from PDF

        Args:
            pdf_path: Path to the PDF file
            max_pages: Maximum number of pages to process (None = all pages)

        Returns:
            Extracted text as a string
        """
        try:
            text_content = []

            with pdfplumber.open(pdf_path) as pdf:
                pages_to_process = min(len(pdf.pages), max_pages) if max_pages else len(pdf.pages)
                logger.info(f"Processing {pages_to_process} pages from {Path(pdf_path).name}")

                for i, page in enumerate(pdf.pages[:pages_to_process]):
                    text = page.extract_text()
                    if text:
                        text_content.append(f"--- Page {i+1} ---\n{text}")

            return "\n\n".join(text_content)

        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            return ""

    def find_md_section(self, pdf_path: str) -> Optional[str]:
        """
        Find and extract Management Discussion & Analysis section

        Returns:
            MD&A text or None if not found
        """
        try:
            with pdfplumber.open(pdf_path) as pdf:
                md_text = []
                capturing = False

                for page_num, page in enumerate(pdf.pages):
                    text = page.extract_text()
                    if not text:
                        continue

                    text_lower = text.lower()

                    # Check if this page starts MD&A section
                    if not capturing:
                        for keyword in self.md_keywords:
                            if keyword in text_lower:
                                logger.info(f"Found MD&A section at page {page_num + 1}")
                                capturing = True
                                break

                    if capturing:
                        md_text.append(text)

                        # Stop if we've captured 10 pages or hit next major section
                        if len(md_text) >= 10:
                            break

                        # Stop if we hit financial statements
                        if any(marker in text_lower for marker in ["financial statements", "balance sheet", "cash flow statement"]):
                            logger.info("Reached financial statements section, stopping MD&A extraction")
                            break

                if md_text:
                    return "\n\n".join(md_text)

                logger.warning("No MD&A section found in PDF")
                return None

        except Exception as e:
            logger.error(f"Error finding MD&A section: {e}")
            return None

    def extract_key_metrics(self, text: str) -> Dict[str, List[str]]:
        """
        Extract key business metrics and plans from text

        Returns:
            Dictionary with extracted metrics
        """
        metrics = {
            "expansion_plans": [],
            "new_products": [],
            "capacity_additions": [],
            "strategic_initiatives": []
        }

        # Pattern matching for common business activities
        expansion_patterns = [
            r'(?:expan|growth|scale|increase)\w*\s+(?:capacity|operations|business|facilities)',
            r'new\s+(?:plant|facility|factory|manufacturing unit)',
            r'setting up\s+(?:a|an|new)',
        ]

        product_patterns = [
            r'launch(?:ing|ed)?\s+(?:new|)?\s*products?',
            r'introduc(?:e|ing|ed)\s+(?:new|)?\s*products?',
            r'new\s+product\s+line',
        ]

        # Search for patterns
        for pattern in expansion_patterns:
            matches = re.findall(f'.{{0,100}}{pattern}.{{0,100}}', text, re.IGNORECASE)
            metrics["expansion_plans"].extend(matches[:5])  # Limit to 5 matches

        for pattern in product_patterns:
            matches = re.findall(f'.{{0,100}}{pattern}.{{0,100}}', text, re.IGNORECASE)
            metrics["new_products"].extend(matches[:5])

        return metrics


# Convenience function
def extract_report_text(pdf_path: str, max_pages: int = 50) -> str:
    """Quick function to extract text from annual report"""
    processor = AnnualReportProcessor()
    return processor.extract_text(pdf_path, max_pages)


def find_management_discussion(pdf_path: str) -> Optional[str]:
    """Quick function to find MD&A section"""
    processor = AnnualReportProcessor()
    return processor.find_md_section(pdf_path)
