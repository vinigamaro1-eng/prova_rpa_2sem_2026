import csv

def ler_lote(caminho: str) -> list[dict]:
    with open(caminho, encoding="utf-8") as arquivo:
        leitor = csv.DictReader(arquivo, delimiter=";")
        return list(leitor)

if __name__ == "__main__":
    linhas = ler_lote("../dados/lotes/lote_01.csv")
    print(len(linhas))
    print(linhas[0])