PDD — Robô de Contas a Pagar
1. Viabilidade
Critério	Atende?	Justificativa
Regras claras e repetitivas	Sim	A ordem é fixa — valor, CNPJ, alçada, Marketing — e o resultado de cada caso é determinado.
Dados estruturados e digitais	Parcial	O CSV é leitura direta; o PDF varia de layout e depende de extração, com ARQUIVO_ILEGIVEL para os que não abrem.
Volume que compensa automatizar	Parcial	O tempo manual cresce com o volume, mas o número de faturas por dia ainda não foi levantado.
Sistemas acessíveis (API, portal, tela)	Parcial	Há API para faturas e o portal é acessado por navegador (Selenium), mas o pagamento só existe na tela do ERP legado.
Exceções tratáveis	Sim	503 e timeout são retentados, os outros códigos encerram como falha definitiva e o portal registra AGUARDANDO_HUMANO.
Conclusão: viável, porque as regras são fechadas e os acessos existem, ainda que um deles seja por tela. O ponto de atenção é justamente esse: hoje o pyautogui só passou a digitar depois de liberar a permissão de acessibilidade do Mac, então a máquina de execução precisa estar com isso liberado antes de rodar.

2. Processo AS-IS e TO-BE
2.1. AS-IS — Processo atual (manual)
O responsável recebe os arquivos PDF das faturas e os arquivos CSV com os pagamentos.
Confere manualmente os dados, como CNPJ, fornecedor, valores e datas.
Identifica possíveis duplicidades, informações ausentes e valores fora dos limites.
Realiza os lançamentos das faturas no ERP.
Acessa o portal para realizar as aprovações.
Digita à mão cada pagamento aprovado na tela do ERP legado, que não tem API. É campo por campo, e é a parte mais lenta do processo.
Encaminha o resumo das operações por e-mail.
Problemas do processo manual:

Demora na conferência e digitação das informações.
Possibilidade de erros de preenchimento.
Risco de lançamentos duplicados.
Digitação repetitiva dos pagamentos na tela do ERP legado, sem nenhuma integração.
Dificuldade para acompanhar pendências e aprovações.
2.2. TO-BE — Processo automatizado
O robô recebe os PDFs e CSVs de entrada.
Extrai e valida os dados das faturas e dos pagamentos.
Identifica anomalias e separa documentos com pendências.
Processa os lançamentos pela API do ERP.
Classifica o lote e digita na tela do ERP legado, com pyautogui, somente os pagamentos com status APROVADO.
Consulta e processa as aprovações no portal.
Quando o valor ultrapassa o limite de alçada, registra AGUARDANDO_HUMANO.
Gera os arquivos de resultados e envia o resumo por e-mail.
Atuação humana: o responsável continua analisando e decidindo os casos acima do limite de alçada e tratando as pendências que exigem intervenção.

Diferença principal: o processo deixa de depender da conferência e execução manual de todas as etapas e passa a utilizar automação para validar, lançar, registrar e encaminhar os casos que precisam de decisão humana.

O lançamento no ERP e a aprovação no portal acontecem na mesma execução, nessa ordem.

3. Regras de negócio e exceções
3.1. Lote
ERRO_CRITICO: quando o valor está ausente ou é menor ou igual a zero.
REJEITADO_CADASTRO: quando o CNPJ é inválido.
AUDITORIA: quando o valor ultrapassa o limite de alçada.
AUDITORIA: quando a categoria é Marketing e ultrapassa seu limite específico.
APROVADO: quando nenhuma das condições anteriores é atendida.
A ordem de verificação é: valor, CNPJ, limite de alçada e limite de Marketing.
Os limites utilizam >, portanto valores exatamente iguais aos limites não geram auditoria.
3.2. Faturas
NUMERO_DUPLICADO: quando o número da fatura aparece mais de uma vez.
VENCIMENTO_ANTES_EMISSAO: quando o vencimento é anterior à emissão.
VALOR_ACIMA_ALCADA: quando o valor convertido para reais ultrapassa o limite de alçada.
CAMPO_AUSENTE: quando falta algum campo obrigatório.
FORNECEDOR_NAO_CADASTRADO: quando o documento não corresponde a um fornecedor cadastrado.
ARQUIVO_ILEGIVEL: quando o PDF não pode ser lido.
Faturas com pendências não são incluídas nas linhas processadas normalmente.
As anomalias são registradas separadamente das pendências.
3.3. Portal
APROVADA: quando o valor é menor ou igual ao limite de alçada e a aprovação é concluída.
AGUARDANDO_HUMANO: quando o valor ultrapassa o limite de alçada.
FALHA: quando ocorre uma exceção durante a tentativa de aprovação.
3.4. Exceções
PDF corrompido ou ilegível: registra erro no log e gera a pendência ARQUIVO_ILEGIVEL.
Erro 503: realiza novas tentativas até atingir o limite configurado.
Erro de conexão ou timeout: também realiza novas tentativas.
Erros HTTP diferentes de 503, 201 e 409: são tratados como falha definitiva, sem nova tentativa.
HTTP 201: registra LANCADO.
HTTP 409: registra JA_LANCADO.
4. Sistemas, credenciais e entradas/saídas
Sistemas e credenciais
Portal (Selenium): usa PORTAL_USUARIO e PORTAL_SENHA.
ERP pela API: usa ERP_TOKEN, BASE_URL, MAX_RETRIES, TIMEOUT_SEGUNDOS.
ERP desktop: pyautogui.
E-mail: usa EMAIL_REMETENTE, EMAIL_DESTINATARIO, SMTP_HOST, SMTP_PORT.
Cotação e catálogo: BASE_URL, TIMEOUT_SEGUNDOS.
Todas ficam no .env, nunca no código.

Entradas
dados/faturas/ — PDFs das faturas.
dados/fornecedores.xlsx — base de fornecedores para conferência de CNPJ.
dados/lotes/ — CSVs dos lotes de pagamento.
Saídas
lote_resultado.csv
catalogo.csv
relatorio_faturas.xlsx
lancamentos_erp.csv
portal_aprovacoes.csv
portal_pendencias.csv
evidencias/
logs/
5. Controles e riscos
Duplicidade no ERP → O robô consulta o estado.json para verificar se a fatura já foi lançada. A API também trata a resposta HTTP 409 como JA_LANCADO.
Robô interrompido → O estado é salvo a cada fatura com resultado LANCADO ou JA_LANCADO. Na próxima execução, o robô carrega o arquivo e pula as faturas já registradas. As que não foram salvas são tentadas novamente. Ele não retoma exatamente do ponto da interrupção: reprocessa a planilha e ignora o que já consta no estado.
Estado fora de sincronia → O servidor foi reiniciado com --reset, mas o estado.json continuou indicando os lançamentos anteriores. Por isso, o robô pulou as faturas. O controle criado foi o comando --limpar-estado, que limpa o registro local antes de uma nova execução.
Credenciais → As credenciais ficam no arquivo .env, que não é versionado. O comando config mascara os segredos, exibindo ****.
Aprovação e lançamento → No fluxo tudo, o lançamento pela API do ERP acontece antes da aprovação no portal. No portal, valores dentro do limite de alçada são submetidos à aprovação. Valores acima do limite recebem AGUARDANDO_HUMANO. Se ocorrer uma exceção durante a tentativa de aprovação, o status registrado é FALHA.