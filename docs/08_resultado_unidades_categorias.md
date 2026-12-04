# Primer resultado por categoría — 13 de noviembre de 2026

Fuente: salida de SQL Server compartida por el usuario. Olist, Brasil; escenario dominicano ficticio. Métrica: filas de artículos de pedidos entregados, agrupadas por categoría, conservando NULL como Sin categoria.

## Validación y resultado

El usuario confirmó 112650 artículos y 32951 productos cargados, 96478 pedidos entregados y 110197 artículos entregados. Después de añadir el LEFT JOIN con productos, el conteo se mantuvo en 110197. La muestra inicial de ese JOIN mostró un producto con categorías diferentes; se indicó corregir la comparación entre i.product_id y p.product_id. No se recibió el texto completo de esa consulta, por lo que la causa exacta no fue certificada.

El resultado final compartido tiene 74 grupos: 73 categorías y Sin categoria. La suma de los 74 conteos fue verificada localmente: 110197. Sin categoria contiene 1537 unidades, coincidiendo con la revisión de CSV.

Primeras categorías: cama_mesa_banho 10953; beleza_saude 9465; esporte_lazer 8431. Juntas suman 28849 unidades, 26.18% de las unidades entregadas. Es una distribución histórica acumulada: no demuestra rentabilidad, crecimiento ni prioridad final.

## Aprendizaje

El usuario practicó COUNT, WHERE, JOIN, aliases, GROUP BY y COALESCE. La reconciliación antes y después de las uniones ayuda a detectar multiplicación o pérdida de filas; la muestra TOP no prueba por sí sola que el JOIN completo sea correcto.

## Próximo paso

Interpretar el resultado. Después incorporar valor vendido por categoría: price está almacenado como texto en la capa inicial y requiere conversión explícita a DECIMAL, auditoría de conversiones fallidas y reconciliación del total. No sumar ni descartar valores inválidos silenciosamente.
