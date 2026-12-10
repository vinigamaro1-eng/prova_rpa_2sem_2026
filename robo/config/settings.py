import os
from dotenv import load_dotenv
load_dotenv()

BOT_NAME = os.getenv("BOT_NAME", "FINANCEROBO")

MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))

TIMEOUT_SEGUNDOS = float(os.getenv("TIMEOUT_SEGUNDOS", "10.0"))

LIMITE_ALCADA = float(os.getenv("LIMITE_ALCADA", "10000.00"))

LIMITE_MARKETING = float(os.getenv("LIMITE_MARKETING", "5000.00"))

MODO_PRODUCAO = os.getenv("MODO_PRODUCAO", "False").lower() == "true"

PORTAL_USUARIO = os.getenv("PORTAL_USUARIO", "")

PORTAL_SENHA = os.getenv("PORTAL_SENHA", "")

ERP_TOKEN = os.getenv("ERP_TOKEN", "")  
