# 📊 Diagnóstico de Receita, Logística e Retenção (E-commerce)

## 1. Contexto e Problema de Negócio
Uma operação de e-commerce busca identificar oportunidades para aumentar a retenção de clientes e proteger a margem de receita, investigando o comportamento de compra, o desempenho por categoria e o impacto de atrasos logísticos na satisfação do consumidor.

## 2. Ferramentas e Técnicas Utilizadas
* **SQL (SQLite):** Extração e agregação de dados utilizando `CTEs`, `JOINs`, `CASE WHEN` e `Window Functions (LAG)` para cálculo de crescimento mensal (MoM).
* **Python (Pandas, Matplotlib, Seaborn):** Manipulação de dados, segmentação de clientes (**Análise RFM**) e visualização de dados.

## 3. Principais Insights Descobertos
* **Gargalo Logístico Regional:** Os estados do Nordeste lideram os atrasos na entrega — **PE (37,1%)**, **BA (35,7%)** e **CE (31,3%)** — enquanto estados do Sudeste e Sul mantêm taxas entre **5,4% (MG)** e **9,2% (SP)**.
* **Impacto Direto na Satisfação:** Pedidos entregues no prazo mantêm nota média acima de **4,6**, mas atrasos superiores a 2 dias derrubam a avaliação média para **~1,5**, reduzindo drasticamente a chance de recompra.

![Impacto do Atraso Logístico](impacto_atraso.png)

## 4. Recomendações de Negócio
1. **Revisão de SLA e Transportadoras no Nordeste:** Renegociar contratos logísticos ou avaliar centros de distribuição avançados para rotas atendendo PE, BA e CE.
2. **Campanha de Reativação Baseada em RFM:** Direcionar cupons de recompra exclusivamente para os clientes classificados como *Em Risco / Hibernando* (sem compras há mais de 120 dias), evitando desconto generalizado para clientes *Campeões*.

## 5. Estrutura do Projeto
```text
├── data/               # Script gerador e banco de dados SQLite (ecommerce.db)
├── sql/                # Consultas de negócio (CTEs, JOINs, Window Functions)
├── notebooks/          # Análise exploratória, segmentação RFM e visualizações
├── impacto_atraso.png  # Gráfico exportado para o relatório
└── README.md           # Documentação executiva do projeto
```