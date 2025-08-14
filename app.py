import os
import time
import requests
from msal import ConfidentialClientApplication
from dotenv import load_dotenv
from datetime import datetime
from bs4 import BeautifulSoup

# ====================
# Cargar variables de entorno
# ====================
load_dotenv()
EMAIL_ACCOUNT = os.getenv("EMAIL_ACCOUNT")
CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
TENANT_ID = os.getenv("TENANT_ID")
BODY_KEYWORD = os.getenv("BODY_KEYWORD", "documento de prueba")
CHECK_INTERVAL = 10  # segundos
SCOPES = ["https://graph.microsoft.com/.default"]
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"

# ====================
# Obtener token
# ====================
def get_access_token():
    app = ConfidentialClientApplication(
        CLIENT_ID,
        authority=AUTHORITY,
        client_credential=CLIENT_SECRET
    )
    token_result = app.acquire_token_for_client(scopes=SCOPES)
    if "access_token" not in token_result:
        raise Exception(f"Error al obtener token: {token_result.get('error_description')}")
    print("🔹 Token truncado:", token_result['access_token'][:50], "...")
    return token_result['access_token']

# ====================
# Revisar Inbox por body
# ====================
def check_email_body(token, keyword):
    url = f"https://graph.microsoft.com/v1.0/users/{EMAIL_ACCOUNT}/mailFolders/Inbox/messages"
    headers = {
        "Authorization": f"Bearer {token}",
        "ConsistencyLevel": "eventual"
    }
    params = {
        "$top": 10,
        "$orderby": "receivedDateTime desc"
    }
    resp = requests.get(url, headers=headers, params=params)
    print("🔹 Inbox status:", resp.status_code)
    messages = resp.json().get("value", [])
    for msg in messages:
        body_content = msg.get("body", {}).get("content", "").lower()
        if keyword.lower() in body_content:
            print(f"📩 Correo encontrado: {msg['subject']} | Recibido: {msg['receivedDateTime']}")
            return msg
    return None

# ====================
# Extraer link de SharePoint del body HTML
# ====================
def extract_sharepoint_link(html_content):
    soup = BeautifulSoup(html_content, "html.parser")
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if href.lower().endswith(".pdf"):
            return href
    return None

# ====================
# Descargar archivo desde SharePoint
# ====================
def download_from_sharepoint(token, file_url):
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(file_url, headers=headers)
    if resp.status_code == 200:
        filename = file_url.split("/")[-1]
        with open(filename, "wb") as f:
            f.write(resp.content)
        print(f"📄 PDF descargado: {filename}")
        return filename
    else:
        print(f"⚠️ Error al descargar archivo: {resp.status_code}")
        return None

# ====================
# Flujo principal
# ====================
if __name__ == "__main__":
    token = get_access_token()

    print(f"⏳ Buscando correo con '{BODY_KEYWORD}' en el body...")
    found_email = None
    while not found_email:
        found_email = check_email_body(token, BODY_KEYWORD)
        if not found_email:
            print(f"⏳ No se encontró correo. Reintentando en {CHECK_INTERVAL}s...")
            time.sleep(CHECK_INTERVAL)

    # Extraer link del body HTML del correo
    html_body = found_email.get("body", {}).get("content", "")
    file_url = extract_sharepoint_link(html_body)
    if file_url:
        pdf_file = download_from_sharepoint(token, file_url)
        if pdf_file:
            with open("log_envio_recepcion.txt", "a") as log:
                log.write(f"{datetime.now()} | {EMAIL_ACCOUNT} | {pdf_file}\n")
            print("✅ Log actualizado")
    else:
        print("⚠️ No se encontró link al PDF en el body del correo.")
