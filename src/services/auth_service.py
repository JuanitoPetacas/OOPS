from msal import ConfidentialClientApplication
from config.settings import Config
from ..utils.exceptions import AuthenticationException
from ..utils.logger import setup_logger

logger = setup_logger(__name__)


class AuthService:
    def __init__(self):
        self.app = ConfidentialClientApplication(
            Config.CLIENT_ID,
            authority=Config.AUTHORITY,
            client_credential=Config.CLIENT_SECRET,
        )

    def get_access_token(self) -> str:
        """Obtener token de acceso"""
        try:
            logger.info("🔹 Obteniendo token...")
            token_result = self.app.acquire_token_for_client(scopes=Config.SCOPES)

            if "access_token" not in token_result:
                raise AuthenticationException(
                    f"Error al obtener token: {token_result.get('error_description')}"
                )

            logger.info("✅ Token obtenido correctamente")
            return token_result["access_token"]

        except Exception as e:
            logger.error(f"Error en autenticación: {e}")
            raise AuthenticationException(str(e))
