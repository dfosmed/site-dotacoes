# SMED — Apuração de Dotações Orçamentárias

Sistema web para análise de planilhas de contabilização da folha de pagamento da SMED, lançamento manual de encargos (**INSS** e **IPREM**), conferência de saldo orçamentário e exportação em `.xlsx` com fórmulas dinâmicas.

## Funcionalidades

- **Leitura automática da planilha de contabilização (`.xlsx` / `.xlsm`)**: identifica segmentos, recursos, rubricas, dotações e lançamentos `OP EXTRA`, ignorando linhas marcadas como `NÃO EMPENHAR`.
- **Lançamento manual de INSS e IPREM**: tabelas pré-configuradas por centro de custo e recurso (`25%`, `FUNDEB` e `EXTRA 25%`), com separação por regime no INSS, edição de dotações e consolidação automática no resumo.
- **Conferência de saldos e suplementação**: permite informar o saldo orçamentário de cada dotação e calcula em tempo real o saldo restante, a situação (`Saldo suficiente` / `Saldo insuficiente`) e o **Total a Ser Suplementado** (soma dos déficits).
- **Exportação para Excel (`.xlsx`)**: gera pasta de trabalho com abas consolidadas (`Resumo por Dotação`, `Encargos (INSS e IPREM)`, `Por Segmento e Dotação` e `Detalhamento`), fórmulas dinâmicas (`SUMIF`, `SUMIFS`, `COUNTIF`, `ABS`) e formatação condicional.

## Requisitos

- Python 3.10+
- Dependências:

```bash
pip install -r requirements.txt
```

## Autenticação (`.env` e Streamlit Secrets)

O sistema exige login com senha (`APP_PASSWORD`) tanto na interface Streamlit quanto no servidor local:

- **Execução local:** crie um arquivo `.env` na raiz do projeto com base em `.env.example` (o `.env` está no `.gitignore` e **não** é enviado ao GitHub):

```dotenv
APP_PASSWORD=sua_senha_aqui
```

- **Streamlit Community Cloud:** no painel do app, abra **Settings → Secrets** e configure:

```toml
APP_PASSWORD = "sua_senha_aqui"
```

## Deploy no Streamlit Community Cloud

- **Repository:** `dfosmed/site-dotacoes`
- **Branch:** `main`
- **Main file path:** `streamlit_app.py`

## Como executar localmente

### Opção 1: Interface Streamlit

```bash
streamlit run streamlit_app.py
```

### Opção 2: Interface web local (HTML/JS)

No Windows, dê um duplo clique em **`Iniciar_Site.bat`**, ou execute pelo terminal na pasta do projeto:

```bash
python server.py
```

O servidor local sobe em `http://127.0.0.1:8765` (ou outra porta livre) e abre o navegador automaticamente.
