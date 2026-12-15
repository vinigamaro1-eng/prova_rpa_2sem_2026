# Registro de Uso de Inteligência Artificial

## 1. Ferramenta

Claude (Anthropic), modelo Claude Sonnet 5.5, utilizado pelo claude.ai.

## 2. Como utilizei

Usei o Claude como uma espécie de professor durante o desenvolvimento do projeto de RPA. Quando eu tinha dúvidas, perguntava como funcionava determinada parte do código ou como poderia fazer alguma coisa. Ele me explicava e dava dicas de como continuar. Minha intenção era aprender e conseguir desenvolver o projeto com essa ajuda.

## 3. Registro de utilização

| Etapa | O que perguntei para a IA | Arquivo | O que fiz com a resposta |
|---|---|---|---|
| Normalização de datas | Perguntei como funcionava a função `normalizar_data` e como testar. | `robo/modules/lote.py` e `robo/tests/` | Usei as explicações para entender melhor a função e os testes. |
| Menu com dicionário | Pedi ajuda para entender como fazer o menu usando um dicionário. | `robo/main.py` | Usei as dicas para organizar melhor o menu. |
| Cotações em paralelo | Perguntei como funcionava o `asyncio` para fazer as cotações ao mesmo tempo. | `robo/modules/faturas.py` | Usei a explicação para entender como funcionava esse processo. |
| Controle de estado | Pedi para explicar como funcionava o controle de estado e a idempotência no ERP. | `robo/modules/estado.py` e `robo/modules/erp_api.py` | Usei as explicações para entender como evitar que uma operação fosse feita mais de uma vez. |
| Limpeza de estado | Perguntei como funcionava a opção `--limpar-estado`. | `robo/main.py` | Entendi para que servia essa opção e como ela era usada. |
| Permissões | Pedi ajuda para entender um erro de permissão relacionado ao `osascript`. | `robo/modules/erp_desktop.py` | A IA explicou o possível motivo do erro. o bloqueio de Acessibilidade foi resolvido com a permissão no Terminal/VS Code e reinício do Mac, e o desktop lançou 7 pagamentos. |

## 4. O que eu mesmo fiz

Eu fiquei responsável por desenvolver o projeto e decidir como queria que ele funcionasse. Trabalhei nas partes do lote, nas regras de negócio e no portal. Também fui acompanhando as explicações do Claude para entender melhor o código e aprender como cada parte funcionava. Usei a IA principalmente para tirar dúvidas e conseguir continuar quando encontrava alguma dificuldade.