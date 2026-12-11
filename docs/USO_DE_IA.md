# Declaração de uso de IA

Projeto AnteceDengue (Grupo G15), CESAR School, Projetos 6 e Aprendizado de Máquina. Este documento reúne, por integrante, como a IA foi usada. Cada pessoa preenche o próprio bloco e anexa o link ou o arquivo da sua sessão. O registro passo a passo do Caio está no fim do arquivo.

## Caio Fonseca: parte de Machine Learning e MLOps

**Ferramenta:** Claude Code (Claude Sonnet 5.5), como assistente de programação no repositório, em várias sessões entre 23/11 e 11/12/2026.
**Sessão:** link ou arquivo da sessão: _(Caio: colar aqui)_

**O que o Claude Code fez:**
- Montou o pipeline de ML: download e limpeza dos dados, painel de 94 bairros por 555 semanas, features, rótulos, validação cronológica, comparação de 8 modelos, otimização e avaliação final no teste.
- Criou a API (FastAPI), o dashboard (Streamlit), o Docker Compose, os DAGs do Airflow, o registro no MLflow e a estação simulada com dados da Open-Meteo via MQTT.
- Escreveu a projeção sazonal de 2026, os testes (335 passando), o README e a documentação, e fez a auditoria final do repositório em 09/12/2026.

**O que o Caio decidiu e fez:**
- Definiu o problema, os limiares dos quantis, o split, a métrica (F1-macro), as regras de validação e o uso do teste uma única vez.
- Escolheu o modelo, a estrutura do projeto e o que entra ou não no treino (o sensor fica fora).
- Conferiu os resultados e aprovou os commits.

**Como foi verificado:**
- `pytest`: 335 passed, 3 skipped, 0 failed (09/12/2026).
- Números do relatório conferidos contra `reports/teste_final.json`, `models/model_meta.json` e `reports/metricas_comparacao.csv`.
- Stack Docker com 10 serviços de pé, endpoints da API testados, `mlflow.db` e DAGs do Airflow conferidos.
- Verificação feita pela auditoria de 09/12/2026 (ver as entradas do registro abaixo e `reports/verificacao_uso_ia.md`).

**Limites e cuidados:**
- A licença da Open-Meteo citada em `docs/DADOS.md` foi lida pelo assistente nas páginas oficiais e deve ser relida por quem assina o relatório. A licença do InfoDengue não foi localizada.
- O dashboard foi conferido por API e pelo teste automatizado; a leitura visual de cada aba cabe ao grupo.
- A IA não treinou nem avaliou nada além do que está registrado, e o teste foi avaliado uma única vez.

## Artur Souto Maior

**Ferramenta:** _(preencher)_
**Sessão:** _(link ou arquivo)_
**O que a IA fez:** _(preencher)_
**O que o integrante decidiu e fez:** _(preencher)_
**Como foi verificado:** _(preencher)_
**Limites e cuidados:** _(preencher)_

## Erick Belo

**Ferramenta:** _(preencher)_
**Sessão:** _(link ou arquivo)_
**O que a IA fez:** _(preencher)_
**O que o integrante decidiu e fez:** _(preencher)_
**Como foi verificado:** _(preencher)_
**Limites e cuidados:** _(preencher)_

## Rodrigo Leal

**Ferramenta:** _(preencher)_
**Sessão:** _(link ou arquivo)_
**O que a IA fez:** _(preencher)_
**O que o integrante decidiu e fez:** _(preencher)_
**Como foi verificado:** _(preencher)_
**Limites e cuidados:** _(preencher)_

## Eduardo Roma

**Ferramenta:** _(preencher)_
**Sessão:** _(link ou arquivo)_
**O que a IA fez:** _(preencher)_
**O que o integrante decidiu e fez:** _(preencher)_
**Como foi verificado:** _(preencher)_
**Limites e cuidados:** _(preencher)_

## Lui Manso

**Ferramenta:** _(preencher)_
**Sessão:** _(link ou arquivo)_
**O que a IA fez:** _(preencher)_
**O que o integrante decidiu e fez:** _(preencher)_
**Como foi verificado:** _(preencher)_
**Limites e cuidados:** _(preencher)_

