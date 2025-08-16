import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Microsoft Graph Configuration
    EMAIL_ACCOUNT = os.getenv("EMAIL_ACCOUNT")
    CLIENT_ID = os.getenv("CLIENT_ID")
    CLIENT_SECRET = os.getenv("CLIENT_SECRET")
    TENANT_ID = os.getenv("TENANT_ID")
    SCOPES = [os.getenv("SCOPES", "https://graph.microsoft.com/.default")]
    AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
    
    # Application Configuration
    CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", 10))
    PDF_IDENTIFIER = os.getenv("PDF_IDENTIFIER")
    
    # SharePoint Configuration
    SITE_HOSTNAME = os.getenv("SITE_HOSTNAME", "ilbgsas.sharepoint.com")
    SITE_PATH = os.getenv("SITE_PATH", "DocumentosProyecto")
    TARGET_FOLDER = os.getenv("TARGET_FOLDER", "Recibido")
    LIBRARY_NAME = os.getenv("LIBRARY_NAME", "Documents")
    
    @classmethod
    def validate(cls):
        """Validar que todas las variables requeridas estén configuradas"""
        required_vars = [
            'EMAIL_ACCOUNT', 'CLIENT_ID', 'CLIENT_SECRET', 
            'TENANT_ID', 'PDF_IDENTIFIER'
        ]
        
        missing = []
        for var in required_vars:
            if not getattr(cls, var):
                missing.append(var)
        
        if missing:
            raise ValueError(f"Variables de entorno faltantes: {', '.join(missing)}")
        
        return True