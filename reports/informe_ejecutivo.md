# CommerceIQ DR — informe ejecutivo

Datos históricos de Olist, **Brasil**. Santo Domingo es un escenario empresarial ficticio; no son resultados dominicanos.

## Decisión y alcance
Identificar categorías para revisión comercial u operativa, considerando valor, evolución y experiencia. Ventana provisional: febrero de 2017 a julio de 2018 (mes de compra), pedidos entregados. No se mide rentabilidad ni se recomiendan recortes de catálogo sin costos, inventario y validación local.

## Resumen verificado
- 89,110 pedidos entregados; 101,825 unidades; BRL 12,230,652.13 en artículos, sin flete.
- Retrasos: 6.86% de 89,102 pedidos elegibles. Fecha real posterior al día calendario prometido.
- Calificación media 4.14/5; cobertura de reseñas 99.31%. Una reseña determinística por pedido.
- Recompra observada a 90 días: 2.05% de 68,425 clientes con ventana completa. No mide fidelidad de por vida.

## Categorías principales (misma ventana)
| Categoría original | Valor BRL | Participación | Retraso % | Reseña | Crecimiento feb–jul 2018/2017 % | Lectura exploratoria |
|---|---:|---:|---:|---:|---:|---|
| beleza_saude | 1,097,800.05 | 8.98% | 7.61 | 4.21 | 210.2 | Revisar operación |
| relogios_presentes | 1,085,612.33 | 8.88% | 7.41 | 4.11 | 247.1 | Revisar operación |
| cama_mesa_banho | 958,260.32 | 7.83% | 7.60 | 3.99 | 104.1 | Revisar operación |
| esporte_lazer | 892,768.08 | 7.30% | 6.72 | 4.22 | 127.8 | Candidata comercial |
| informatica_acessorios | 844,078.81 | 6.90% | 6.46 | 4.07 | 112.4 | Revisar operación |
| moveis_decoracao | 652,031.99 | 5.33% | 7.29 | 4.05 | 130.8 | Revisar operación |
| cool_stuff | 586,506.24 | 4.80% | 5.84 | 4.22 | 7.3 | Candidata comercial |
| utilidades_domesticas | 552,750.68 | 4.52% | 5.34 | 4.18 | 191.9 | Candidata comercial |
| automotivo | 527,985.78 | 4.32% | 7.52 | 4.13 | 158.5 | Revisar operación |
| brinquedos | 445,688.04 | 3.64% | 6.44 | 4.24 | 34.9 | Candidata comercial |

## Acciones propuestas
1. Evaluar un piloto comercial acotado en esporte_lazer, cool_stuff, utilidades_domesticas. Su volumen y valor justifican atención y pasan la comparación operativa descriptiva; medir margen e incremento neto antes de ampliar presupuesto.
2. Investigar vendedores, estados brasileños y mezcla de pedidos en beleza_saude, relogios_presentes, cama_mesa_banho antes de impulsar demanda. La etiqueta señala retrasos por encima del promedio o reseñas por debajo, no prueba que la categoría cause el problema.
3. Planificar capacidad revisando picos y la mezcla de categorías: el mayor valor mensual observado fue 2017-11, BRL 987,765.37. Un pico no demuestra estacionalidad repetible ni efecto causal de una campaña.
4. Recuperar la clasificación ausente y validar costos, disponibilidad y márgenes por categoría. Sin esos datos, no convertir este análisis en una recomendación de rentabilidad.

## Cómo se construye la lectura exploratoria
Evidencia limitada: categoría desconocida, <200 pedidos, <200 fechas elegibles o <100 reseñas. Para categorías con suficiente evidencia y >=2% de valor, se propone revisar operación si el retraso supera el promedio general o la reseña está debajo del promedio general; las demás son candidatas comerciales. El resto queda en seguimiento. Estos umbrales son supuestos transparentes, no un score validado; no controlan confusores ni incertidumbre estadística. Las tasas por categoría usan pedidos distintos, que pueden aparecer en varias categorías.

## Modelo experimental de retrasos
Regresión logística contra probabilidad constante. Test temporal: AP 0.072 (referencia 0.041), ROC-AUC 0.633, precisión 0.072, recall 0.459, F1 0.124; alertas 26.3%. Brier 0.0390. Matriz [TN,FP,FN,TP]: [17598, 5999, 546, 463].
Instante: aprobación. Separación por aprobación, con embargo de etiquetas en entrenamiento y validación. Umbral elegido solo en validación maximizando F1 con <=20% de alertas (capacidad hipotética). No se reajusta con test. Se excluyen eventos posteriores, reseñas y fecha prometida de las variables. La etiqueta usa fechas de entrega y promesa, únicamente para evaluación.
No se recomienda desplegar: precisión baja y tasa de alertas en test superior al 20% hipotético usado en validación. No se cambia el umbral después de observar test. Hay cambio de distribución temporal; la política requiere rediseño y nueva validación futura.
Se asume que valor, flete, categoría y ubicación de cliente están disponibles al aprobar; esto debe comprobarse en el sistema real. El modelo se evaluó únicamente entre pedidos entregados con fechas válidas. No cubre cancelaciones ni pedidos sin entrega y no está aprobado para producción.

## Calidad y límites
- Pedidos sin artículos: 775; no asignarles ventas artificiales.
- Pedidos entregados sin fecha real: 8; excluidos de tasa de retrasos.
- Aprobación anterior a compra: 0; excluida de ML. Entrega anterior a compra: 0; no elegible para logística.
- Todos los originales se conservan; hashes e inventario en reports/data_quality.json. ZIP geográfico no es único; no se une sin agregación previa.
- Diferencias entre pagos y artículos+flete se registran, no se corrigen inventando ingresos.
- Meses extremos excluidos provisionalmente. Mejor cobertura aparente no garantiza completitud; agosto de 2018 se trata como sensibilidad, no se interpreta como caída de demanda.
- Las recomendaciones se basan en Brasil histórico. Aplicación dominicana requiere datos y validación locales. No hay conversión a DOP.

## Entregables y reproducción
README.md contiene el comando de reproducción. Tablero: dashboards/commerceiq.html. Notebook ejecutado: notebooks/commerceiq_analysis.ipynb. SQL Server: sql/10_analytics.sql y scripts/run_sqlserver.py. Las validaciones ejecutadas y sus límites se registran en reports/validation.json.
