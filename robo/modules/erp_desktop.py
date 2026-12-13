import os
import time
import pyautogui
import subprocess
import csv

pyautogui.PAUSE = 0.3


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
    os.makedirs("saida/evidencias", exist_ok=True)
    subprocess.run(["screencapture", "-x", f"saida/evidencias/{id_pagamento}.png"], check=True)

def lancar_aprovados(caminho_csv: str) -> int:
    enviados = 0
    with open(caminho_csv, encoding="utf-8") as arquivo:
        for linha in csv.DictReader(arquivo):
            if linha["status"] != "APROVADO":
                continue
            valor = linha["valor"].replace(".", ",")
            preencher_pagamento(linha["id_pagamento"], linha["cnpj"], valor, linha["vencimento"])
            enviados += 1
    return enviados

if __name__ == "__main__":
    print("Clique no campo ID do ERP. Comecando em 5 segundos...")
    time.sleep(5)
    print(lancar_aprovados("saida/lote_resultado.csv"), "pagamentos lancados")