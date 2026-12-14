import logging
import os
from logging.handlers import RotatingFileHandler

def configurar_log() -> logging.Logger:
    os.makedirs("saida/logs", exist_ok=True)
    logger = logging.getLogger("robo")
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    handler = RotatingFileHandler(
        "saida/logs/robo.log",
        maxBytes=1024*1024,  
        backupCount=3,
        encoding="utf-8",
    )
    formato = logging.Formatter("%(asctime)s %(levelname)s [%(threadName)s] %(message)s")
    handler.setFormatter(formato)
    logger.addHandler(handler)
    console = logging.StreamHandler()
    console.setFormatter(formato)
    logger.addHandler(console)
    return logger