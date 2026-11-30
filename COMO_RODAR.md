# Como rodar o CommunityLab

## Execução independente no Windows

Pré-requisitos: Git, Python 3.11 ou 3.12 e uv instalado.

Em uma nova instalação:

```cmd
git clone https://github.com/MCLG1661/CommunityLab.git
cd CommunityLab
uv sync --extra dev
```

Crie o arquivo .env na raiz (não versione este arquivo). Inclua COHERE_API_KEY com sua própria chave válida. Não copie credenciais da equipe nem use valores de exemplo como credenciais reais.

Execute:

```cmd
Iniciar-CommunityLab.cmd
```

O inicializador usa .venv, com fallback para o ambiente irmão CommunityLab-revisao-76 se existente. Configura armazenamento local, modelo command-r-plus-08-2024, limite de saída 4096 e timeout de 180 segundos. Acesse http://127.0.0.1:8502. A disponibilidade do modelo e os limites dependem da conta Cohere.

## Homologação com dados fictícios

1. Importe data/samples/teste_recuperacao.json e declare corretamente a natureza fictícia.
2. Processe e confira histórias, evidências e ativos.
3. Revise o case na Curadoria. Aprovação editorial não equivale a autorização de publicação.
4. Consulte Histórico e reabra o pacote. Reinicie a aplicação para verificar persistência.

O armazenamento local usa ~/.communitylab/storage por padrão; COMMUNITYLAB_STORAGE_DIR permite escolher outro diretório. Preserve essa pasta em backups privados. O armazenamento local não foi homologado para concorrência multiusuário. Não exponha a aplicação à internet nem versione pacotes com dados pessoais.

## OCI e outras plataformas

O inicializador Windows seleciona explicitamente COMMUNITYLAB_STORAGE_BACKEND=local. Para a implantação OCI, consulte [o guia de deployment](docs/DEPLOYMENT_ORACLE_VM.md) e a configuração de credenciais no [README](README.md). A OCI independente não foi homologada.

Para desenvolvimento, use uv sync --extra dev e uv run python -m pytest -q. A execução padrão do Streamlit é uv run streamlit run app/main.py; configure o backend e as credenciais adequadamente antes de processar.

## Segurança e limitações

Dados reais exigem sal privado e autorização explícita dos provedores; consulte [privacidade e segurança](docs/security/privacy-hardening.md). A homologação local utilizou somente dados fictícios. Uma chave de avaliação não implica direito de uso comercial. A revisão humana continua obrigatória.

Consulte o [README](README.md), [guia da interface](READMEFrontend.md) e [plano CATP](docs/CATP_TEST_PLAN.md).
