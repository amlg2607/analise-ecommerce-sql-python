import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
conn = sqlite3.connect('data/ecommerce.db')

query = """
SELECT p.pedido_id, p.cliente_id, p.data_pedido, p.status, p.dias_atraso, p.nota_avaliacao,
       c.estado, pr.categoria, pr.preco
FROM pedidos p
JOIN clientes c ON p.cliente_id = c.cliente_id
JOIN produtos pr ON p.produto_id = pr.produto_id
"""
df = pd.read_sql_query(query, conn)
df['data_pedido'] = pd.to_datetime(df['data_pedido'])

# 1. Gráfico: Impacto do Atraso na Satisfação
df_entregues = df[df['status'] == 'Entregue'].copy()
df_entregues['status_entrega'] = df_entregues['dias_atraso'].apply(
    lambda x: 'No Prazo' if x == 0 else ('Atraso Leve (1-2d)' if x <= 2 else 'Atraso Crítico (>2d)')
)

plt.figure(figsize=(8, 5))
ax = sns.barplot(
    data=df_entregues, x='status_entrega', y='nota_avaliacao',
    order=['No Prazo', 'Atraso Leve (1-2d)', 'Atraso Crítico (>2d)'],
    hue='status_entrega', palette=['#2ecc71', '#f1c40f', '#e74c3c'], legend=False, errorbar=None
)
plt.title('Impacto do Atraso Logístico na Satisfação do Cliente', fontsize=13, fontweight='bold')
plt.xlabel('')
plt.ylabel('Nota Média de Avaliação (1 a 5)')
plt.ylim(0, 5.5)
for container in ax.containers:
    ax.bar_label(container, fmt='%.2f', padding=3, fontweight='bold')
plt.tight_layout()
plt.savefig('impacto_atraso.png', dpi=300)
print("Gráfico 'impacto_atraso.png' salvo com sucesso!")

# 2. Análise RFM (Recência, Frequência e Valor Monetário)
data_ref = df_entregues['data_pedido'].max() + pd.Timedelta(days=1)
rfm = df_entregues.groupby('cliente_id').agg({
    'data_pedido': lambda x: (data_ref - x.max()).days,
    'pedido_id': 'count',
    'preco': 'sum'
}).rename(columns={'data_pedido': 'Recencia', 'pedido_id': 'Frequencia', 'preco': 'Valor'})

def segmentar(row):
    if row['Frequencia'] >= 4 and row['Recencia'] <= 60:
        return 'Campeões'
    elif row['Recencia'] > 120:
        return 'Em Risco / Hibernando'
    else:
        return 'Regulares'

rfm['Segmento'] = rfm.apply(segmentar, axis=1)
resumo_rfm = rfm.groupby('Segmento').agg(
    qtd_clientes=('Recencia', 'count'),
    recencia_media=('Recencia', 'mean'),
    freq_media=('Frequencia', 'mean'),
    ticket_total_medio=('Valor', 'mean')
).round(1)
resumo_rfm['pct_base'] = (resumo_rfm['qtd_clientes'] / len(rfm) * 100).round(1)

print("\n--- RESUMO SEGMENTAÇÃO RFM ---")
print(resumo_rfm)
conn.close()