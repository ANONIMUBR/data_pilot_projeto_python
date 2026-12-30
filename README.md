# DataPilot

Painel de vendas em Python com Streamlit, Plotly e assistente de IA via OpenRouter.  
A regra principal do projeto é simples: **o Python calcula, a IA só explica.** Assim o assistente consulta as funções de métricas do próprio projeto e não inventa números.

## O que o projeto faz

A aplicação possui dois menus:

1. **Painel**: exibe receita total, pedidos, ticket médio, clientes únicos, taxa de cancelamento e o gráfico de receita por mês, com filtro por categoria. Todos os valores são exibidos no padrão brasileiro (ex.: `R$ 29.932,38`).
2. **Conversa com os dados**: chat em português integrado ao OpenRouter, onde o modelo escolhe automaticamente qual ferramenta chamar para responder com base nas métricas calculadas em Python.

## Origem dos dados

Os dados brutos estão em `data/sales.csv` (pedidos com data, produto, categoria, cliente, cidade, canal, quantidade, preço unitário e status).

O script `src/etl.py` faz o tratamento com `pandas`:
- converte a coluna `data` e cria a coluna `mes`;
- padroniza a coluna `status` (remove espaços e converte para minúsculas);
- remove registros duplicados;
- calcula a coluna `receita` (`quantidade * preco_unitario`);
- salva a base tratada em `data/sales_etl.csv` usando `;` como separador e `,` como decimal.

## Estrutura do projeto

```text
data/
  sales.csv          # Dados brutos de vendas
  sales_etl.csv      # Dados tratados gerados pelo ETL
src/
  app.py             # Interface Streamlit (Painel e Conversa com os dados)
  etl.py             # Limpeza e preparação dos dados
  llm.py             # Integração com OpenRouter e definição das ferramentas
  metrics.py         # Funções de cálculo de métricas e formatação numérica
.env.example         # Exemplo de configuração de variáveis de ambiente
.gitignore           # Arquivos ignorados pelo Git (inclui .env)
main.py              # Ponto de entrada da aplicação
pyproject.toml       # Metadados e dependências do projeto
requirements.txt     # Lista de dependências para instalação via pip
README.md            # Documentação do projeto
```

## Como instalar e rodar

### 1. Instalar dependências

```bash
pip install -r requirements.txt
```

### 2. Configurar as variáveis de ambiente

Copie `.env.example` para `.env` e informe sua chave da API do OpenRouter:

```bash
cp .env.example .env
```

Conteúdo do `.env`:

```env
OPENROUTER_API_KEY=sua_chave_aqui
OPENROUTER_MODEL=openrouter/free
```

> O arquivo `.env` já está no `.gitignore` para não expor sua chave no repositório.

### 3. Preparar os dados (ETL)

Se quiser regenerar o arquivo tratado a partir de `data/sales.csv`:

```bash
python -m src.etl
```

### 4. Executar o app

```bash
streamlit run main.py
```

## Ferramentas disponíveis para a IA

No arquivo `src/llm.py`, o modelo tem acesso às seguintes ferramentas (todas calculadas em `src/metrics.py`):

- **`resumo_vendas`**: retorna os principais indicadores consolidados dos pedidos concluídos (receita total, total de pedidos, produtos vendidos, clientes únicos e ticket médio).
- **`receita_mensal`**: retorna a receita dos pedidos concluídos agrupada por mês.
- **`taxa_cancelamento`**: retorna a taxa de cancelamento dos pedidos em percentual.

## Melhorias aplicadas

- Reorganização do projeto em `data/` e `src/` para separar dados, ETL, métricas, LLM e interface.
- Padronização de nomes de variáveis e funções em português (`snake_case`).
- Formatação numérica e monetária no padrão brasileiro (ex.: `R$ 29.932,38` e `12,34%`).
- Navegação entre **Painel** e **Conversa com os dados** com `st.navigation`.
- Integração do chat com chamada de ferramentas (*tool calling*) pelo OpenRouter usando o modelo gratuito `openrouter/free`.

## Capturas de tela

![Página de exibição dos dados, dashboard](./assets/dashboard.png)
![Página de comunicação com o chatbot](./assets/chatbot.png)
