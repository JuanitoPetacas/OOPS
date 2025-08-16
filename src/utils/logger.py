import logging
import sys


def setup_logger(name="email_processor", level=logging.INFO):
    """Configurar logger con formato personalizado"""
    logger = logging.getLogger(name)
    logger.setLevel(level)

    if not logger.handlers:
        # Handler para consola
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger
