import os
from dotenv import load_dotenv
load_dotenv()

BOT_NAME = os.getenv("BOT_NAME", "FINANCEROBO")
print(BOT_NAME, type(BOT_NAME))

MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
print(MAX_RETRIES, type(MAX_RETRIES))

TIMEOUT_SEGUNDOS = float(os.getenv("TIMEOUT_SEGUNDOS", "10.0"))
print(TIMEOUT_SEGUNDOS, type(TIMEOUT_SEGUNDOS))

LIMITE_ALCADA = float(os.getenv("LIMITE_ALCADA", "10000.00"))
print(LIMITE_ALCADA, type(LIMITE_ALCADA))

LIMITE_MARKETING = float(os.getenv("LIMITE_MARKETING", "5000.00"))
print(LIMITE_MARKETING, type(LIMITE_MARKETING))

MODO_PRODUCAO = os.getenv("MODO_PRODUCAO", "False").lower() == "true"
print(MODO_PRODUCAO, type(MODO_PRODUCAO))