## Guilherme Alencar

**Ferramenta:** _(preencher)_
**Sessão:** _(link ou arquivo)_
**O que a IA fez:** _(preencher)_
**O que o integrante decidiu e fez:** _(preencher)_
**Como foi verificado:** _(preencher)_
**Limites e cuidados:** _(preencher)_

---

# Registro detalhado do Caio, por passo

Uma entrada por passo do trabalho com o Claude Code. Os campos "Verificação" registram o que consta na conversa de trabalho e na auditoria de 09/12/2026.

## Passo 0 — CLAUDE.md (23/11/2026)
- **O que o Claude Code fez:** criou o CLAUDE.md na raiz com o texto fornecido pelo Caio, sem alterá-lo e sem criar outros arquivos.
- **Verificação humana:** o Caio escreveu o conteúdo (decisões de ML, dados, stack e convenções) e fez o commit.

## Passo 1 — Estrutura, config e ambiente (23/11/2026)
- **O que o Claude Code fez:** avisou que o Python instalado era 3.14 (o projeto pede 3.11); instalou o Python 3.11 via winget a pedido do Caio; criou as pastas, `src/config.py`, `requirements.txt`, `.env.example`, `.gitignore`, `pytest.ini`, testes de configuração, o `.venv` e a seção "Como rodar localmente" no README.
- **Verificação humana:** o Caio decidiu instalar o 3.11 e definiu os critérios de pronto; foram mostrados `python --version`, 4 testes verdes e `git status` limpo.

## Passo 2 — Download e inspeção dos dados (23/11/2026)
- **O que o Claude Code fez:** achou o conjunto no Portal de Dados Abertos do Recife pela API CKAN, baixou os 13 CSVs (2013 a 2025), criou o leitor tolerante `src/data_recife.py`, `scripts/inspect_raw.py`, `scripts/download_raw.py`, `docs/DADOS.md` e o relatório `reports/dados_inspecao.md`. Listou os problemas de qualidade (colunas que mudam entre anos, separadores, datas mistas, 2014 incompleto).
- **Verificação humana:** o Caio recebeu a lista de problemas e tomou as decisões de dados (definição de caso, período, data de referência).

## Passo 3 — Painel bairro x semana (23/11/2026)
- **O que o Claude Code fez:** padronizou colunas por ano, normalizou nomes de bairro (exato, apelidos manuais em `src/bairro_aliases.py`, correspondência aproximada), tratou duplicatas, montou o painel completo em `data/processed/panel.csv` e o relatório `reports/painel_qualidade.md`, com testes.
- **Verificação humana:** o Caio definiu as regras (CASE_CODES, 2015–2025, data de sintomas) e recebeu o funil de registros, a lista de bairros descartados e as anomalias (cauda truncada, picos de 2015–2016).

## Passo 4 — Cauda de 2025 e clima semanal (23/11/2026)
- **O que o Claude Code fez:** analisou a fração de registros ainda sem classificação e propôs PANEL_END = 2025-08-17 (critério numérico em `reports/cauda_2025.md`); calculou os limiares de quantil do painel; pesquisou as fontes de clima (InfoDengue sem chuva; INMET A301 sem dados utilizáveis de 2022 em diante); montou o clima semanal com chuva do Open-Meteo (ERA5) e comparou com o INMET em 2015–2021 (Pearson 0,66; Spearman 0,80).
- **Verificação humana:** o Caio escolheu usar uma única fonte de chuva para todo o período. A licença do Open-Meteo citada em `docs/DADOS.md` veio de memória do assistente e precisa ser conferida pelo grupo.

