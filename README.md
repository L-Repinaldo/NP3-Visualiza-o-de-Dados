# Cafeteria Analytics

Painel interativo para explorar vendas de uma cafeteria, desenvolvido em Python com Dash e Plotly.

## Catálogo

- [Sobre a aplicação](#sobre-a-aplicação)
- [Origem e conteúdo dos dados](#origem-e-conteúdo-dos-dados)
- [Proposta do dashboard](#proposta-do-dashboard)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Como executar](#como-executar)

## Sobre a aplicação

O **Cafeteria Analytics** é um dashboard web local para análise exploratória de vendas. A interface é construída com Dash; os dados são tratados com Pandas e os gráficos interativos são gerados com Plotly. O layout usa tema escuro e apresenta rótulos em português.

## Origem e conteúdo dos dados

O projeto utiliza o conjunto [Coffee Sales Dataset, publicado no Kaggle](https://www.kaggle.com/datasets/navjotkaushal/coffee-sales-dataset). A cópia usada pela aplicação está em `data/Coffe_sales.csv`.

Cada linha representa um registro de venda. Entre os campos disponíveis estão data e horário, bebida, valor registrado, forma de pagamento, hora do dia, período (manhã/tarde/noite), dia da semana e mês. O valor monetário não informa uma moeda no próprio dataset; por isso, o painel exibe números sem símbolo de moeda.

Na inicialização, `src/utils/data_loader.py` lê o CSV e converte `Date` para data/hora. O carregamento é armazenado em cache durante a execução. Os filtros compartilhados em `src/utils/filters.py` aplicam período e produto às páginas do dashboard.

## Proposta do dashboard

O painel organiza a análise em três páginas, acessíveis pela navegação superior:

| Página | O que apresenta |
| --- | --- |
| **Visão Geral** | Faturamento, quantidade de vendas, ticket médio e número de produtos no recorte; evolução diária do faturamento com média móvel de sete dias. Permite filtrar por período e produto. |
| **Vendas** | Faturamento mensal por produto, vendas por hora e período do dia, padrões por dia da semana e mês e comparação entre pagamentos em dinheiro e cartão. Permite filtrar por período e produtos. |
| **Produtos** | Comparação da quantidade de vendas e do faturamento por bebida, incluindo participação e preço médio. Permite filtrar por período e produtos. |

Os gráficos respondem aos filtros selecionados e exibem detalhes ao passar o cursor. Os indicadores e agregações descrevem os registros presentes no arquivo; não representam necessariamente toda a operação de uma cafeteria.

## Estrutura do projeto

```text
.
├── app.py                   # aplicação Dash, navegação e layout global
├── data/
│   └── Coffe_sales.csv      # dados de vendas
├── requirements.txt         # dependências Python
└── src/
    ├── assets/style.css     # estilos da interface
    ├── pages/               # páginas Visão Geral, Vendas e Produtos
    └── utils/               # leitura, filtros e estilos de gráficos
```

## Como executar

Requer Python instalado. No terminal, na pasta do projeto, crie e ative um ambiente virtual:

```bash
python -m venv .venv
source .venv/bin/activate
```

No Windows PowerShell, a ativação é feita com:

```powershell
.venv\Scripts\Activate.ps1
```

Instale as dependências e inicie o servidor:

```bash
pip install -r requirements.txt
python app.py
```

Abra no navegador o endereço local indicado pelo Dash no terminal (por padrão, `http://127.0.0.1:8050`). O modo de depuração está habilitado em `app.py`.
