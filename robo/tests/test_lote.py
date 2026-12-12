from modules.lote import validar_cnpj

def test_cnpj_valido():
    assert validar_cnpj("11.222.333/0001-81") is True

def test_cnpj_digito_errado():
    assert validar_cnpj("11222333000182") is False