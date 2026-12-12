from modules.lote import validar_cnpj, normalizar_valor
from modules.lote import validar_cnpj, normalizar_valor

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

