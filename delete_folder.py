# delete_folder.py
import requests
from config.settings import Config
from src.services.auth_service import AuthService

# Obtener token
auth_service = AuthService()
token = auth_service.get_access_token()

headers = {"Authorization": f"Bearer {token}"}

# ID de la carpeta que quieres borrar (la que se creó automáticamente)
folder_id_a_borrar = "AAMkAGJjNWQ0M2YxLWNmZTYtNGU2OS05MmQ3LTZkNmNkNDE5ODkwMQAuAAAAAAA8wmpSDlXVQp0W2eNtXlV0AQBshbxE2_mrSIrU550HwHKOAAAlXbQaAAA="

url = f"https://graph.microsoft.com/v1.0/users/{Config.EMAIL_ACCOUNT}/mailFolders/{folder_id_a_borrar}"
response = requests.delete(url, headers=headers)

if response.status_code == 204:
    print("📂 Carpeta borrada correctamente")
else:
    print("❌ Error borrando carpeta:", response.text)
