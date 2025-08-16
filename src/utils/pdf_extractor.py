import re
from typing import Optional
from .logger import setup_logger

logger = setup_logger(__name__)


class PDFExtractor:
    @staticmethod
    def extract_pdf_link(html_content: str) -> Optional[str]:
        """Extraer link PDF desde contenido HTML"""
        try:
            hrefs = re.findall(
                r'href=["\'](https?://[^"\']+\.pdf(?:\?[^"\']*)?)["\']',
                html_content,
                re.IGNORECASE,
            )
            if hrefs:
                return hrefs[0]
            return None
        except Exception as e:
            logger.error(f"Error extrayendo PDF link: {e}")
            return None
