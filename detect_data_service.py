import pdfplumber
import openai
from src.utils.logger import setup_logger
# Configurar tu API Key de OpenAI
openai.api_key = "TU_API_KEY_AQUI"
logger = setup_logger(__name__)


def leer_pdf(ruta_pdf):
    """
    Lee un PDF y retorna su texto completo.
    """
    texto_completo = ""
    with pdfplumber.open(ruta_pdf) as pdf:
        for pagina in pdf.pages:
            texto_completo += pagina.extract_text() + "\n"

    logger.info("Finalizada la lectura del PDF")
    return texto_completo


def procesar_con_chatgpt(pdf_text):
    """
    Envía el texto y un prompt adicional a ChatGPT y retorna la respuesta.
    """
    # Construimos el prompt completo
    prompt = f"""
    Del siguiente texto de un PDF, identifica los parámetros y clasifícalos según estas tablas de Seatable:
    - campaigns: campaign_name, market, planned_budget, ketchum_po, total_budget, status, client_contact, priority, account_executive, notes, media_plans, brand, customer
    - invoices: invoice_number, amount, due_date, status, vendor, campaign
    - contracts: contract_id, client_name, start_date, end_date, total_value, status
    
    Devuelve SOLO un JSON con esta estructura:
    {{
      "campaigns": {{...}},
      "invoices": {{...}},
      "contracts": {{...}}
    }}
    Si una tabla no tiene datos, pon null.

    Texto PDF:
    {pdf_text}
    """

    respuesta = openai.ChatCompletion.create(
        model="gpt-4o-mini",  # Modelo GPT-5 mini equivalente
        messages=[
            {
                "role": "system",
                "content": "Eres un asistente experto en extraer información de documentos.",
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0,
    )

    # Retornamos la respuesta de ChatGPT
    logger.info("Respuesta recibida de ChatGPT")
    return respuesta["choices"][0]["message"]["content"]


def procesar_pdf():
    """
    Función principal que lee el PDF, extrae el texto y lo procesa con ChatGPT.
    """
    ruta_pdf = r"C:\Users\JuanDavidMontoya\Desktop\OOPS\detect_data_service.py"
    texto = leer_pdf(ruta_pdf)
    resultado = procesar_con_chatgpt(texto)
    return resultado


# Inicializar cliente con tu token
