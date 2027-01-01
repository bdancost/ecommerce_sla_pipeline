# Pipeline de Dados — Monitoramento de SLA (E-commerce)

Projeto de Engenharia de Dados (Trilha JR) para monitorar o cumprimento de SLA de entrega de um pequeno e-commerce, construído com Python, SQLite, SQL e pytest.

## Fonte do dado

Os dados são sintéticos, gerados localmente pelo script `src/seed_data.py` com seed fixa (`42`) para que qualquer pessoa reproduza exatamente a mesma base. A escolha por um gerador local permitiu simular um cenário realista de e-commerce brasileiro (`Faker("pt_BR")`) com atrasos por transportadora, pedidos cancelados sem data de entrega e sujeiras propositais (duplicatas e espaços extras em UF) para validar as transformações.

## Tabelas e granularidade (4 tabelas, 30 campos)

- **`customers` (6 campos):** 1 linha = 1 cliente cadastrado (`customer_id` PK, `name`, `email`, `state`, `city`, `created_at`).
- **`products` (6 campos):** 1 linha = 1 produto do catálogo (`product_id` PK, `sku`, `product_name`, `category`, `unit_price`, `stock_qty`).
- **`orders` (10 campos):** 1 linha = 1 pedido realizado (`order_id` PK, `customer_id` FK, `order_status`, `order_purchase_at`, `order_approved_at`, `order_shipped_at`, `order_estimated_delivery_date`, `order_delivered_at`, `carrier`, `freight_value`).
- **`order_items` (8 campos):** 1 linha = 1 item dentro de um pedido (`order_item_id` PK, `order_id` FK, `product_id` FK, `quantity`, `unit_price_at_purchase`, `discount_amount`, `item_status`, `sla_prep_hours`).

## Arquitetura em 3 camadas

Como o SQLite não possui schemas nativos em um único arquivo `.db`, as três camadas são separadas por prefixos de tabela em `data/warehouse.db`:

- **`raw_*` (bruta):** cópia fiel dos CSVs em `data/raw/`, com todas as colunas como `TEXT` (`src/load_raw.py`). Nenhum dado é alterado ou deduplicado aqui.
- **`refined_*` (transformada):** arquivos em `sql/refined/` executados por `src/run_refined.py`. Converte tipos, transforma strings vazias em `NULL` (`NULLIF`), padroniza UF (`UPPER(TRIM(state))`), remove duplicatas (`ROW_NUMBER()`) e calcula `is_delayed`, `delay_days` e `net_item_value`.
- **`mart_*` (indicadores):** um arquivo `.sql` por indicador em `sql/marts/`, executados por `src/run_marts.py`:
  - `kpi_sla_geral.sql`: total entregue, total no prazo, atrasados, `%` de SLA e média de dias de atraso.
  - `kpi_sla_por_transportadora.sql`: cumprimento de SLA e atraso médio por transportadora (`carrier`).
  - `kpi_sla_por_uf.sql`: SLA por estado (`JOIN` entre `refined_orders` e `refined_customers`).
  - `kpi_receita_impactada_atraso.sql`: receita total e receita impactada por atraso por categoria (`JOIN` entre `refined_orders`, `refined_order_items` e `refined_products`).

## Decisões sobre os dados

- **Apenas `order_status = 'delivered'` no denominador do SLA:** pedidos `canceled`, `processing` ou `shipped` ainda não têm desfecho de entrega e distorceriam a taxa de atraso.
- **Deduplicação apenas na camada `refined`:** as 3 linhas duplicadas propositais em `raw_orders` (203 linhas) são mantidas intactas na camada bruta para auditoria e removidas em `refined_orders` (200 linhas).
- **Multiplicação por `100.0` nos percentuais:** no SQLite, divisão entre inteiros trunca o resultado (`1 / 2 = 0`), então o cálculo força ponto flutuante.
- **Banco local fora do Git:** `data/warehouse.db` está no `.gitignore` e é recriado do zero pelos scripts.

## Visualização dos indicadores

Os gráficos abaixo são gerados por `src/plot_kpis.py`, lendo exclusivamente da camada `marts` (sem nenhum cálculo no Python):

<img src="docs/charts/sla_por_transportadora.png" alt="SLA por Transportadora" width="750">

<img src="docs/charts/sla_por_uf.png" alt="SLA por UF" width="750">

<img src="docs/charts/receita_impactada_atraso.png" alt="Receita Impactada por Atraso" width="750">

## Como rodar do zero

```bash
git clone https://github.com/bdancost/ecommerce_sla_pipeline.git
cd ecommerce-sla-pipeline

python3 -m venv .venv
source .venv/bin/activate  # No Windows: .venv\Scripts\activate
pip install -r requirements.txt

python3 src/seed_data.py
python3 src/load_raw.py
python3 src/run_refined.py
python3 src/run_marts.py

pytest -v
```
