import re
import logging
import pdfplumber
import pandas as pd
import os
import requests
from datetime import datetime
import glob
import asyncio
import time

logger = logging.getLogger("robo")

def extrair_numero(texto: str) -> str | None:
    m = re.search(r"NF-\d{4}-\d{4}", texto)
    return m.group(0) if m else None

def extrair_email(texto: str) -> str | None:
    m = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", texto)
    return m.group(0) if m else None

def extrair_documento(texto: str) -> str | None:
    m = re.search(r"(?:CNPJ:|Supplier ID|Tax ID:)\s*([\d./-]+)", texto)
    if not m:
        return None
    return re.sub(r"[^\d]", "", m.group(1))

def extrair_valor(texto: str) -> float | None:
    m = re.search(r"(?:VALOR TOTAL:|Total:)\s*(R\$|USD|EUR)?\s*([\d.,]+)", texto)
    if not m:
        return None
    moeda, numero = m.group(1), m.group(2)
    if moeda == "R$":
        numero = numero.replace(".", "").replace(",", ".")
    else:
        numero = numero.replace(",", "")
    return float(numero)

PADRAO_DATA = r"(\d{2}/\d{2}/\d{4}|\d{4}-\d{2}-\d{2})"

def converter_data(data: str) -> str:
    if "-" in data:
        ano, mes, dia = data.split("-")
        return f"{dia}/{mes}/{ano}"
    return data

def extrair_emissao(texto: str) -> str | None:
    m = re.search(r"(?:Emissao:|Issue date|Date:)\s*" + PADRAO_DATA, texto)
    return converter_data(m.group(1)) if m else None

def extrair_vencimento(texto: str) -> str | None:
    m = re.search(r"(?:Vencimento:|Due|Due date:)\s*" + PADRAO_DATA, texto)
    return converter_data(m.group(1)) if m else None

def ler_texto_pdf(caminho: str) -> str | None:
    try:
        with pdfplumber.open(caminho) as pdf:
            return pdf.pages[0].extract_text()
    except Exception as erro:
        logger.error("PDF ilegivel %s: %s", caminho, erro)
        return None

CAMPOS = {
    "numero": extrair_numero,
    "documento": extrair_documento,
    "emissao": extrair_emissao,
    "vencimento": extrair_vencimento,
    "valor_original": extrair_valor,
    "email_contato": extrair_email,
}

def extrair_fatura(texto: str) -> tuple[dict, list[str]]:
    dados, ausentes = {}, []
    for campo, funcao in CAMPOS.items():
        valor = funcao(texto)
        if valor is None:
            ausentes.append(campo)
        dados[campo] = valor
    return dados, ausentes

def carregar_fornecedores(caminho: str = "../dados/fornecedores.xlsx") -> dict:
    df = pd.read_excel(caminho, dtype=str)
    fornecedores = {}
    for _, linha in df.iterrows():
        chave = re.sub(r"[^\d]", "", linha["documento"])
        fornecedores[chave] = {
            "razao_social": linha["razao_social"],
            "categoria": linha["categoria"],
            "moeda": linha["moeda"],
        }
    return fornecedores

BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")

def obter_cotacao(moeda: str) -> float:
    if moeda == "BRL":
        return 1.0
    timeout = float(os.getenv("TIMEOUT_SEGUNDOS", "10"))
    resposta = requests.get(f"{BASE_URL}/api/cotacao/{moeda}-BRL", timeout=timeout)
    resposta.raise_for_status()
    dados = resposta.json()
    return float(dados[f"{moeda}BRL"]["bid"])



async def buscar_cotacoes() -> dict:
    moedas = ["USD", "EUR"]
    resultados = await asyncio.gather(
        *[asyncio.to_thread(obter_cotacao, moeda) for moeda in moedas]
    )
    return dict(zip(moedas, resultados))

