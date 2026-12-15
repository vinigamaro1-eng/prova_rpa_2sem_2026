import os
import csv
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

logger = logging.getLogger("robo")
BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")

CENTROS = {
    "Tecnologia": "CC-100", "Limpeza": "CC-200", "Logistica": "CC-300",
    "Escritorio": "CC-400", "Marketing": "CC-500",
}

def criar_driver(timeout):
    driver = webdriver.Chrome()
    espera = WebDriverWait(driver, timeout)
    return driver, espera

def executar_portal(usuario, senha, limite_alcada, timeout) -> int:
    driver, espera = criar_driver(timeout)
    try:
        driver.get(f"{BASE_URL}/portal/login.html")
        espera.until(EC.presence_of_element_located((By.ID, "usuario"))).send_keys(usuario)
        driver.find_element(By.CSS_SELECTOR, "input#senha").send_keys(senha)
        driver.find_element(By.XPATH, "//button[@id='entrar']").click()
        espera.until(EC.url_contains("faturas.html"))
        pendencias = extrair_pendencias(driver, espera)
        gravar_pendencias(pendencias)
        logger.info("%d pendencias gravadas", len(pendencias))

        ra = os.getenv("RA", "")
        resultados = []
        falhas = 0
        for fatura in pendencias:
            linha = {"numero": fatura["numero"], "centro_custo": "", "status": "", "protocolo": ""}
            if float(fatura["valor"]) <= limite_alcada:
                try:
                    centro, protocolo = aprovar_fatura(driver, espera, fatura, ra)
                    linha.update(centro_custo=centro, status="APROVADA", protocolo=protocolo)
                except Exception as erro:
                    logger.error("portal %s falhou: %s", fatura["numero"], type(erro).__name__)
                    linha["status"] = "FALHA"
                    falhas += 1
                    driver.switch_to.window(driver.window_handles[0])
            else:
                linha["status"] = "AGUARDANDO_HUMANO"
            resultados.append(linha)

        gravar_aprovacoes(resultados)
        return 1 if falhas else 0
    finally:
        driver.quit()
    
def ler_pagina(driver):
    linhas = []
    for tr in driver.find_elements(By.CSS_SELECTOR, "#tabela-faturas tbody tr"):
        valor = tr.find_element(By.CSS_SELECTOR, "td.valor").text
        valor = valor.replace(".", "").replace(",", ".")
        linhas.append({
            "numero": tr.find_element(By.CSS_SELECTOR, "td.numero").text,
            "fornecedor": tr.find_element(By.CSS_SELECTOR, "td.fornecedor").text,
            "cnpj": tr.find_element(By.CSS_SELECTOR, "td.cnpj").text,
            "categoria": tr.find_element(By.CSS_SELECTOR, "td.categoria").text,
            "valor": f"{float(valor):.2f}",
            "vencimento": tr.find_element(By.CSS_SELECTOR, "td.vencimento").text,
        })
    return linhas

def extrair_pendencias(driver, espera):
    todas = []
    while True:
        espera.until(EC.visibility_of_element_located((By.ID, "conteudo")))
        texto = driver.find_element(By.ID, "info-pagina").text      
        partes = texto.split()
        atual, total = int(partes[1]), int(partes[3])
        todas += ler_pagina(driver)
        if atual >= total:
            break
        driver.find_element(By.XPATH, "//button[@id='proxima']").click()
        espera.until(EC.text_to_be_present_in_element(
            (By.ID, "info-pagina"), f"Pagina {atual + 1} de {total}"))
    return todas

def gravar_pendencias(pendencias, caminho="saida/portal_pendencias.csv"):
    colunas = ["numero", "fornecedor", "cnpj", "categoria", "valor", "vencimento"]
    os.makedirs("saida", exist_ok=True)
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=colunas)
        escritor.writeheader()
        escritor.writerows(pendencias)

def aprovar_fatura(driver, espera, fatura, ra):
    centro = CENTROS[fatura["categoria"]]
    driver.get(f"{BASE_URL}/portal/aprovar.html?numero={fatura['numero']}")

    espera.until(lambda d: d.find_element(By.ID, "centro-custo").is_enabled())
    Select(driver.find_element(By.CSS_SELECTOR, "select#centro-custo")).select_by_value(centro)

    espera.until(EC.frame_to_be_available_and_switch_to_it((By.ID, "frame-observacao")))
    espera.until(EC.visibility_of_element_located((By.ID, "observacao"))).send_keys(
        f"Aprovado pelo robo - RA {ra}")
    driver.switch_to.default_content()         

    driver.find_element(By.XPATH, "//button[@id='aprovar']").click()
    espera.until(EC.alert_is_present()).accept()   

    original = driver.current_window_handle
    espera.until(EC.element_to_be_clickable((By.ID, "link-comprovante"))).click()
    espera.until(EC.number_of_windows_to_be(2))
    nova = [h for h in driver.window_handles if h != original][0]
    driver.switch_to.window(nova)

    protocolo = espera.until(EC.visibility_of_element_located((By.ID, "protocolo"))).text

    driver.close()                       
    driver.switch_to.window(original)   
    return centro, protocolo

def gravar_aprovacoes(resultados, caminho="saida/portal_aprovacoes.csv"):
    colunas = ["numero", "centro_custo", "status", "protocolo"]
    os.makedirs("saida", exist_ok=True)
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=colunas)
        escritor.writeheader()
        escritor.writerows(resultados)