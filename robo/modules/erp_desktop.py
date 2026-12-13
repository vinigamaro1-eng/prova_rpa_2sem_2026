import os
import time
import pyautogui
import subprocess
import csv
import logging

logger = logging.getLogger("robo")
pyautogui.PAUSE = 0.3
pyautogui.FAILSAFE = True

def preencher_pagamento(id_pagamento: str, cnpj: str, valor: str, vencimento: str) -> None:
    pyautogui.press("capslock")
    pyautogui.write(id_pagamento)
    pyautogui.press("capslock")
    pyautogui.press("tab")
    pyautogui.write(cnpj)
    pyautogui.press("tab")
    pyautogui.write(valor)
    pyautogui.press("tab")
    pyautogui.write(vencimento)
    pyautogui.press("tab")
    pyautogui.press("enter")
    time.sleep(1)

TITULO_ERP = "ERP Legado - Contas a Pagar"

def erp_aberto() -> bool:
    resultado = subprocess.run(
        ["osascript", "-e",
         'tell application "System Events" to get name of every window of every process'],
        capture_output=True, text=True
    )
    return TITULO_ERP in resultado.stdout

def lancar_aprovados(caminho_csv: str) -> int:
    if not erp_aberto():
        logger.error("ERP desktop nao esta aberto. Nada foi digitado.")
        return 0
    enviados = 0 
    with open(caminho_csv, encoding="utf-8") as arquivo:
        os.makedirs("saida/evidencias", exist_ok=True)
        subprocess.run(["screencapture", "-x", "saida/evidencias/antes.png"], check=True)  
       
        for linha in csv.DictReader(arquivo):
            if linha["status"] != "APROVADO":
                continue
            valor = linha["valor"].replace(".", ",")
            preencher_pagamento(linha["id_pagamento"], linha["cnpj"], valor, linha["vencimento"])
            enviados += 1
        subprocess.run(["screencapture", "-x", "saida/evidencias/depois.png"], check=True)   
    return enviados

if __name__ == "__main__":
    print("Clique no campo ID do ERP. Comecando em 5 segundos...")
    time.sleep(5)
    print(lancar_aprovados("saida/lote_resultado.csv"), "pagamentos lancados")