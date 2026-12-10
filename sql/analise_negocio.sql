-- 1. Faturamento mensal e crescimento MoM (Month-over-Month)
WITH faturamento_mensal AS (
    SELECT 
        strftime('%Y-%m', p.data_pedido) AS mes,
        COUNT(p.id_pedido) AS total_pedidos,
        ROUND(SUM(pr.preco), 2) AS receita_total
    FROM pedidos p
    JOIN produtos pr ON p.produto_id = pr.produto_id
    WHERE p.status = 'Entregue'
    GROUP BY 1
)
SELECT

    mes,
    total_pedidos,
    receita_total,
    ROUND(
        (receita_total - LAG(receita_total) OVER (ORDER BY mes)) / NULLIF(LAG(receita_total) OVER (ORDER BY mes)) * 100.0 /
    LAG(receita_total) OVER (ORDER BY mes),
    2) AS crescimento_percentual
FROM faturamento_mensal;

-- 2. Impacto dos atrasos logísticos por Estado
SELECT 
    c.estado,
    COUNT(p.pedido_id) AS pedidos_entregues,
    ROUND(AVG(CASE WHEN p.dias_atraso > 0 THEN 1.0 ELSE 0.0 END) * 100, 1) AS taxa_atraso_pct,
    ROUND(AVG(p.nota_avaliacao), 2) AS nota_media
FROM pedidos p
JOIN clientes c ON p.cliente_id = c.cliente_id
WHERE p.status = 'Entregue'
GROUP BY c.estado
ORDER BY taxa_atraso_pct DESC;

-- 3. Receita e Taxa de Cancelamento por Categoria
SELECT 
    pr.categoria,
    COUNT(p.pedido_id) AS total_pedidos,
    ROUND(SUM(CASE WHEN p.status = 'Entregue' THEN pr.preco ELSE 0 END), 2) AS receita_efetiva,
    ROUND(AVG(CASE WHEN p.status = 'Cancelado' THEN 1.0 ELSE 0.0 END) * 100, 1) AS taxa_cancelamento_pct
FROM pedidos p
JOIN produtos pr ON p.produto_id = pr.produto_id
GROUP BY pr.categoria
ORDER BY receita_efetiva DESC;
