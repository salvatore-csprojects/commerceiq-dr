# Valor de artículos por categoría — 13 de noviembre de 2026

Fuente: resultado de SQL Server compartido por el usuario; Olist, Brasil. Contexto CommerceIQ DR simulado, sin resultados dominicanos.

## Validaciones

El usuario confirmó cero registros con precios vacíos, nulos o no convertibles mediante la consulta sugerida de TRY_CONVERT(DECIMAL(12,2), NULLIF(LTRIM(RTRIM(price)), '')); no se recibió su texto completo ejecutado. Esto no acredita plausibilidad de precios ni rentabilidad.

La salida final contiene 74 grupos y 110197 unidades de pedidos entregados. Suma de valor de artículos: BRL 13221498.11. Se reconcilió independientemente contra los CSV originales con aritmética Decimal y el mismo filtro delivered: coincide. Incluye Sin categoria (1537 unidades, BRL 170726.63); excluye flete.

## Hallazgo inicial

| Categoría original | Unidades | Valor BRL | Participación valor |
|---|---:|---:|---:|
| beleza_saude | 9465 | 1233131.72 | 9.33% |
| relogios_presentes | 5859 | 1166176.98 | 8.82% |
| cama_mesa_banho | 10953 | 1023434.76 | 7.74% |

El liderazgo cambia al medir valor: belleza/salud lidera, relojes/regalos es segunda y cama/mesa/baño tercera, pese a liderar esta última en unidades. Promedios derivados por artículo: BRL 130.28, 199.04 y 93.44, respectivamente. No confundir estos promedios con ticket por pedido ni margen.

Interpretación: volumen y valor aportan perspectivas diferentes; no se justifica todavía una prioridad final. Pendientes: evolución temporal, entregas, reseñas, controles de cobertura y discusión de limitaciones.

## Siguiente aprendizaje

El usuario explica el cambio entre rankings antes de añadir otra consulta. Después podrá incorporar participación o promedio por artículo al SQL, con definición explícita del denominador.

## Promedio por artículo confirmado por el usuario

El usuario compartió 74 grupos con AVG(TRY_CONVERT(DECIMAL(12,2), i.price)). Se verificaron los 74 promedios contra valor/unidades, con diferencia menor a 0.000001 BRL por la precisión de salida. Relojes/regalos: BRL 199.040276; cama/mesa/baño: BRL 93.438761. A dos decimales: 199.04 y 93.44; el primero es aproximadamente 2.13 veces el segundo. Promedios por artículo, no por pedido ni margen; agregan distintos productos y períodos, sin explicar por sí mismos la distribución de precios.

Práctica de AVG completada. Próximo paso: participación en valor total por categoría; después revisar cobertura temporal para analizar evolución sin comparar meses incompletos.

## Participación en valor confirmada

El usuario escribió y ejecutó la participación con SUM agregado y SUM(...) OVER (). Compartió las tres primeras filas: beleza_saude 9.326717%, relogios_presentes 8.820308%, cama_mesa_banho 7.740686%. Coinciden, a la precisión mostrada, con los importes divididos entre BRL 13221498.11. No se recibió la salida completa con porcentajes; no se certifica aún su suma en SQL. Sin categoria permanece en el denominador según la consulta compartida.

Siguiente ejercicio: auditar fechas de compra en orders (cantidad nula/vacía/no convertible) antes de obtener MIN/MAX del período. Luego revisar meses de borde y cobertura; las fechas extremas por sí solas no prueban meses completos.