## Passo 5 — Features, rótulos e validação (23/11/2026)
- **O que o Claude Code fez:** criou `src/features.py`, `src/labels.py`, `src/validation.py` e `src/evaluate.py`, o script `scripts/make_split_summary.py` e o relatório `reports/split_resumo.md`, mais testes (incluindo teste de vazamento do futuro, conferido ao quebrar de propósito uma feature). Removeu os comentários `#` do código existente, a pedido do Caio.
- **Verificação humana:** o Caio definiu as decisões do passo (sensor fora do treino, ffill causal de 2 semanas, class_weight balanced, F1-macro) e recebeu os tamanhos dos conjuntos, os limiares e as métricas do baseline.

## Passo 6 — Experimentos 01 e 02 no MLflow (23/11/2026)
- **O que o Claude Code fez:** criou `src/models.py` (6 candidatos como Pipelines), `src/tracking.py` (utilitário sobre o MLflow com `--no-mlflow`), `src/train.py` (experimentos 01 e 02, CV de janela expansiva, métricas, ROC, matrizes de confusão, importância do RandomForest, guarda que bloqueia o conjunto de teste), os testes correspondentes, `reports/metricas_comparacao.csv` e as figuras em `reports/figuras/`. Mudou o `MLFLOW_TRACKING_URI` padrão para SQLite e atualizou README e CLAUDE.md.
- **Verificação humana:** o Caio definiu as regras (limiares fixos, média da CV só nos folds 2 a 5, comparar sempre contra a persistência, teste proibido neste passo) e deve conferir os runs no `mlflow ui`.

## Passo 7 — Otimização, modelo final e teste (23/11/2026)
- **O que o Claude Code fez:** criou `src/search.py` (ablação de features, RandomizedSearchCV com seleção pela média dos folds 2 a 5, curva de aprendizado, escolha do modelo), `src/final.py` (reajuste em treino+validação, avaliação única no teste com trava, bootstrap por blocos de semanas, `model_meta.json`, registro no MLflow com alias `champion`), `src/reporting.py`, as opções `--exp 03`, `--final` e `--force-reeval` em `src/train.py`, as features opcionais da cidade, os testes e os relatórios em `reports/`.
- **Verificação humana:** o Caio definiu as regras (só RF e LogReg, limiares fixos na busca com a limitação registrada, teste uma única vez) e deve conferir o experimento 03 e o alias `champion` no `mlflow ui`, além de `reports/teste_final.md`.

## Passo 8 — Notebook de EDA (23/11/2026)
- **O que o Claude Code fez:** gerou `notebooks/01_eda.ipynb` (10 seções, 12 figuras em `reports/figuras/eda_*.png`, executado de cima a baixo), com a EDA restrita a treino e validação; escreveu a interpretação de cada figura e tabela a partir das saídas das células; recalculou a importância de features a partir do modelo salvo (impureza e permutação na validação); acrescentou jupyter, nbconvert, ipykernel e nbformat ao `requirements.txt`, o README e `tests/test_notebook.py`.
- **Verificação humana:** o Caio deve conferir os números citados nas interpretações contra as saídas do notebook e avaliar os pontos que o Claude Code marcou como menos seguros (sinal da temperatura, defasagem da chuva, ganho das features da cidade).

## Passo 9 — Inferência em lote (24/11/2026)
- **O que o Claude Code fez:** criou `src/predict_batch.py` (carrega o champion do Registry com fallback para o joblib, confere a versão do scikit-learn, monta as features da última semana, valida as colunas contra `model_meta.json` e grava `predictions_latest.csv`), os testes em `tests/test_predict_batch.py`, as limitações no CLAUDE.md e o README. Verificou que o Docker não está instalado, sem instalar nada.
- **Verificação humana:** o Caio deve conferir o ranking gerado e a leitura das limitações (previsão sobre a última semana dos dados, não sobre a semana atual).

