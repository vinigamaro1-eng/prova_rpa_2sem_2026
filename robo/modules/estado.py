import json
import os

ARQUIVO = "estado/estado.json"

def carregar_estado() -> dict:
    if not os.path.exists(ARQUIVO):
        return {}
    with open(ARQUIVO, encoding="utf-8") as f:
        return json.load(f)

def salvar_estado(estado: dict) -> None:
    os.makedirs("estado", exist_ok=True)
    with open(ARQUIVO, "w", encoding="utf-8") as f:
        json.dump(estado, f, ensure_ascii=False, indent=2)

def limpar_estado() -> None:
    if os.path.exists(ARQUIVO):
        os.remove(ARQUIVO)