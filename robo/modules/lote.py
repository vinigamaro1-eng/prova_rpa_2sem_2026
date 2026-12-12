import csv
from datetime import datetime
PESOS_1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
PESOS_2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]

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

def processar_lote(nome: str, linhas: list[dict],
                   limite_alcada: float, limite_marketing: float) -> list[dict]:
    resultado = []
    i = -1
    for i, linha in enumerate(linhas):
        valor = normalizar_valor(linha["valor"])
        cnpj_ok = validar_cnpj(linha["cnpj_fornecedor"])
        status = decidir_status(valor, cnpj_ok, None, limite_alcada, limite_marketing)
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

if __name__ == "__main__":
    for t in ["1.250,00", "R$ 12.500,00", "830.40", "450,9", "", "abc"]:
        print(repr(t), "->", normalizar_valor(t))
    for d in ["05/12/2026", "2026-12-06", " 07/12/2026 ", "31/02/2026", "", "abc"]:
        print(repr(d), "->", normalizar_data(d))
    for c in ["11.222.333/0001-81", "22333444000181", " 44.555.666/0001-81 ", "123", "", "abc"]:
        print(repr(c), "->", validar_cnpj(c))
    for c in ["11.222.333/0001-81", "22333444000181", "11222333000182", "123", "", "abc"]:
        print(repr(c), "->", validar_cnpj(c))
    print(decidir_status(500.0, True, None, 10000.0, 5000.0))
    print(decidir_status(None, True, None, 10000.0, 5000.0))
    print(decidir_status(500.0, False, None, 10000.0, 5000.0))
    print(decidir_status(20000.0, True, None, 10000.0, 5000.0))
    print(decidir_status(6000.0, True, "Marketing", 10000.0, 5000.0))
    print(decidir_status(20000.0, True, None, 30000.0, 5000.0))
    for nome in ["lote_01", "lote_02", "lote_03"]:
        linhas = ler_lote(f"../dados/lotes/{nome}.csv")
        for r in processar_lote(nome, linhas, 10000.0, 5000.0):
                        print(r)
    print(formatar_cnpj("11222333000181"))
    print(so_digitos("11.222.333/0001-81"))
    