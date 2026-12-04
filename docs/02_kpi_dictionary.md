# Contratos de KPIs — versión final local

Datos Olist, Brasil. Moneda BRL sin conversión. Ventana principal por compra: [2017-02-01,2018-08-01); población comercial delivered. No asumir zona horaria dominicana en timestamps sin zona. Denominador cero = NA.

| Indicador | Grano y definición | Exclusiones y cobertura |
|---|---|---|
| Pedidos entregados | COUNT DISTINCT order_id | Estado delivered, fecha de compra dentro de ventana |
| Unidades entregadas | Filas order_items con pedido delivered | Una fila por order_id+order_item_id; faltantes de categoría se conservan |
| Valor de artículos | Suma price por artículo | BRL sin flete, no beneficio ni ingreso contable; centavos enteros en Python, DECIMAL en SQL |
| Valor promedio por artículo | Valor/unidades; AVG(price) | No es ticket por pedido ni margen |
| Participación en valor | Valor categoría/valor todas categorías*100 | Incluye Sin categoria; suma 100% salvo redondeo |
| Crecimiento comparable | (Valor feb–jul 2018/valor feb–jul 2017-1)*100 | Misma ventana de meses; base cero=NA; no proyección |
| Tasa de retraso | Pedidos con día real>día estimado / pedidos elegibles | Entregados, ambas fechas válidas y real>=compra; días calendario, igualdad a tiempo |
| Tiempo de entrega | Segundos compra→entrega/86400; mediana por categoría | Negativos=NA; no comparar duración con promesa sin definir fecha |
| Calificación media | Media de score válido 1–5; una reseña por pedido | Última respuesta, creación, review_id, SHA256 UTF16LE(título+'|'+mensaje), score como desempate; nulos no son cero |
| Cobertura de reseñas | Pedidos con score válido/pedidos entregados | Mostrar junto a la media |
| Pedidos por categoría | COUNT DISTINCT order_id que contiene categoría | Un pedido mixto aparece en varias categorías; no sumar como total global |
| Recompra a 90 días | Clientes con otra compra entregada posterior a primera y <=90 días / clientes elegibles | customer_unique_id; primera entregada observada usando historia anterior; elegibles primera en ventana y <=corte-90 días; sin garantía de historia de por vida |
| Retención de cohorte | Clientes con compra en mes de edad M / tamaño cohorte | Cohorte por mes de primera entregada observada, M0=100%; no observable=NA; observado sin compra=0 |

## Controles de unión y fuentes

Agregar pagos a pedido antes de comparar artículos+flete. Reconciliar valor/unidades antes y después de joins. Reseñas se deduplican antes de unir; logística de categorías usa puente único pedido-categoría. ZIP geográfico repetido nunca se une directamente al grano de artículo.

## ML

Etiqueta de retraso igual al KPI, instante de predicción aprobación. Partición por fecha de aprobación y maduración de etiqueta antes del siguiente corte para train y validación. Ver model card. Reportar AP (average precision), ROC-AUC, precisión, recall, F1, Brier, alertas, calibración y matriz TN/FP/FN/TP. Capacidad <=20% de alertas es hipotética para elegir umbral en validación; no garantizada en test y no alcanzada.

## Lecturas exploratorias de categoría

Evidencia limitada si categoría ausente, <200 pedidos, <200 fechas o <100 reseñas. Entre grupos restantes con >=2% del valor, retraso por encima del global o reseña por debajo del global → revisar operación; en caso contrario candidata comercial. Resto seguimiento. No sustituye inferencia causal, costos ni evaluación de inventario; no es score de rentabilidad.
