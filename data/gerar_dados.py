import sqlite3, pandas as pd, numpy as np
from datetime import datetime, timedelta

np.random.seed(42)
n_clientes = 1500
estados = ['SP', 'RJ', 'MG', 'RS', 'PR', 'BA', 'PE', 'CE']
pesos_estados = [0.40, 0.15, 0.12, 0.08, 0.08, 0.07, 0.05, 0.05]

df_clientes = pd.DataFrame({
    'cliente_id': range(1, n_clientes + 1),
    'estado': np.random.choice(estados, n_clientes, p=pesos_estados),
    'data_cadastro': [datetime(2025, 1, 1) + timedelta(days=int(x)) for x in np.random.randint(0, 300, n_clientes)]
})

categorias = ['Eletrônicos', 'Casa e Decoração', 'Moda', 'Esportes', 'Beleza']
df_produtos = pd.DataFrame({
    'produto_id': range(1, 51),
    'categoria': np.random.choice(categorias, 50),
    'preco': np.round(np.random.uniform(30, 800, 50), 2)
})

n_pedidos = 5000
clientes_pedidos = np.random.choice(df_clientes['cliente_id'], n_pedidos)
produtos_pedidos = np.random.choice(df_produtos['produto_id'], n_pedidos)

datas_pedido = [
    min(pd.to_datetime(df_clientes.loc[df_clientes['cliente_id'] == cid, 'data_cadastro'].values[0]) + timedelta(days=int(np.random.exponential(scale=60))), datetime(2025, 12, 31))
    for cid in clientes_pedidos
]

status_lista = np.random.choice(['Entregue', 'Cancelado', 'Em Transporte'], n_pedidos, p=[0.88, 0.08, 0.04])

atrasos, notas = [], []
for i in range(n_pedidos):
    cid = clientes_pedidos[i]
    est = df_clientes.loc[df_clientes['cliente_id'] == cid, 'estado'].values[0]
    if status_lista[i] != 'Entregue':
        atrasos.append(-1)
        notas.append(1 if status_lista[i] == 'Cancelado' else -1)
    else:
        prob_atraso = 0.35 if est in ['BA', 'PE', 'CE'] else 0.08
        dias_atraso = int(np.random.randint(1, 10)) if (np.random.rand() < prob_atraso) else 0
        atrasos.append(dias_atraso)
        notas.append(int(np.random.choice([1, 2])) if dias_atraso > 2 else int(np.random.choice([4, 5], p=[0.3, 0.7])))

df_pedidos = pd.DataFrame({
    'pedido_id': range(1001, 1001 + n_pedidos),
    'cliente_id': clientes_pedidos,
    'produto_id': produtos_pedidos,
    'data_pedido': datas_pedido,
    'status': status_lista,
    'dias_atraso': atrasos,
    'nota_avaliacao': notas
})

conn = sqlite3.connect('data/ecommerce.db')
df_clientes.to_sql('clientes', conn, if_exists='replace', index=False)
df_produtos.to_sql('produtos', conn, if_exists='replace', index=False)
df_pedidos.to_sql('pedidos', conn, if_exists='replace', index=False)

print(pd.read_sql_query("""
SELECT c.estado, COUNT(p.pedido_id) AS pedidos_entregues,
       ROUND(AVG(CASE WHEN p.dias_atraso > 0 THEN 1.0 ELSE 0.0 END) * 100, 1) AS taxa_atraso_pct,
       ROUND(AVG(p.nota_avaliacao), 2) AS nota_media
FROM pedidos p JOIN clientes c ON p.cliente_id = c.cliente_id
WHERE p.status = 'Entregue' GROUP BY c.estado ORDER BY taxa_atraso_pct DESC
""", conn))
conn.close()