## Passo 10 — Ingestor MQTT e agregação semanal (24/11/2026)
- **O que o Claude Code fez:** criou `src/db.py` (tabelas sensor_readings e sensor_weekly, inserção idempotente), `src/ingest_mqtt.py` (parse_payload puro, cliente paho-mqtt v2 com QoS 1 e reconexão), `src/sensor_agg.py` (agregação semanal no fuso de Recife), `src/stations.py` e `config/stations_bairros.json`, `scripts/demo_sensor.py`, os testes (SQLite em memória, mais um teste de integração com Mosquitto que é pulado sem broker), o README e as decisões no CLAUDE.md. Instalou paho-mqtt, psycopg2-binary, SQLAlchemy e tzdata no venv e os incluiu no requirements.txt. A pasta embedded/ só tinha um .gitkeep, então nada dela foi reaproveitado e nada foi criado lá.
- **Verificação humana:** o Caio deveria conferir o contrato do JSON. Nota de 09/12/2026: a parte de trocar os station_id e alinhar com a equipe de embarcados ficou obsoleta; em 25/11/2026 o professor de ML decidiu que não há hardware, e as 8 estações simuladas estão em `config/stations_bairros.json`. O teste de integração com Mosquitto não foi executado (sem broker nesta máquina).

## Passo 11 — API FastAPI (24/11/2026)
- **O que o Claude Code fez:** criou `api/main.py` (7 endpoints, lifespan que carrega o champion), `api/repository.py` (acesso a CSV e ao banco do sensor), `api/model_store.py`, `api/schemas.py` (modelos Pydantic com descrições em português e exemplos), `tests/test_api.py` e as seções de CLAUDE.md e README. Ao testar a conexão com o Postgres descobriu que o SQLAlchemy 2.1 usaria o driver psycopg 3 em URLs `postgresql://`; corrigiu convertendo para psycopg2 em `src/db.py`. Subiu o uvicorn de verdade e conferiu as respostas.
- **Verificação humana:** o Caio deve conferir /docs, a redação da descrição do risk_score e a escolha de ignorar chaves extras em POST /predict. A demonstração de /bairros/{bairro} usou leituras de sensor sintéticas num SQLite temporário (só para ver o endpoint funcionando; não foram para o repositório).

## Passo 12 — Dashboard Streamlit (24/11/2026)
- **O que o Claude Code fez:** criou `app/api_client.py`, `app/data.py` (transformações puras), `app/dashboard.py` (abas Mapa de risco, Ranking, Bairro, Sensor e Modelo), `scripts/build_bairros_geojson.py` (baixa os limites oficiais dos bairros do portal e simplifica), `scripts/patch_meta_persistencia.py` e `tests/test_dashboard.py` (funções puras e AppTest com API simulada); ajustou `src/final.py` para gravar a persistência da validação; atualizou requirements, CLAUDE.md, DADOS.md e README. Rodou API e dashboard de verdade e conferiu o mapa no navegador.
- **Verificação humana:** o Caio deve olhar o mapa e os textos das abas, conferir a licença ODbL do GeoJSON no portal, e lembrar que a verificação da aba Sensor usou leituras sintéticas num banco temporário (fora do repositório). Os tiles do mapa precisam de internet.

## Passo 13 — Docker Compose (24/11/2026)
- **O que o Claude Code fez:** criou `Dockerfile`, `.dockerignore`, `requirements-runtime.txt`, `docker-compose.yml` (mosquitto, postgres, mlflow, ingestor, api, dashboard; perfis demo, init e train), `docker/mosquitto.conf`, `scripts/sim_publisher.py` (leituras simuladas), `scripts/seed_mlflow.py`, `tests/test_docker.py`, e atualizou `.env.example`, README e CLAUDE.md. Subiu a pilha de verdade e conferiu healthchecks, `/health`, ingestão, agregação, reconexão do ingestor e consumo de memória.
- **Problemas encontrados e corrigidos:** (1) a porta 5432 do host já estava ocupada por um Postgres local; a porta publicada virou configurável (5433). (2) O exemplo de entrada do seed tinha colunas extras (bairro, week_start) e quebrava a inferência de assinatura do MLflow; passou a usar só as features do modelo. (3) O MLflow com os padrões consumia 2,45 GiB (vários workers e consumidores de jobs); com `--workers 1` e jobs desligados ficou perto de 370 MiB. (4) Na primeira partida a API cai no joblib porque o Registry ainda está vazio; documentado o `docker compose restart api` depois do seed. (5) O seed tornou-se idempotente para não criar versões repetidas.
- **Verificação humana:** o Caio deve trocar a senha do `.env`, decidir se o Mosquitto anônimo é aceitável fora da máquina de desenvolvimento (a porta 1883 fica aberta na rede local). Nota de 09/12/2026: a conferência com a equipe de embarcados ficou obsoleta (sem hardware). Não havia `docker/mosquitto.conf` nem simulador no repositório (pasta `embedded/` vazia), então o Claude Code criou os seus.

