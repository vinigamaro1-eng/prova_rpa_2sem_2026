# Robô de Contas a Pagar - ContaFacil

O robô lê o CSV de pagamentos do lote, classifica o status de cada um, baixa o catálogo de produtos do site, converte as faturas em PDF para uma planilha com cotação, lança no ERP (pela API, com retry) ou digita na tela do ERP desktop, aprova no portal e manda um e-mail com o resumo.

## Arquitetura

- `lote`: lê o CSV de pagamentos no caminho que chega por parâmetro, decide o status de cada linha (`APROVADO`, `AUDITORIA` etc.) e grava o CSV classificado em `saida/`.
- `catalogo`: baixa as páginas de produtos do site com `requests.get` (com `User-Agent` de navegador), extrai os produtos e grava um CSV.
- `faturas`: lê os PDFs das faturas, busca a cotação em paralelo com `asyncio` e grava um `.xlsx` com 4 abas.
- `erp_api`: lê as faturas da planilha `relatorio_faturas.xlsx`, consulta o `estado.json` e, se o número da fatura já está lá, pula e marca `JA_LANCADO`; as outras vão pra API em threads, com retry só em `503` e erro de conexão.
- `erp_desktop`: lê `saida/lote_resultado.csv`, filtra só as linhas aprovadas, digita os campos na tela do ERP com `pyautogui` e salva print de cada lançamento.
- `portal`: abre o portal com Selenium, marca as aprovações e grava `portal_aprovacoes.csv`.
- `estado`: grava `estado.json` com as chaves que o `erp_api` já usou, pra não lançar duas vezes.
- `email_resumo`: soma os totais da execução e envia o e-mail de resumo.
- `logging_setup`: configura o log em arquivo e no terminal.

## Como instalar e rodar

1. Clone o repositório e fique na raiz dele.
2. Na raiz, crie e ative a venv: `python -m venv .venv` e `source .venv/bin/activate`.
3. Instale as dependências: `pip install -r robo/requirements.txt`.
4. Copie `robo/.env.example` para `robo/.env` e preencha usuário, senha e e-mail do portal, mais o `ERP_TOKEN` e o `RA`.
5. Em outro terminal, ainda na raiz, suba o servidor: `python sistema/servidor.py --reset`. Depois, dentro de `robo/`, rode `python main.py tudo`.

## Comandos

Todos rodam dentro de `robo/`, como `python main.py <comando>`:

- `config` — mostra a configuração atual, com usuário, senha e token mascarados (`****`).
- `lote` — classifica os pagamentos do CSV do lote.
- `desktop` — lança na tela do ERP com `pyautogui`.
- `catalogo` — baixa o catálogo de produtos.
- `faturas` — converte os PDFs em planilha com cotação.
- `erp` — lança as faturas pela API.
- `portal` — aprova no portal.
- `email` — envia o e-mail de resumo.
- `tudo` — roda o fluxo inteiro na ordem; aceita `--limpar-estado`.

## Decisões técnicas

- **Decisão:** buscar as cotações de USD/EUR em paralelo com `asyncio`.
  **Descartei:** buscar uma cotação por vez, em fila.
  **Porque:** são duas cotações de cerca de 1 s cada, e com `asyncio` as duas saem em 1,01 s, como o log mostrou; em série o robô esperaria o dobro só pra buscar cotação.

- **Decisão:** controlar a idempotência com o `estado.json`, guardando o número da fatura.
  **Descartei:** confiar só no `409` do servidor, sem controlar nada do meu lado.
  **Porque:** na segunda rodada a fatura já marcada saiu como `JA_LANCADO` com `tentativas` 0, ou seja, o robô nem chamou o servidor; o `409` só vem depois de mandar a requisição e ainda perde o histórico de tentativas.

- **Decisão:** repetir a requisição só em `503` e erro de conexão.
  **Descartei:** repetir em qualquer erro que voltasse.
  **Porque:** erro `400` é dado inválido e não melhora na segunda tentativa, então o retry ali só atrasava o lote.

## Limitações conhecidas

- O `--reset` do servidor não zera o `estado.json`: ele continua cheio e o robô pula os lançamentos, então pra rodar um lote novo do zero é preciso passar `--limpar-estado` no `tudo`.
- O `portal` não guarda estado nenhum: se a execução cair no meio das aprovações, ele recomeça do zero e reaprova o que já estava aprovado.
- O `erp_desktop` só roda com o ERP aberto e com a permissão de Acessibilidade concedida; sem isso o `pyautogui` não digita nada.
- O status `FALHA` é um extra que criei no `erp_api`: os status previstos pro ERP são `LANCADO` e `JA_LANCADO`, e no `lote` são `APROVADO` e `AUDITORIA`.