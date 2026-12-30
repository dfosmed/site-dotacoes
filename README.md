# SMED — Apuração de Dotações Orçamentárias

Sistema web local para análise de planilhas de contabilização da folha de pagamento da SMED, lançamento manual de encargos (**INSS** e **IPREM**), conferência de saldo orçamentário e exportação em `.xlsx` com fórmulas dinâmicas.

## Funcionalidades

- **Leitura automática da planilha de contabilização (`.xlsx` / `.xlsm`)**: identifica segmentos, recursos, rubricas, dotações e lançamentos `OP EXTRA`, ignorando linhas marcadas como `NÃO EMPENHAR`.
- **Lançamento manual de INSS e IPREM**: tabelas pré-configuradas por centro de custo e recurso (`25%`, `FUNDEB` e `EXTRA 25%`), com separação por regime no INSS, edição de dotações e consolidação automática no resumo.
- **Conferência de saldos e suplementação**: permite informar o saldo orçamentário de cada dotação e calcula em tempo real o saldo restante, a situação (`Saldo suficiente` / `Saldo insuficiente`) e o **Total a Ser Suplementado** (soma dos déficits).
- **Exportação para Excel (`.xlsx`)**: gera pasta de trabalho com abas consolidadas (`Resumo por Dotação`, `Encargos (INSS e IPREM)`, `Por Segmento e Dotação` e `Detalhamento`), fórmulas dinâmicas (`SUMIF`, `SUMIFS`, `COUNTIF`, `ABS`) e formatação condicional.

## Requisitos

- Python 3.10+
- Dependência:

```bash
pip install -r requirements.txt
```

## Autenticação (`.env`)

O sistema exige login com senha (`APP_PASSWORD`). Crie um arquivo `.env` na raiz do projeto com base em `.env.example` (o `.env` está no `.gitignore` e **não** é enviado ao GitHub):

```dotenv
APP_PASSWORD=sua_senha_aqui
```

## Como executar

No Windows, basta dar um duplo clique em **`Iniciar_Site.bat`**, ou executar pelo terminal na pasta do projeto:

```bash
python server.py
```

O servidor local sobe em `http://127.0.0.1:8765` (ou outra porta livre) e abre o navegador automaticamente.
