import os
import requests
import time 
import logging
import queue
import threading
import csv 
import pandas as pd
from modules.estado import carregar_estado, salvar_estado

logger = logging.getLogger("robo")
trava = threading.Lock()

BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")

def enviar_lancamento(linha: dict, token: str) -> requests.Response:
    corpo = {
        "numero": linha["numero"],
        "documento": str(linha["documento"]),
        "vencimento": linha["vencimento"],
        "valor_brl": float(linha["valor_brl"]),
    }
    cabecalhos = {"Authorization": f"Bearer {token}"}
    timeout = float(os.getenv("TIMEOUT_SEGUNDOS", "10"))
    return requests.post(f"{BASE_URL}/api/erp/lancamentos", json=corpo,
                         headers=cabecalhos, timeout=timeout)

def lancar_com_retry(linha: dict, token: str, max_tentativas: int,
                     espera_base: float = 1.0) -> tuple[str, str, int]:
    tentativas = 0
    while tentativas < max_tentativas:
        tentativas += 1
        try:
            resposta = enviar_lancamento(linha, token)
        except (requests.ConnectionError, requests.Timeout) as erro:
            logger.warning("Falha de conexao em %s (tentativa %s): %s",
                           linha["numero"], tentativas, erro)
        else:
            if resposta.status_code == 201:
                return "LANCADO", resposta.json().get("id_erp", ""), tentativas
            if resposta.status_code == 409:
                return "JA_LANCADO", "", tentativas
            if resposta.status_code != 503:
                logger.error("Erro definitivo %s em %s", resposta.status_code, linha["numero"])
                return "FALHA", "", tentativas
            logger.warning("Servidor indisponivel em %s (tentativa %s)", linha["numero"], tentativas)
        time.sleep(espera_base * 2 ** (tentativas - 1))
    return "FALHA", "", tentativas

def trabalhador(fila: queue.Queue, resultados: list, token: str, max_tentativas: int, estado:dict) -> None:
    while True:
        linha = fila.get()
        if linha is None:
            fila.task_done()
            break
        try:
            status, id_erp, tentativas = lancar_com_retry(linha, token, max_tentativas)
            resultados.append({"numero": linha["numero"], "status": status,
                               "id_erp": id_erp, "tentativas": tentativas})
            if status in ("LANCADO", "JA_LANCADO"):
                with trava:
                    estado["erp"][linha["numero"]] = id_erp
                    salvar_estado(estado)
        finally:
            fila.task_done()

def executar_erp(token: str, max_tentativas: int, caminho_relatorio: str = "saida/relatorio_faturas.xlsx",
                 caminho_saida: str = "saida/lancamentos_erp.csv", n_threads: int = 3) -> int:
    linhas = pd.read_excel(caminho_relatorio, sheet_name="faturas",
                           dtype={"documento": str}).to_dict("records")
    fila = queue.Queue()
    resultados = []
    estado = carregar_estado()
    ja_lancados = estado.setdefault("erp", {})
    for linha in linhas:
        if linha["numero"] in ja_lancados:
            resultados.append({"numero": linha["numero"], "status": "JA_LANCADO",
                           "id_erp": ja_lancados[linha["numero"]], "tentativas": 0})
        else:
            fila.put(linha)

    threads = []
    for i in range(n_threads):
        t = threading.Thread(target=trabalhador, name=f"worker-{i + 1}",
                             args=(fila, resultados, token, max_tentativas, estado))
        t.start()
        threads.append(t)

    fila.join()
    for _ in threads:
        fila.put(None)
    for t in threads:
        t.join()

    resultados.sort(key=lambda r: r["numero"])
    os.makedirs("saida", exist_ok=True)
    with open(caminho_saida, "w", newline="", encoding="utf-8") as arquivo:
        writer = csv.DictWriter(arquivo, fieldnames=["numero", "status", "id_erp", "tentativas"])
        writer.writeheader()
        writer.writerows(resultados)

    falhas = sum(1 for r in resultados if r["status"] == "FALHA")
    print(len(resultados), "faturas processadas,", falhas, "falhas")
    return 1 if falhas else 0