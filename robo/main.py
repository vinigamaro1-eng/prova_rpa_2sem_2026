import sys
from config import settings
from modules import lote
from modules.logging_setup import configurar_log

configurar_log()

if len(sys.argv) > 1:
    comando = sys.argv[1]
else:
    comando = ""

if comando == "config":
    configs = {
    "BOT_NAME": settings.BOT_NAME,
    "MAX_RETRIES": settings.MAX_RETRIES,
    "TIMEOUT_SEGUNDOS": settings.TIMEOUT_SEGUNDOS,
    "LIMITE_ALCADA": settings.LIMITE_ALCADA,
    "LIMITE_MARKETING": settings.LIMITE_MARKETING,
    "MODO_PRODUCAO": settings.MODO_PRODUCAO,
    "PORTAL_USUARIO": settings.PORTAL_USUARIO,
    "PORTAL_SENHA": settings.PORTAL_SENHA,
    "ERP_TOKEN": settings.ERP_TOKEN,
    }
    segredos = ["PORTAL_USUARIO", "PORTAL_SENHA", "ERP_TOKEN"]

    for nome, valor in configs.items():
        tipo = type(valor)
        if nome in segredos:
            valor = "****"
        print(nome, valor, tipo)
elif comando == "lote":
    categorias = lote.carregar_categorias("../dados/fornecedores.xlsx")
    codigo = lote.executar_lote(settings.LIMITE_ALCADA, settings.LIMITE_MARKETING)
    sys.exit(codigo)