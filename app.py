import time
import signal
import sys
from config.settings import Config
from src.services.auth_service import AuthService
from src.services.email_service import EmailService
from src.services.sharepoint_service import SharePointService
from src.utils.logger import setup_logger
from src.utils.exceptions import EmailProcessorException

logger = setup_logger(__name__)

# Variable global para controlar la ejecución
running = True


def signal_handler(signum, frame):
    """Manejar señales de interrupción"""
    global running
    logger.info("🛑 Señal de interrupción recibida. Deteniendo procesador...")
    running = False


def main():
    """Función principal del procesador automático"""
    global running

    # Registrar manejador de señales
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    logger.info("🚀 Iniciando Email Processor Automático")
    logger.info("=" * 50)

    try:
        # Validar configuración
        Config.validate()
        logger.info("✅ Variables de entorno validadas")

        # Mostrar configuración
        logger.info(f"📧 Email: {Config.EMAIL_ACCOUNT}")
        logger.info(f"🔄 Intervalo: {Config.CHECK_INTERVAL} segundos")
        logger.info(f"📄 Identificador PDF: {Config.PDF_IDENTIFIER}")
        logger.info(f"📁 Carpeta destino: {Config.TARGET_FOLDER}")
        logger.info(f"🌐 SharePoint: {Config.SITE_HOSTNAME}/{Config.SITE_PATH}")
        logger.info("=" * 50)

    except ValueError as e:
        logger.error(f"❌ Error de configuración: {e}")
        sys.exit(1)

    processed_emails = set()
    retry_count = 0
    max_retries = 3

    while running and retry_count < max_retries:
        try:
            # Inicializar servicios
            logger.info("🔧 Inicializando servicios...")
            auth_service = AuthService()
            token = auth_service.get_access_token()

            email_service = EmailService(token)
            sharepoint_service = SharePointService(token)

            if not sharepoint_service.initialize():
                raise Exception("Error inicializando SharePoint service")

            logger.info("✅ Servicios inicializados correctamente")
            logger.info(f"🔄 Monitoreando emails... (Ctrl+C para detener)")

            # Reset retry count después de inicialización exitosa
            retry_count = 0
            token_refresh_counter = 0

            # Loop principal de procesamiento
            while running:
                try:
                    # Refrescar token cada 50 iteraciones (~1 hora si CHECK_INTERVAL=10)
                    if token_refresh_counter >= 50:
                        logger.info("🔄 Refrescando token de acceso...")
                        token = auth_service.get_access_token()
                        email_service = EmailService(token)
                        sharepoint_service = SharePointService(token)
                        sharepoint_service.initialize()
                        token_refresh_counter = 0

                    # Obtener email más reciente no procesado
                    latest_email = email_service.get_latest_unprocessed_email(
                        processed_emails
                    )

                    if latest_email:
                        email_id = latest_email["id"]
                        subject = latest_email.get("subject", "Sin asunto")
                        received_time = latest_email.get("receivedDateTime")

                        logger.info(f"📩 Nuevo correo: {subject}")
                        logger.info(f"🕐 Recibido: {received_time}")

                        # Extraer PDF del email
                        pdf_link = email_service.extract_pdf_from_email(latest_email)

                        if pdf_link:
                            file_name = pdf_link.split("/")[-1].split("?")[0]
                            logger.info(f"📄 PDF encontrado: {file_name}")

                            # Obtener ID del archivo y copiarlo
                            file_id = (
                                sharepoint_service.get_drive_item_id_from_share_link(
                                    pdf_link
                                )
                            )
                            success = sharepoint_service.copy_file(file_id, file_name)

                            if success:
                                logger.info(f"✅ Procesamiento completado: {file_name}")
                            else:
                                logger.warning(f"⚠️ Error procesando: {file_name}")
                        else:
                            logger.info(
                                "📧 Email sin PDF válido o identificador incorrecto"
                            )

                        # Marcar email como procesado
                        processed_emails.add(email_id)
                        logger.info("-" * 30)

                    # Esperar antes de la siguiente verificación
                    time.sleep(Config.CHECK_INTERVAL)
                    token_refresh_counter += 1

                except Exception as e:
                    logger.error(f"⚠️ Error en loop de procesamiento: {e}")
                    logger.info(
                        f"🔄 Continuando en {Config.CHECK_INTERVAL} segundos..."
                    )
                    time.sleep(Config.CHECK_INTERVAL)

            # Si llegamos aquí, fue detenido intencionalmente
            logger.info("🛑 Procesador detenido por el usuario")
            break

        except Exception as e:
            retry_count += 1
            logger.error(f"❌ Error crítico (intento {retry_count}/{max_retries}): {e}")

            if retry_count < max_retries and running:
                wait_time = 30 * retry_count  # Espera incremental
                logger.info(f"🔄 Reintentando en {wait_time} segundos...")

                # Esperar con verificación de interrupción
                for _ in range(wait_time):
                    if not running:
                        break
                    time.sleep(1)
            else:
                logger.error("❌ Máximo de reintentos alcanzado")
                break

    logger.info("🏁 Email Processor finalizado")


if __name__ == "__main__":
    main()
