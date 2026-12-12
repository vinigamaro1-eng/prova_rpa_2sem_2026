from modules.lote import validar_cnpj, normalizar_valor
from modules.lote import validar_cnpj, normalizar_valor
from modules.lote import decidir_status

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