import os
import time
import logging
from urllib import robotparser
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import csv

logger = logging.getLogger("robo")

BASE = "http://localhost:8000"

def user_agent() -> str:
    return f"ContaFacilBot/1.0 (RA {os.getenv('RA', 'desconhecido')})"

def carregar_robots() -> robotparser.RobotFileParser:
    rp = robotparser.RobotFileParser()
    rp.set_url(BASE + "/robots.txt")
    rp.read()
    return rp

def baixar_pagina(url: str, rp) -> str | None:
    if not rp.can_fetch(user_agent(), url):
        logger.warning("robots.txt proibe: %s", url)
        return None
    timeout = float(os.getenv("TIMEOUT_SEGUNDOS", "10"))
    resposta = requests.get(url, headers={"User-Agent": user_agent()}, timeout=timeout)
    if resposta.status_code != 200:
        logger.error("Status %s em %s", resposta.status_code, url)
        return None
    time.sleep(rp.crawl_delay(user_agent()) or 1)
    return resposta.text

def converter_preco(texto: str) -> str:
    numero = texto.replace("R$", "").strip().replace(".", "").replace(",", ".")
    return f"{float(numero):.2f}"

def extrair_produtos(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    produtos = []
    for card in soup.select("article.produto-card"):
        promo = card.select_one("span.preco--promocional")
        regular = card.select_one("span.preco--regular")
        preco_tag = promo or regular
        produtos.append({
            "sku": card["data-sku"],
            "nome": card.select_one("h3.produto-nome").get_text(strip=True),
            "fornecedor": card.select_one("span.fornecedor").get_text(strip=True),
            "preco": converter_preco(preco_tag.get_text()),
            "em_promocao": "sim" if promo else "nao",
        })
    return produtos

def proxima_url(html: str, url_atual: str) -> str | None:
    soup = BeautifulSoup(html, "html.parser")
    link = soup.select_one("a.proxima")
    if link is None:
        return None
    return urljoin(url_atual, link["href"])

def coletar_catalogo() -> list[dict]:
    rp = carregar_robots()
    url = BASE + "/catalogo/"
    produtos = []
    while url:
        html = baixar_pagina(url, rp)
        if html is None:
            break
        produtos.extend(extrair_produtos(html))
        url = proxima_url(html, url)
    return sorted(produtos, key=lambda p: p["sku"])

def gravar_catalogo(produtos: list[dict], caminho: str = "saida/catalogo.csv") -> None:
    os.makedirs("saida", exist_ok=True)
    with open(caminho, "w", newline="", encoding="utf-8") as arquivo:
        writer = csv.DictWriter(arquivo, fieldnames=["sku", "nome", "fornecedor", "preco", "em_promocao"])
        writer.writeheader()
        writer.writerows(produtos)

def executar_catalogo() -> int:
    try:
        produtos = coletar_catalogo()
    except requests.RequestException as erro:
        logger.error("Falha ao coletar catalogo: %s", erro)
        return 1
    if not produtos:
        logger.error("Nenhum produto coletado")
        return 1
    gravar_catalogo(produtos)
    print(len(produtos), "produtos gravados")
    return 0