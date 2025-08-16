import requests
from typing import List, Dict, Optional
from config.settings import Config
from ..utils.exceptions import EmailServiceException
from ..utils.pdf_extractor import PDFExtractor
from ..utils.logger import setup_logger

logger = setup_logger(__name__)


class EmailService:
    def __init__(self, token: str):
        self.token = token
        self.headers = {"Authorization": f"Bearer {token}"}
        self.pdf_extractor = PDFExtractor()

    def get_inbox_emails(self, top: int = 10) -> List[Dict]:
        """Obtener emails del inbox"""
        try:
            url = f"https://graph.microsoft.com/v1.0/users/{Config.EMAIL_ACCOUNT}/mailFolders/Inbox/messages"
            params = {"$top": top, "$orderby": "receivedDateTime desc"}

            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()

            messages = response.json().get("value", [])
            logger.info(f"🔹 {len(messages)} correos obtenidos de Inbox")
            return messages

        except requests.RequestException as e:
            logger.error(f"Error obteniendo correos: {e}")
            raise EmailServiceException(f"Error al obtener correos: {e}")

    def extract_pdf_from_email(self, email: Dict) -> Optional[str]:
        """Extraer link PDF desde email"""
        try:
            body_html = email.get("body", {}).get("content", "")
            pdf_link = self.pdf_extractor.extract_pdf_link(body_html)

            if pdf_link:
                file_name = pdf_link.split("/")[-1].split("?")[0]
                if Config.PDF_IDENTIFIER in file_name:
                    return pdf_link

            return None

        except Exception as e:
            logger.error(f"Error extrayendo PDF: {e}")
            return None

    def get_latest_unprocessed_email(self, processed_emails: set) -> Optional[Dict]:
        """Obtener el email más reciente no procesado"""
        try:
            emails = self.get_inbox_emails(top=5)
            emails.sort(key=lambda x: x["receivedDateTime"], reverse=True)

            return next((e for e in emails if e["id"] not in processed_emails), None)

        except Exception as e:
            logger.error(f"Error obteniendo email no procesado: {e}")
            return None