## Passo 14 — Airflow e script de demonstração (24/11/2026)
- **O que o Claude Code fez:** criou `Dockerfile.airflow`, `requirements-pipeline.txt`, `docker/airflow_init.py`, os serviços `airflow-init`, `airflow-webserver` e `airflow-scheduler` (perfil `airflow`), os DAGs `antecedengue_dados`, `antecedengue_semanal` e `antecedengue_treino` (`dags/`), `src/pipeline_dados.py` (ingestão com pulo de download, validação de qualidade, cópias de segurança e manifesto), `src/monitoring.py`, a tabela `predictions` e a leitura Postgres-primeiro com fallback para CSV na API (`fonte` em `/predictions/latest`), `scripts/demo.ps1`, `scripts/demo.sh`, `.gitattributes` e os testes (`test_dags.py`, `test_pipeline.py`, `test_airflow_compose.py`). Executou os três DAGs de verdade com `airflow dags test` e refez a demonstração do zero com `down -v`.
- **Problemas encontrados e corrigidos:** (1) o Airflow 2.10 usa SQLAlchemy 1.4 e o projeto usa 2.x; as dependências do projeto foram para um virtualenv separado dentro da imagem. (2) O entrypoint da imagem tentava conectar no banco `airflow` antes de ele existir; o `airflow-init` desliga essa checagem e cria o banco. (3) A porta 8080 do host já era usada por outro serviço do Windows; a porta publicada virou `AIRFLOW_HOST_PORT` (8081 nesta máquina). (4) A API do compose usava a imagem antiga e não via o código novo; foi preciso reconstruir a imagem. (5) O Git Bash reescreve caminhos `/opt/...` nos comandos `docker exec`; usei `MSYS_NO_PATHCONV=1`. (6) Os CSVs regenerados no container saem com LF em vez de CRLF (conteúdo idêntico, só o hash muda).
- **Verificação humana:** o Caio deve conferir a interface do Airflow, trocar `AIRFLOW_ADMIN_PASSWORD`, `AIRFLOW_FERNET_KEY` e `AIRFLOW_SECRET_KEY` do `.env` antes de qualquer uso fora desta máquina, e decidir se os DAGs semanais devem ficar ativos ao subir (hoje não nascem pausados). O download com `refresh=true` não foi testado (precisa de internet e o portal oscila).

## Redesenho visual do dashboard (24/11/2026)
- **O que o Claude Code fez:** criou `.streamlit/config.toml` (tema claro), `app/assets/style.css` (tema, cabeçalho, cartões, abas, rodapé, ajustes para telas estreitas) e `app/ui.py` (componentes HTML pequenos: cabeçalho com selos, cartões de indicadores, painel Top 5, estilos de gráfico, rodapé). Refez `app/dashboard.py` (mapa em cartão com Top 5, ranking com busca e barra de escala, abas Bairro, Sensor e Modelo em cartões, estado de erro amigável); `app/data.py` e `app/api_client.py` só ganharam funções novas. O Dockerfile copia `.streamlit/` e o compose passa `API_PUBLIC_URL` para o link da documentação. Os avisos de honestidade foram mantidos (índice não calibrado, sensor fora do modelo, dados simulados). Testes do dashboard atualizados (22). Rodou o dashboard de verdade (local e no Docker) e conferiu capturas de tela de cada aba.
- **Problemas encontrados e corrigidos:** o CSS escondia a tag `footer` (o rodapé virou `div`); a barra do ProgressColumn mostrava ponto decimal (virou coluna de texto com vírgula mais barra); a legenda do Plotly cobria o título do eixo.
- **Verificação humana:** o Caio deve olhar o dashboard em `http://localhost:8501` no notebook e no projetor, e em tela de celular, que não consegui verificar visualmente (a janela de captura ficou fixa em ~1536x682). Os tiles do mapa precisam de internet. As barras da coluna Escala do ranking seguem o tema (verde-azulado), não a escala quente. A frase "Como ler" da aba Modelo ainda usa ponto decimal.

