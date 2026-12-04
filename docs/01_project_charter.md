# Project Charter — CommerceIQ DR

Estado: proyecto local terminado, 3 de diciembre de 2026. Rol simulado: analista para gerencia comercial, operaciones y experiencia del cliente.

## Problema y decisión

Empresa ficticia con múltiples nichos necesita decidir dónde concentrar esfuerzos comerciales y qué categorías requieren revisar entregas antes de impulsar ventas.

**Pregunta central:** ¿Qué categorías debería priorizar la empresa, considerando sus ventas, su evolución y la experiencia de entrega al cliente?

Olist es una operación de Brasil; Santo Domingo solo es el escenario simulado. No se atribuyen datos, resultados geográficos ni importes brasileños a RD.

## Alcance entregado

- Nueve fuentes locales auditadas con hashes, cardinalidades, nulos, relaciones y anomalías temporales.
- SQL Server 2022 en Docker, esquema aislado cq, marts por pedido/artículo, 12 consultas completas y reconciliación con Python.
- Pipeline de análisis reproducible, notebook ejecutado y tablero HTML local con ventas, evolución, entregas, clientes y ML.
- Comparación de categorías por unidades, valor en BRL sin flete, precio medio, participación y crecimiento entre meses comparables.
- Logística por estado brasileño y categoría, asociación con reseñas, recompra a 90 días y cohortes con censura explícita.
- Regresión logística y referencia simple con partición temporal, embargo de etiquetas, métricas y decisión de no desplegar.
- Informe ejecutivo con acciones de investigación y limitaciones; pruebas, README y dependencias fijadas.

## Decisiones metodológicas

Ventana principal provisional: compras desde 2017-02-01 hasta antes de 2018-08-01; estado delivered observado. No garantiza cobertura completa. Históricos completos anteriores se conservan separados. Crecimiento por categoría: febrero–julio de ambos años. Claves y granos en docs/11_arquitectura.md; KPIs en docs/02_kpi_dictionary.md.

Prioridad comercial es una hipótesis, no una orden de inversión ni un cálculo de rentabilidad. Umbrales exploratorios visibles y resultados operativos descriptivos; no se controlan todos los factores de confusión.

## Cambios explícitos al plan inicial

SQL Server reemplazó PostgreSQL para aprovechar el entorno del usuario. Tablero HTML interactivo reemplazó Tableau Public: abre offline, exporta agregados y no requiere cuenta ni publicación. Se completó la evaluación de ML sin exigir un resultado artificialmente alto; el modelo no supera requisitos operativos razonables y no se recomienda desplegar. La documentación inicial se conserva en docs/historial/.

## Fuera de alcance

Beneficio y margen sin costos; causalidad; demanda actual dominicana; rutas y tráfico real; inventario óptimo; plataforma en producción; publicación externa en cuentas del usuario. La entrega local puede publicarse después de revisar condiciones de datos y atribución; no se publicó ni se envió a terceros.

## Evidencia de cierre

reports/validation.json, reports/sqlserver_validation.json y reports/browser_validation.json; notebook con celdas ejecutadas; informes y agregados reconciliados. Los defectos conocidos y límites del modelo forman parte de la entrega.
