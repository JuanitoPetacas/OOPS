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
        self.processed_folder_id = self.get_or_create_processed_folder()

    def list_child_folders(self):
        """Lista las carpetas hijas de Inbox y sus IDs"""
        url = f"https://graph.microsoft.com/v1.0/users/{Config.EMAIL_ACCOUNT}/mailFolders/Inbox/childFolders"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        folders = response.json().get("value", [])

        logger.info("📂 Carpetas hijas de Inbox:")
        for f in folders:
            logger.info(f"Nombre: {f['displayName']} - ID: {f['id']}")

    def get_email_attachments(self, message_id: str) -> List[Dict]:
        """Obtiene los adjuntos reales de un correo por ID"""
        try:
            url = f"https://graph.microsoft.com/v1.0/users/{Config.EMAIL_ACCOUNT}/messages/{message_id}/attachments"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            return response.json().get("value", [])
        except Exception as e:
            logger.error(f"Error obteniendo adjuntos del correo {message_id}: {e}")
        return []

    def extract_pdf_attachment(self, email: Dict) -> Optional[Dict]:
        """
        Descarga los adjuntos del correo y retorna el PDF válido.
        """
        try:
            if not email.get("hasAttachments"):
                return None

            attachments = self.get_email_attachments(email["id"])
            logger.info(
                f"Archivos reales en adjuntos: {[att.get('name') for att in attachments]}"
            )

            for att in attachments:
                if att.get("@odata.type") == "#microsoft.graph.fileAttachment":
                    file_name = att.get("name", "")
                    if (
                        file_name.lower().endswith(".pdf")
                        and Config.PDF_IDENTIFIER in file_name
                    ):
                        logger.info(f"📎 PDF válido encontrado: {file_name}")
                        return {
                            "file_name": file_name,
                            "contentBytes": att.get("contentBytes"),
                        }
            return None
        except Exception as e:
            logger.error(f"Error extrayendo adjunto PDF: {e}")
            return None

    def get_or_create_processed_folder(self) -> str:
        """Obtiene o crea la carpeta 'Procesados' en Inbox."""
        try:
            url = f"https://graph.microsoft.com/v1.0/users/{Config.EMAIL_ACCOUNT}/mailFolders/Inbox/childFolders"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            folders = response.json().get("value", [])

            # Buscar si ya existe
            for f in folders:
                if f["displayName"].lower() == "procesados":
                    logger.info("📂 Carpeta 'procesados' encontrada")
                    return f["id"]

            # Si no existe, crearla
            create_url = f"https://graph.microsoft.com/v1.0/users/{Config.EMAIL_ACCOUNT}/mailFolders/Inbox/childFolders"
            data = {"displayName": "procesados"}
            response = requests.post(create_url, headers=self.headers, json=data)
            response.raise_for_status()

            folder_id = response.json()["id"]
            logger.info("📂 Carpeta 'Procesados' creada")
            return folder_id

        except requests.RequestException as e:
            logger.error(f"Error obteniendo/creando carpeta Procesados: {e}")
            raise EmailServiceException(f"Error con la carpeta Procesados: {e}")

    def move_to_processed(self, message_id: str) -> bool:
        """Mueve un correo procesado a la carpeta 'Procesados'."""
        try:
            url = f"https://graph.microsoft.com/v1.0/users/{Config.EMAIL_ACCOUNT}/messages/{message_id}/move"
            data = {"destinationId": self.processed_folder_id}

            response = requests.post(url, headers=self.headers, json=data)
            response.raise_for_status()

            logger.info(f"📨 Correo {message_id} movido a Procesados")
            return True
        except requests.RequestException as e:
            logger.error(f"Error moviendo correo a Procesados: {e}")
            return False

    def get_latest_unprocessed_email(self) -> Optional[Dict]:
        """
        Obtiene el correo más reciente del Inbox (1 solo),
        verifica si ya fue procesado (si está en 'Procesados')
        y lo retorna si está pendiente.
        """
        try:
            url = f"https://graph.microsoft.com/v1.0/users/{Config.EMAIL_ACCOUNT}/mailFolders/Inbox/messages"
            params = {"$top": 1, "$orderby": "receivedDateTime desc"}

            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()

            emails = response.json().get("value", [])
            if not emails:
                return None

            latest = emails[0]  # solo el primero
            logger.info(
                f"📩 Último correo en Inbox: {latest['id']} recibido {latest['receivedDateTime']}"
            )
            return latest

        except Exception as e:
            logger.error(f"Error obteniendo el último correo: {e}")
            return None
