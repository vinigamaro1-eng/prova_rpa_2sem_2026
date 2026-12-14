import os
import pandas as pd
import smtplib
import logging
from email.message import EmailMessage

logger = logging.getLogger("robo")

def _linhas_csv(caminho: str) -> int:
    return len(pd.read_csv(caminho)) if os.path.exists(caminho) else 0

def montar_resumo() -> str:
    linhas = []
    if os.path.exists("saida/lote_resultado.csv"):
        contagem = pd.read_csv("saida/lote_resultado.csv")["status"].value_counts()
        for status, qtd in contagem.items():
            linhas.append(f"Pagamentos {status}: {qtd}")

    if os.path.exists("saida/relatorio_faturas.xlsx"):
        abas = pd.read_excel("saida/relatorio_faturas.xlsx", sheet_name=None)
        linhas.append(f"Faturas validas: {len(abas['faturas'])}")
        linhas.append(f"Faturas pendentes: {len(abas['pendencias'])}")
        linhas.append(f"Anomalias: {len(abas['anomalias'])}")

    linhas.append(f"Lancamentos no ERP: {_linhas_csv('saida/lancamentos_erp.csv')}")
    linhas.append(f"Aprovacoes no portal: {_linhas_csv('saida/portal_aprovacoes.csv')}")
    linhas.append(f"Produtos no catalogo: {_linhas_csv('saida/catalogo.csv')}")
    return "\n".join(linhas)

def enviar_resumo() -> int:
    remetente = os.getenv("EMAIL_REMETENTE")
    destinatario = os.getenv("EMAIL_DESTINATARIO")
    if not remetente or not destinatario:
        logger.error("EMAIL_REMETENTE ou EMAIL_DESTINATARIO nao configurados")
        return 1

    msg = EmailMessage()
    msg["Subject"] = "[RPA ContaFacil] Resumo da execucao"
    msg["From"] = remetente
    msg["To"] = destinatario
    msg.set_content(montar_resumo())
    with open("saida/relatorio_faturas.xlsx", "rb") as arquivo:
        msg.add_attachment(
            arquivo.read(), maintype="application",
            subtype="vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename="relatorio_faturas.xlsx")

    host = os.getenv("SMTP_HOST", "localhost")
    porta = int(os.getenv("SMTP_PORT", "1025"))
    timeout = float(os.getenv("TIMEOUT_SEGUNDOS", "10"))
    try:
        with smtplib.SMTP(host, porta, timeout=timeout) as smtp:
            smtp.send_message(msg)
    except (OSError, smtplib.SMTPException) as erro:
        logger.error("Falha ao enviar e-mail: %s", erro)
        return 1
    logger.info("E-mail de resumo enviado")
    return 0