def processar_pdf(caminho: str, fornecedores: dict,cotacoes: dict) -> tuple[dict | None, list[dict]]:
    arquivo = os.path.basename(caminho)
    texto = ler_texto_pdf(caminho)
    if texto is None:
        return None, [{"arquivo": arquivo, "motivo": "ARQUIVO_ILEGIVEL"}]

    dados, ausentes = extrair_fatura(texto)
    pendencias = [{"arquivo": arquivo, "motivo": f"CAMPO_AUSENTE:{campo}"} for campo in ausentes]

    fornecedor = fornecedores.get(dados["documento"])
    if dados["documento"] is not None and fornecedor is None:
        pendencias.append({"arquivo": arquivo, "motivo": "FORNECEDOR_NAO_CADASTRADO"})
    if pendencias:
        return None, pendencias

    moeda = fornecedor["moeda"]
    cotacao = cotacoes[moeda]
    linha = {
        "arquivo": arquivo,
        "numero": dados["numero"],
        "documento": dados["documento"],
        "razao_social": fornecedor["razao_social"],
        "categoria": fornecedor["categoria"],
        "emissao": dados["emissao"],
        "vencimento": dados["vencimento"],
        "moeda": moeda,
        "valor_original": dados["valor_original"],
        "cotacao": cotacao,
        "valor_brl": round(dados["valor_original"] * cotacao, 2),
        "email_contato": dados["email_contato"],
    }
    return linha, []

def detectar_anomalias(linhas: list[dict], limite_alcada: float) -> list[dict]:
    contagem = {}
    for linha in linhas:
        contagem[linha["numero"]] = contagem.get(linha["numero"], 0) + 1

    anomalias = []
    for linha in linhas:
        arquivo = linha["arquivo"]
        if contagem[linha["numero"]] > 1:
            anomalias.append({"arquivo": arquivo, "tipo": "NUMERO_DUPLICADO", "detalhe": linha["numero"]})

        emissao = datetime.strptime(linha["emissao"], "%d/%m/%Y")
        vencimento = datetime.strptime(linha["vencimento"], "%d/%m/%Y")
        if vencimento < emissao:
            anomalias.append({"arquivo": arquivo, "tipo": "VENCIMENTO_ANTES_EMISSAO",
                              "detalhe": f"{linha['emissao']} -> {linha['vencimento']}"})

        if linha["valor_brl"] > limite_alcada:
            anomalias.append({"arquivo": arquivo, "tipo": "VALOR_ACIMA_ALCADA",
                              "detalhe": f"{linha['valor_brl']:.2f}"})

    return sorted(anomalias, key=lambda a: (a["arquivo"], a["tipo"]))

COLUNAS_FATURAS = ["arquivo", "numero", "documento", "razao_social", "categoria", "emissao",
                   "vencimento", "moeda", "valor_original", "cotacao", "valor_brl", "email_contato"]

def executar_faturas(limite_alcada: float, pasta: str = "../dados/faturas",
                     saida: str = "saida/relatorio_faturas.xlsx") -> int:
    fornecedores = carregar_fornecedores()
    linhas, pendencias = [], []
    inicio = time.perf_counter()
    try:
        cotacoes = asyncio.run(buscar_cotacoes())
    except requests.RequestException as erro:
        logger.error("Falha ao buscar cotacoes: %s", erro)
        return 1
    logger.info("Cotacoes buscadas em %.2f s", time.perf_counter() - inicio)
    cotacoes["BRL"] = 1.0
    for caminho in sorted(glob.glob(f"{pasta}/*.pdf")):
        try:
            linha, pend = processar_pdf(caminho, fornecedores, cotacoes)
        except requests.RequestException as erro:
            logger.error("Falha na cotacao para %s: %s", caminho, erro)
            continue
        if linha:
            linhas.append(linha)
        pendencias.extend(pend)

    df_faturas = pd.DataFrame(linhas, columns=COLUNAS_FATURAS).sort_values("numero")
    df_pend = pd.DataFrame(pendencias, columns=["arquivo", "motivo"]).sort_values("arquivo")
    df_resumo = (df_faturas.groupby("razao_social")
                 .agg(qtd_faturas=("numero", "count"), total_brl=("valor_brl", "sum"))
                 .reset_index()
                 .sort_values("total_brl", ascending=False))
    df_resumo["total_brl"] = df_resumo["total_brl"].round(2)
    df_anom = pd.DataFrame(detectar_anomalias(linhas, limite_alcada),
                           columns=["arquivo", "tipo", "detalhe"])

    os.makedirs("saida", exist_ok=True)
    with pd.ExcelWriter(saida) as writer:
        df_faturas.to_excel(writer, sheet_name="faturas", index=False)
        df_pend.to_excel(writer, sheet_name="pendencias", index=False)
        df_resumo.to_excel(writer, sheet_name="resumo_fornecedor", index=False)
        df_anom.to_excel(writer, sheet_name="anomalias", index=False)

    print(len(linhas), "faturas,", len(pendencias), "pendencias")
    return 0