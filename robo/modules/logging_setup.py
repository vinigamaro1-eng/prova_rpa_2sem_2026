import logging
import os
from logging.handlers import RotatingFileHandler

def configurar_log() -> logging.Logger:
    os.makedirs("saida/logs", exist_ok=True)
    logger = logging.getLogger("robo")
    logger.setLevel(logging.INFO)
    handler = RotatingFileHandler(
        "saida/logs/robo.log",
        maxBytes=1024*1024,  
        backupCount=3,
        encoding="utf-8",
    )
    formato = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    handler.setFormatter(formato)
    logger.addHandler(handler)
    return logger