## Identidade visual, login e .gitignore (24/11/2026)
- **O que o Claude Code fez:** criou o logo (`app/assets/logo.svg`) e o nome em duas cores, refez o cabeçalho (faixa verde-azulada com selos), o rodapé com a marca e uma tela de login (`app/auth.py`) com usuário e senha vindos do `.env` (`DASHBOARD_USER`, `DASHBOARD_PASSWORD`), botão Sair, bloqueio temporário após 5 falhas e acesso fechado quando não há credenciais. Atualizou compose, `.env.example`, README, CLAUDE.md e os testes (30 no dashboard). Acrescentou ao `.gitignore` a seção "# Embarcados e segredos" sem remover nada. Gerou uma senha aleatória no `.env` local (não versionado). Verificou no navegador a tela de login, a mensagem de erro e o painel após entrar (com uma senha de teste num servidor local de uso único).
- **Verificação humana:** o Caio deve ler a senha em `.env` (`DASHBOARD_PASSWORD`), entrar em http://localhost:8501 e dizer se o logo e as cores agradam (o logo é uma proposta, não um desenho profissional). O login protege só o dashboard; a API na porta 8000 continua sem autenticação. A sessão some ao recarregar a página. Não verifiquei celular nem projetor.


## Fechamento: clone limpo, setup, login e rede (24/11/2026)
- **O que o Claude Code fez:** versionou `models/best_model.joblib` (44,6 MB) e os três CSVs de `data/processed/` (total novo ~46 MB, abaixo do limite de 80 MB combinado), com exceções no `.gitignore` e um teste (`tests/test_repo_arquivos.py`) que confere os arquivos mínimos; criou `scripts/setup_env.py` (gera `.env` e senhas sem imprimi-las) e `scripts/doctor.py`; acrescentou `DASHBOARD_AUTH=off` (padrão: ligado), variáveis de porta e `BIND_ADDRESS` (API e dashboard em 127.0.0.1 por padrão; Mosquitto continua em 0.0.0.0); ajustou `demo.ps1` e `demo.sh` (mostram o usuário e onde está a senha, nunca a senha); trocou o teste de integração MQTT para um tópico exclusivo, SQLite temporário e limpeza da sessão no broker; apagou do Postgres do compose, com `DELETE`, as 12 linhas de 4 estações `teste-%` (antes 12, depois 0; sem `down -v`); atualizou `docs/DADOS.md` (licenças) e o CLAUDE.md (limitações). A licença ODbL dos dois conjuntos do portal foi lida nos metadados da API CKAN e a do Open-Meteo em open-meteo.com/en/licence e /en/terms; a do InfoDengue não foi localizada, como informado.
- **Clone limpo (feito pelo Claude, em pasta temporária, projeto `adtest`, portas 18000, 18501, 15000, 11883 e 15433):** `setup_env`, `doctor` e `demo.sh` rodaram; `/health` ok com o modelo do Registry após o seed do MLflow, `/predictions/latest` devolveu 94 bairros (37 alto, 32 baixo, 25 médio, fonte csv), o dashboard respondeu 200 e API e dashboard recusaram conexão pelo IP da máquina. O projeto de teste foi removido com `down -v` só nele; a pilha principal ficou intacta.
- **Não verificado / para o Caio:** a tela de login do clone não foi aberta no navegador (só HTTP 200); a CRLF que o Git aplica nos CSVs ao clonar no Windows não foi avaliada em Linux; o `*.bak` e o conteúdo do `.env` do Caio não foram revistos por ele; as licenças devem ser relidas por quem assina o relatório (a verificação foi automatizada, por texto das páginas). O Caio ainda precisa decidir se publicar o modelo de 44,6 MB no GitHub é aceitável para o grupo e para a disciplina.

