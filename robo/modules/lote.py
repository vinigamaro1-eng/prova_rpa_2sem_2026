import csv
from datetime import datetime
import pandas as pd
import logging

PESOS_1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
PESOS_2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
logger = logging.getLogger("robo")

def ler_lote(caminho: str) -> list[dict]:
    with open(caminho, encoding="utf-8") as arquivo:
        leitor = csv.DictReader(arquivo, delimiter=";")
        return list(leitor)

def normalizar_valor(texto: str) -> float | None:
    texto = texto.strip()
    texto = texto.replace("R$", "")
    texto = texto.strip()
    if "," in texto:
        texto = texto.replace(".", "")  
        texto = texto.replace(",", ".")  
    if not texto:
        return None
    try:
        return float(texto)
    except ValueError:
        return None   

def normalizar_data(texto: str) -> str | None:
    texto = texto.strip()
    try:
        data = datetime.strptime(texto, "%d/%m/%Y")    # formato dd/mm/aaaa
        return data.strftime("%d/%m/%Y")
    except ValueError:
        pass
    try:
        data = datetime.strptime(texto, "%Y-%m-%d")    # formato aaaa-mm-dd
        return data.strftime("%d/%m/%Y")
    except ValueError:
        return None

def so_digitos(texto: str) -> str:
    resultado = ""
    for c in texto:
        if c.isdigit():
            resultado += c
    return resultado

def validar_cnpj(cnpj: str) -> bool:
    so_numero = ""
    cnpj = cnpj.strip()
    for c in cnpj:
        if c.isdigit():
            so_numero += c
    cnpj = so_numero
    if len(cnpj) != 14:
        return False
    numeros = [int(c) for c in cnpj]
    d1 = calcular_digito(numeros[:12], PESOS_1)
    d2 = calcular_digito(numeros[:12]+[d1], PESOS_2)
    return numeros[12] == d1 and numeros[13] == d2

def formatar_cnpj(cnpj: str) -> str:
    return f"{cnpj[:2]}.{cnpj[2:5]}.{cnpj[5:8]}/{cnpj[8:12]}-{cnpj[12:]}"

def calcular_digito(digitos: list[int], pesos: list[int]) -> int:
    soma = 0
    for i in range(len(digitos)):
        soma = soma + digitos[i] * pesos[i]
    resto = soma % 11
    if resto < 2:
        return 0
    else:
        return 11 - resto

def decidir_status(valor: float | None, cnpj_ok: bool, categoria: str | None,
                   limite_alcada: float, limite_marketing: float) -> str:
    if valor is None or valor <= 0:
        return "ERRO_CRITICO"
    if not cnpj_ok:
        return "REJEITADO_CADASTRO"
    if valor > limite_alcada:
        return "AUDITORIA"
    if categoria == "Marketing" and valor > limite_marketing:
        return "AUDITORIA"
    return "APROVADO"

def processar_lote(nome: str, linhas: list[dict], categorias: dict[str, str],
                   limite_alcada: float, limite_marketing: float) -> list[dict]:
    resultado = []
    i = -1
    for i, linha in enumerate(linhas):
        valor = normalizar_valor(linha["valor"])
        cnpj_ok = validar_cnpj(linha["cnpj_fornecedor"])
        categoria = categorias.get(so_digitos(linha["cnpj_fornecedor"]))
        status = decidir_status(valor, cnpj_ok, categoria, limite_alcada, limite_marketing)
        if status == "ERRO_CRITICO":
            logger.error("%s %s status=%s", nome, linha["id_pagamento"], status)
        elif status in ("AUDITORIA", "REJEITADO_CADASTRO"):
            logger.warning("%s %s status=%s", nome, linha["id_pagamento"], status)
        else:
            logger.info("%s %s status=%s", nome, linha["id_pagamento"], status)
        if status == "ERRO_CRITICO":
            cnpj_saida = ""
            valor_saida = ""
            venc_saida = ""
        elif status == "REJEITADO_CADASTRO":
            cnpj_saida = linha["cnpj_fornecedor"].strip()
            valor_saida = f"{valor:.2f}"
            venc_saida = normalizar_data(linha["vencimento"]) or ""
        else:
            cnpj_saida = formatar_cnpj(so_digitos(linha["cnpj_fornecedor"]))
            valor_saida = f"{valor:.2f}"
            venc_saida = normalizar_data(linha["vencimento"]) or ""
        resultado.append({
            "lote": nome,
            "id_pagamento": linha["id_pagamento"],
            "cnpj": cnpj_saida,
            "valor": valor_saida,
            "vencimento": venc_saida,
            "status": status,
        })
        if status == "ERRO_CRITICO":
            break
    for linha in linhas[i + 1:]:
        resultado.append({
            "lote": nome,
            "id_pagamento": linha["id_pagamento"],
            "cnpj": "",
            "valor": "",
            "vencimento": "",
            "status": "NAO_PROCESSADO",
        })
    return resultado

def gravar_resultado(linhas: list[dict], caminho: str) -> None:
    colunas = ["lote", "id_pagamento", "cnpj", "valor", "vencimento", "status"]
    with open(caminho, "w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=colunas)
        escritor.writeheader()
        escritor.writerows(linhas)

def carregar_categorias(caminho: str) -> dict[str, str]:
    tabela = pd.read_excel(caminho, dtype=str)
    categorias = {}
    for _, linha in tabela.iterrows():
        chave = so_digitos(linha["documento"])
        categorias[chave] = linha["categoria"]
    return categorias

def executar_lote(limite_alcada: float, limite_marketing: float) -> int:
    todas = []
    categorias = carregar_categorias("../dados/fornecedores.xlsx")
    for nome in ["lote_01", "lote_02", "lote_03"]:
        try:
            linhas = ler_lote(f"../dados/lotes/{nome}.csv")
        except FileNotFoundError:
            logger.error("Arquivo do %s nao encontrado", nome)
            continue
        todas = todas + processar_lote(nome, linhas, categorias, limite_alcada, limite_marketing)
    gravar_resultado(todas, "saida/lote_resultado.csv")
    print(len(todas), "linhas gravadas")
    return 0

if __name__ == "__main__":
    print(carregar_categorias("../dados/fornecedores.xlsx"))
    executar_lote(10000.0, 5000.0)