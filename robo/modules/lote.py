import csv

def ler_lote(caminho: str) -> list[dict]:
    with open(caminho, encoding="utf-8") as arquivo:
        leitor = csv.DictReader(arquivo, delimiter=";")
        return list(leitor)

def normalizar_valor(texto: str) -> float | None:
    texto = texto.strip()
    texto = texto.replace("R$", "")
    texto = texto.strip()
    if "," in texto:
        texto = texto.replace(".", "")   # 1º: some o ponto de milhar
        texto = texto.replace(",", ".")  # 2º: a vírgula vira ponto decimal
    if not texto:
        return None
    try:
        return float(texto)
    except ValueError:
        return None   

if __name__ == "__main__":
    for t in ["1.250,00", "R$ 12.500,00", "830.40", "450,9", "", "abc"]:
        print(repr(t), "->", normalizar_valor(t))