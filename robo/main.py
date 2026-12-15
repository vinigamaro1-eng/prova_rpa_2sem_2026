import sys
from config import settings
from modules import lote
from modules.logging_setup import configurar_log
from modules import erp_desktop
import time
from modules import catalogo
from modules import faturas
from modules import erp_api
from modules import email_resumo
from modules import portal
import logging
from modules.estado import limpar_estado

configurar_log()

def rodar_api() -> int:
    return erp_api.executar_erp(settings.ERP_TOKEN, settings.MAX_RETRIES)

def rodar_catalogo() -> int:
    return catalogo.executar_catalogo()

def rodar_email() -> int:
    return email_resumo.enviar_resumo()

def rodar_faturas() -> int:
    return faturas.executar_faturas(settings.LIMITE_ALCADA)

def rodar_portal() -> int:
    return portal.executar_portal(settings.PORTAL_USUARIO, settings.PORTAL_SENHA,
                                  settings.LIMITE_ALCADA, settings.TIMEOUT_SEGUNDOS)

def mostrar_config():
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


def rodar_lote() -> int:
    return lote.executar_lote(settings.LIMITE_ALCADA, settings.LIMITE_MARKETING)

def rodar_tudo() -> int:
    etapas = [
        ("lote", rodar_lote),
        ("catalogo", rodar_catalogo),
        ("faturas", rodar_faturas),
        ("erp", rodar_api),
        ("portal", rodar_portal),
        ("email", rodar_email),
    ]
    falhas = 0
    for nome, funcao in etapas:
        try:
            codigo = funcao()
        except Exception as erro:
            logging.getLogger("robo").error("etapa %s falhou: %s", nome, type(erro).__name__)
            codigo = 1
        if codigo != 0:
            falhas += 1
    return 1 if falhas else 0

def rodar_erp() -> int:
    print("Clique no campo ID do ERP. Comecando em 5 segundos...")
    time.sleep(5)
    lancados = erp_desktop.lancar_aprovados("saida/lote_resultado.csv")
    print(lancados, "pagamentos lancados")
    return 0 if lancados > 0 else 1

def menu():
    opcoes = {
        "1": ("Exibir configuracao", mostrar_config),
        "2": ("Processar lotes", rodar_lote),
        "3": ("Lançar aprovados no ERP (desktop)", rodar_erp),
        "4": ("Gerar catalogo", rodar_catalogo),
        "5": ("Processar faturas", rodar_faturas),
        "6": ("Lancar no ERP via API", rodar_api),
        "7": ("Aprovar no portal", rodar_portal),
        "8": ("Enviar e-mail de resumo", rodar_email),
        "9": ("Executar tudo", rodar_tudo),
    }
    while True:
        print()
        for numero, (nome, funcao) in opcoes.items():
            print(f"{numero} - {nome}")
        print("0 - Sair")
        opcao = input("Escolha: ").strip()
        if opcao == "0":
            break
        if opcao in opcoes:
            try:
                opcoes[opcao][1]()          
            except Exception as e:
                print(f"Erro: {e}")
        else:
            print("Opcao invalida")

if len(sys.argv) > 1:
    comando = sys.argv[1]
else:
    comando = ""

if comando == "config":
    mostrar_config()
elif comando == "lote":
    sys.exit(rodar_lote())
elif comando == "desktop":
    sys.exit(rodar_erp())
elif comando == "email":
    sys.exit(rodar_email())
elif comando == "tudo":
    if "--limpar-estado" in sys.argv:
        limpar_estado()
    sys.exit(rodar_tudo())
elif comando == "portal":
    sys.exit(rodar_portal())
elif comando == "faturas":
    sys.exit(rodar_faturas())
elif comando == "erp":
    sys.exit(rodar_api())
elif comando == "catalogo":
    sys.exit(rodar_catalogo())
elif comando == "":
    menu()
else:
    print("Comando desconhecido")
    sys.exit(1)