import requests
import base64
from typing import List, Dict, Optional
from config.settings import Config
from ..utils.exceptions import SharePointException
from ..utils.logger import setup_logger

logger = setup_logger(__name__)


class SharePointService:
    def __init__(self, token: str):
        self.token = token
        self.headers = {"Authorization": f"Bearer {token}"}
        self.site_id = None
        self.drive_id = None

    def initialize(self) -> bool:
        """Inicializar servicio obteniendo site_id y drive_id"""
        try:
            self.site_id = self.get_site_id()
            self.drive_id = self.get_drive_id()
            return True
        except Exception as e:
            logger.error(f"Error inicializando SharePoint service: {e}")
            return False

    def get_site_id(self) -> str:
        """Obtener site_id"""
        try:
            url = f"https://graph.microsoft.com/v1.0/sites/{Config.SITE_HOSTNAME}:/sites/{Config.SITE_PATH}"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()

            site = response.json()
            site_id = site["id"]
            logger.info(f"🔹 Site ID obtenido: {site_id}")
            return site_id

        except requests.RequestException as e:
            raise SharePointException(f"Error obteniendo site_id: {e}")

    def get_drive_id(self) -> str:
        """Obtener drive_id de la librería especificada"""
        try:
            url = f"https://graph.microsoft.com/v1.0/sites/{self.site_id}/drives"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()

            drives = response.json().get("value", [])
            drive = next((d for d in drives if d["name"] == Config.LIBRARY_NAME), None)

            if not drive:
                raise SharePointException(
                    f"No se encontró la librería '{Config.LIBRARY_NAME}'"
                )

            drive_id = drive["id"]
            logger.info(f"🔹 Drive ID obtenido: {drive_id} ({Config.LIBRARY_NAME})")
            return drive_id

        except Exception as e:
            raise SharePointException(f"Error obteniendo drive_id: {e}")

    def get_drive_item_id_from_share_link(self, share_link: str) -> str:
        """Obtener driveItem-id a partir del link de SharePoint"""
        try:
            encoded_link = (
                base64.urlsafe_b64encode(share_link.encode()).decode().rstrip("=")
            )
            url = f"https://graph.microsoft.com/v1.0/shares/u!{encoded_link}/driveItem"

            response = requests.get(url, headers=self.headers)
            response.raise_for_status()

            item = response.json()
            file_id = item["id"]
            logger.info(f"🔹 driveItem ID obtenido: {file_id}")
            return file_id

        except requests.RequestException as e:
            raise SharePointException(f"Error obteniendo driveItem: {e}")

    def copy_file(
        self, file_id: str, file_name: str, target_folder_path: str = None
    ) -> bool:
        """Copiar archivo a carpeta destino"""
        try:
            target_path = target_folder_path or Config.TARGET_FOLDER
            url = f"https://graph.microsoft.com/v1.0/drives/{self.drive_id}/items/{file_id}/copy"

            headers = {**self.headers, "Content-Type": "application/json"}
            data = {
                "parentReference": {
                    "driveId": self.drive_id,
                    "path": f"/{target_path}",
                },
                "name": file_name,
            }

            response = requests.post(url, headers=headers, json=data)

            if response.status_code in (202, 200):
                logger.info(f"✅ Archivo '{file_name}' copiado a '{target_path}'")
                return True
            else:
                logger.error(
                    f"Error copiando archivo: {response.status_code}, {response.text}"
                )
                return False

        except Exception as e:
            logger.error(f"Error en copy_file: {e}")
            return False
