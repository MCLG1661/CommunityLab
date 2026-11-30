
# CommunityLab

[![Version](https://img.shields.io/badge/version-v1.0.0-blue)](https://github.com/MCLG1661/CommunityLab/tree/v1.0.0)
[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![LLM](https://img.shields.io/badge/LLM-Gemini%20%7C%20Cohere%20%7C%20Groq-6941C6)](#funcionalidades)
[![Storage](https://img.shields.io/badge/Storage-Local%20%7C%20OCI-00796B)](#funcionalidades)
[![Validation](https://img.shields.io/badge/Validation-Local%20MVP-2E7D32)](#homologação-local--30112026)
[![Human review](https://img.shields.io/badge/Governance-Human%20review-555555)](#segurança-e-responsabilidade)

**Community Intelligence & Marketing Enablement**

Inteligência artificial aplicada à identificação de histórias de sucesso, gestão de evidências e produção responsável de conteúdo.

Projeto desenvolvido no Hackathon ONE G10 — Equipe 18 | Oracle Next Education, Alura e simulação No Country.

> MVP com homologação funcional local em 30/11/2026, utilizando dados fictícios e análise real Cohere. OCI independente não homologada. A IA sugere; pessoas verificam, decidem e autorizam.

## English Overview

A collaborative ONE G10 hackathon project that turns digital community interactions into traceable success stories and editorial suggestions. The documented MVP combines CSV/JSON ingestion, LLM analysis, human review and local or Oracle Cloud Infrastructure storage. My role was Project Manager, coordinating delivery and acceptance criteria with the team. This personal repository incorporates the consolidated team code; local functional acceptance was completed on 30 November 2026 with synthetic inputs, live Cohere analysis and local storage. Independent OCI acceptance remains pending. See the [team repository](https://github.com/No-Country-simulation/G10-Brasil-Equipe-18) for collaborative development.


[Business Case Study — English](BUSINESS_CASE.md)

---

## Professional Portfolio | Visão executiva

**Business challenge:** transformar interações dispersas de comunidades digitais em histórias e ativos editoriais rastreáveis, com revisão humana e controle de autorização de divulgação.

**Solution:** pipeline de ingestão CSV/JSON, análise com LLMs, geração de sugestões editoriais, curadoria humana e persistência local ou em Oracle Cloud Infrastructure (OCI).

**My role — Project Manager:** coordenação do projeto multidisciplinar, acompanhamento de entregas e critérios de aceitação, articulação das revisões técnicas e preparação da apresentação em colaboração com a equipe. O desenvolvimento é coletivo; os créditos individuais estão na seção Equipe.

**Business applications:** Community Intelligence, Marketing Intelligence, gestão de conhecimento e produção editorial assistida por IA. Não há publicação automática nem métricas de impacto comercial validadas neste registro.

**Portfolio repository:** esta é a cópia pessoal para apresentação profissional do projeto colaborativo ONE G10, Equipe 18. O [repositório da equipe](https://github.com/No-Country-simulation/G10-Brasil-Equipe-18) é a referência para o desenvolvimento colaborativo e seu estado mais recente. O estado técnico é apresentado nas seções seguintes.

[Assistir à demonstração](https://youtu.be/y0ZyTRXie10) · [Arquitetura e documentação](docs/architecture/README.md) · [Plano de aceitação](docs/CATP_TEST_PLAN.md)

---

## Problema e proposta

Relatos relevantes ficam dispersos nas comunidades digitais. O CommunityLab auxilia equipes de marketing e gestores de comunidades a identificar conquistas, projetos e experiências de superação, transformando evidências em propostas editoriais rastreáveis. Não realiza publicação automática.

## Funcionalidades

- Importação CSV/JSON e preparação de interações.
- Análise com Gemini, Cohere ou Groq, conforme configuração e política de dados.
- Histórias, citações vinculadas à origem, posts, cards, cases e testemunhos estruturados.
- Estúdio de conteúdo e curadoria humana, com validação factual, aprovação editorial e autorização de divulgação separadas.
- Persistência de pacotes e recuperação editorial pelo Histórico, com armazenamento local explícito ou OCI Object Storage quando configurado.

Os ativos são vinculados às mensagens de origem por meio das histórias e evidências; essa rastreabilidade não equivale à validação factual. A recuperação editorial da versão consolidada ainda requer homologação na OCI real. O lote reaberto não restaura o conjunto integral das interações originais.

Consulte o [guia da interface](READMEFrontend.md) para navegação, curadoria e limitações.

## Arquitetura

```mermaid
flowchart TD
 A[Importação] --> B[Preparação e proteção de dados]
 B --> C[Análise LLM]
 C --> D[Histórias e evidências]
 D --> E[Estúdio]
 E --> F[Curadoria humana]
 F --> G[Pacotes locais ou OCI]
 G --> H[Histórico]
 H --> E
```

A interface Streamlit utiliza serviços em `app/services` e estado de sessão. Os módulos do pipeline ficam em `src`. O diagrama é funcional, não uma garantia de cobertura de todos os módulos.

## Estado das entregas — 30/11/2026

| Entrega | Situação |
|---|---|
| Cases e testemunhos estruturados | Integrados (#67, #68) |
| Isolamento de lotes e proveniência | Integrado (#80) |
| Proteção de credenciais | Integrada (#81) |
| Avisos de edição de cases | Integrados (#82) |
| Privacidade e governança de provedores | Integradas (#83) |
| Dependências uv | Integradas (#84) |
| Centralização de estado | Integrada (#85) |
| Refatoração e diagnósticos | Integrados (#86) |
| Ajustes de evidências e curadoria | Integrados (#87) |
| Política de provedores no Docker | Integrada (#89) |
| Correção CATP-009 | Integrada na cópia pessoal (#3) |
| Execução Cohere e tratamento de falha de armazenamento | Integrados na cópia pessoal |
| Armazenamento local independente | Integrado na cópia pessoal |

Integração de código não equivale a implantação ou aceite operacional. Consulte o [Card 23](https://trello.com/c/dwxU4dBD) para evidências e pendências.

## Instalação e configuração

### Dependências e versões de Python

As dependências de execução ficam em `[project.dependencies]` do `pyproject.toml`, incluindo o modelo `pt_core_news_sm` do spaCy (instalado por URL, na mesma série 3.8 do spaCy). O intervalo de Python é `>=3.11,<3.13`, declarado em `[project].requires-python`. O arquivo `uv.lock` fixa as versões resolvidas e deve ser versionado.

Para atualizar dependências, edite o `pyproject.toml`, rode `uv lock` e faça o commit dos dois arquivos. Para rodar localmente: `uv sync --extra dev` e `uv run streamlit run app/main.py`.

No Streamlit Community Cloud, o gerenciador usado é o primeiro arquivo de dependências encontrado, na ordem `uv.lock`, `Pipfile`, `environment.yml`, `requirements.txt` e `pyproject.toml`. Por isso o repositório não deve conter `requirements*.txt`, `Pipfile` nem `environment.yml`. Selecione Python 3.11 ou 3.12 nas configurações do app.

O [guia geral de execução](COMO_RODAR.md) descreve a execução local independente, incluindo o inicializador Windows.

Na VM, o Dockerfile usa Python 3.11 e instala o projeto com `pip install .`, via setuptools. Esse fluxo não lê o `uv.lock`.

### Configuração de credenciais OCI

Para a VM com Docker, siga o [guia de implantação](docs/DEPLOYMENT_ORACLE_VM.md): a pasta `.oci/` é montada somente para leitura em `/run/oci`. O arquivo de configuração deve apontar para a chave dentro do contêiner. Variáveis OCI no `.env` não substituem esse arquivo no Compose.

O serviço também suporta:

1. **Streamlit Secrets** (recomendado para deploy no Streamlit Cloud):
   - Configure as cinco variáveis em `.streamlit/secrets.toml` (desenvolvimento local) ou em **Settings > Secrets** do app publicado.
   - Variáveis: `OCI_USER`, `OCI_FINGERPRINT`, `OCI_TENANCY`, `OCI_REGION`, `OCI_KEY_CONTENT`.
   - Use `.streamlit/secrets.toml.example` como referência (apenas os NOMES das variáveis, sem valores reais).
   - Quando secrets estão presentes, o sistema usa apenas eles, sem fallback silencioso para o arquivo de config.

2. **Arquivo ~/.oci/config** (fallback para desenvolvimento local):
   - Usado automaticamente quando Streamlit secrets não estão disponíveis.
   - Configure conforme a documentação oficial da OCI.

**Importante:** `secrets.toml` está no `.gitignore` e nunca deve ser commitado. Defina um sal secreto próprio em `SAL_PSEUDONIMIZACAO`; o Docker Compose exige esse valor e não inicia sem ele. Preserve o sal entre implantações para manter os pseudônimos estáveis.

## Segurança e responsabilidade

Dados reais exigem autorização explícita dos provedores em `LLM_PROVEDORES_DADOS_REAIS` e sal privado de pseudonimização. A lista vazia não autoriza provedores para dados reais; a variável é propagada pelo Docker Compose (#89). Dados de natureza desconhecida não devem ser enviados para análise real. Pseudonimização e mascaramento não garantem anonimização integral. Não versione credenciais, chaves ou dados pessoais. Preserve a revisão humana e a autorização de divulgação.

Veja [privacidade e segurança](docs/security/privacy-hardening.md).

## Testes e demonstração

```bash
uv sync --extra dev
uv run python -m pytest -q
```

[Vídeo demonstrativo](https://youtu.be/y0ZyTRXie10) · [Plano CATP](docs/CATP_TEST_PLAN.md) · [Histórico de homologação](docs/COMMUNITYLAB_HOMOLOGACAO_MVP.md).

A demonstração de 20/11 utilizou dados fictícios, Gemini e OCI. Resultados de testes pertencem aos respectivos commits e ambientes; não representam aceite geral do MVP.

## Homologação local — 30/11/2026

Com `data/samples/teste_recuperacao.json`, a execução real Cohere concluiu seis etapas, processou três interações em três canais, identificou duas histórias e gerou sete ativos. O Histórico apresentou dois objetos salvos e zero erros. A recuperação após reinicialização e a preservação das decisões de curadoria foram confirmadas pelo operador. Aprovação sem autorização não libera publicação.

A suíte anterior ao armazenamento local registrou 3.960 testes aprovados. Após a integração do armazenamento local, sete testes direcionados passaram; a suíte integrada apresentou um timeout de AppTest, cujo teste passou isoladamente. Não se declara uma execução integral sem falhas para essa revisão.

## Limitações e próximas etapas

- Armazenamento local para uso individual; concorrência multiusuário não homologada.
- OCI independente não homologada; não confundir com a infraestrutura coletiva.
- A análise real foi testada com dados fictícios; não implica autorização de uso comercial da API ou de dados reais.
- Foi observado mascaramento excessivo da palavra `Comecei` como `[NOME]`; a qualidade editorial exige revisão humana.
- Licença e direitos de exploração comercial permanecem pendentes de definição com a equipe.

## Equipe

| Integrante | Responsabilidade |
|---|---|
| Marcus | Project Manager |
| Tissiany Delmiro | Full Stack Developer |
| Jaqueline de Lira | AI Engineer |
| Luciene Godoy | Agent Engineer |
| Ketlyn Barbosa | Machine Learning Engineer (contribuição nas etapas iniciais) |

## Colaboração e licença

Utilize branches específicas, Conventional Commits e revisão independente antes de integrar à main. A licença será definida pela equipe; não se presume autorização de exploração comercial.

**CommunityLab — Histórias que inspiram. Inteligência que transforma.**
