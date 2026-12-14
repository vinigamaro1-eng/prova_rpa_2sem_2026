import re
import logging
import pdfplumber
import pandas as pd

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