### 25/11/2026: estação simulada (Open-Meteo)

O Claude Code trocou a fonte do publicador MQTT do ESP32 para a API Open-Meteo (`src/api_publisher.py`, `src/export_sensor_csv.py`), atualizou os textos e escreveu os testes correspondentes.

- **Verificação:** auditoria de 09/12/2026: `GET /sensor/weekly` devolveu as 8 estações (AFOGADOS, BOA VIAGEM, BOA VISTA, CASA FORTE, IBURA, IPUTINGA, PINA, VARZEA); `/operacao` com leituras válidas e nenhuma inválida; ingestor e Mosquitto `healthy`. O Caio revisou o resultado da auditoria em 09/12/2026 e confirmou que o sistema está funcional.

### 25/11/2026: projeção sazonal 2026

O Claude Code implementou a projeção sazonal mensal (`src/projecao.py`, endpoint `/projecao/2026`, aba "Projeção 2026" do dashboard, figuras e testes) e rodou os backtests A e B.

- **Verificação:** auditoria de 09/12/2026: CSV com 1.128 linhas (94 x 12), método `recencia_h1`, backtests 0,518 (A) e 0,595 (B) conferidos em `reports/projecao_backtest.json`; `GET /projecao/2026` respondeu 200 com o aviso. O Caio revisou o resultado da auditoria em 09/12/2026 e confirmou que o sistema está funcional.

### 26/11/2026: inferência ao vivo e rastreabilidade dos requisitos de ML

O Claude Code implementou `src/predict_live.py` (clima da estação simulada + casos do painel real), a tabela `predictions_live`, o endpoint `/predictions/live`, a seção de demonstração na aba Sensor, a tarefa `inferencia_ao_vivo` no DAG semanal, o aumento do histórico do publicador para 80 dias, o documento `docs/REQUISITOS_ML.md` e os testes correspondentes.

- **Verificação:** auditoria de 09/12/2026: `GET /predictions/live` respondeu 200 com o aviso de demonstração; DAGs importam sem erro no Airflow. O Caio revisou o resultado da auditoria em 09/12/2026 e confirmou que o sistema está funcional.

### 03/12/2026: auditoria contra a especificação de AM

O Claude Code auditou o repositório contra a especificação: tornou o `docker compose up` o comando único (sem perfis, com seed do MLflow antes da API e serviço `sensor-agg`), moveu o publicador para `embedded/`, criou `GET /operacao` e o bloco Operação do dashboard, o experimento 06 (k-fold aleatório como ilustração, sem usar o teste) e a figura de estabilidade por fold; executou o notebook de EDA, testou o download com refresh do portal em diretório temporário (13 arquivos idênticos aos já usados) e atualizou a documentação e os testes.

- **Verificação:** auditoria de 09/12/2026: `pytest` com 335 passed e 3 skipped; `docker compose up --build -d` com os 10 serviços de pé (8 `healthy`, 2 sem healthcheck); `POST /predict` válido (200) e inválidos (422). O Caio revisou o resultado da auditoria em 09/12/2026 e confirmou que o sistema está funcional.

### 03/12/2026: identificação, licença e artefatos do MLflow

O Claude Code incluiu no README a identificação (integrantes e site informados pelo grupo), a descrição, a estrutura de pastas e as licenças; criou o `LICENSE` (MIT); corrigiu o nome do professor; e criou `src/mlflow_artefatos.py` para anexar artefatos existentes ao MLflow sem retreinar, com o mesmo registro no `seed-mlflow`.

- **Verificação:** auditoria de 09/12/2026: run `modelo-final` com os artefatos anexados, run `resumo-comparacao` e modelo registrado com alias `champion` conferidos no `mlflow.db`; números do relatório conferidos contra `reports/teste_final.json` e `models/model_meta.json`. O Caio revisou o resultado da auditoria em 09/12/2026 e confirmou que o sistema está funcional.
