from modules.lote import validar_cnpj, normalizar_valor, normalizar_data, decidir_status, processar_lote

def test_cnpj_valido():
    assert validar_cnpj("11.222.333/0001-81") is True

def test_cnpj_digito_errado():
    assert validar_cnpj("11222333000182") is False

def test_valor_com_milhar_e_virgula():
    assert normalizar_valor("1.250,00") == 1250.00

def test_valor_com_reais():
    assert normalizar_valor("R$ 12.500,00") == 12500.00

def test_valor_invalido():
    assert normalizar_valor("abc") is None

def test_status_valor_invalido():
    assert decidir_status(None, True, None, 10000.0, 5000.0) == "ERRO_CRITICO"

def test_status_cnpj_invalido():
    assert decidir_status(100.0, False, None, 10000.0, 5000.0) == "REJEITADO_CADASTRO"

def test_status_acima_da_alcada():
    assert decidir_status(10000.01, True, None, 10000.0, 5000.0) == "AUDITORIA"

def test_status_marketing_acima_do_limite():
    assert decidir_status(6000.0, True, "Marketing", 10000.0, 5000.0) == "AUDITORIA"

def test_status_aprovado():
    assert decidir_status(100.0, True, "Tecnologia", 10000.0, 5000.0) == "APROVADO"

def test_erro_critico_interrompe_lote():
    linhas = [
        {"id_pagamento": "PG-1", "cnpj_fornecedor": "11.222.333/0001-81", "valor": "100,00", "vencimento": "05/12/2026"},
        {"id_pagamento": "PG-2", "cnpj_fornecedor": "11.222.333/0001-81", "valor": "abc", "vencimento": "05/12/2026"},
        {"id_pagamento": "PG-3", "cnpj_fornecedor": "11.222.333/0001-81", "valor": "100,00", "vencimento": "05/12/2026"},
    ]
    resultado = processar_lote("lote_x", linhas, {}, 10000.0, 5000.0)
    assert resultado[0]["status"] == "APROVADO"
    assert resultado[1]["status"] == "ERRO_CRITICO"
    assert resultado[2]["status"] == "NAO_PROCESSADO"

def test_limite_alcada_configuravel():
    linhas = [
        {"id_pagamento": "PG-1", "cnpj_fornecedor": "11.222.333/0001-81", "valor": "3000,00", "vencimento": "05/12/2026"},
    ]
    normal = processar_lote("lote_x", linhas, {}, 10000.0, 5000.0)
    baixo = processar_lote("lote_x", linhas, {}, 2000.0, 5000.0)
    assert normal[0]["status"] == "APROVADO"
    assert baixo[0]["status"] == "AUDITORIA"

def test_marketing_usa_categoria():
    linhas = [
        {"id_pagamento": "PG-1", "cnpj_fornecedor": "11.222.333/0001-81", "valor": "6000,00", "vencimento": "05/12/2026"},
    ]
    categorias = {"11222333000181": "Marketing"}
    resultado = processar_lote("lote_x", linhas, categorias, 10000.0, 5000.0)
    assert resultado[0]["status"] == "AUDITORIA"

def test_data_formato_brasileiro():
    assert normalizar_data("05/12/2026") == "05/12/2026"


def test_data_formato_iso_vira_brasileiro():
    assert normalizar_data("2026-12-05") == "05/12/2026"


def test_data_com_espacos_nas_pontas():
    assert normalizar_data("  05/12/2026  ") == "05/12/2026"


def test_data_impossivel_devolve_none():
    # dica: um dia que não existe naquele mês
    assert normalizar_data("32/13/2026") is None


def test_texto_que_nao_e_data_devolve_none():
    assert normalizar_data("") is None