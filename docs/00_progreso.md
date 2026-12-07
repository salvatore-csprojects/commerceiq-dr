# CommerceIQ DR — proyecto local terminado

Actualización: 3 de diciembre de 2026.

## Abrir primero

1. dashboards/commerceiq.html — tablero interactivo, sin instalación.
2. reports/informe_ejecutivo.md — hallazgos y decisiones que pueden apoyarse.
3. notebooks/commerceiq_analysis.ipynb — recorrido ejecutado; versión HTML en reports/notebook.html.
4. sql/10_analytics.sql — 12 consultas completas para estudiar en VS Code.

## Progreso

- [x] Problema, charter y KPIs.
- [x] Nueve fuentes originales, inventario y calidad.
- [x] SQL Server, tipos, marts e índices en esquema cq; dbo original preservado.
- [x] Unidades, valor, promedio, participación y evolución comparable.
- [x] Retrasos, reseñas y estados de Brasil.
- [x] Recompra y cohortes con censura.
- [x] Modelo experimental y referencia, validación temporal y análisis de errores.
- [x] Notebook ejecutado, tablero interactivo e informe ejecutivo.
- [x] Pruebas, capturas y reproducción con versiones fijadas.
- [x] Integración de la entrega local y documentación final.

Repositorio de portafolio: https://github.com/salvatore-csprojects/commerceiq-dr . Demo interactiva en GitHub Pages: https://salvatore-csprojects.github.io/commerceiq-dr/ . No se utiliza Tableau Public ni se despliega el modelo como servicio productivo. El modelo se entrega evaluado pero no recomendado para producción. Evidencia y límites en reports/validation.json y model_metrics.json.

## Aprendizaje posterior

El usuario prefirió recibir soluciones completas y comprenderlas. Se mantienen sus ejercicios originales y documentación histórica. Se puede estudiar el notebook por secciones y contrastarlo con SQL sin volver a organizar carpetas.

Datos reales: Brasil/BRL. Santo Domingo: solo escenario simulado. No se calculó rentabilidad.

## Demo web — 7 de diciembre de 2026

Publicación estática desde main/docs en GitHub Pages. El pipeline genera docs/index.html y dashboards/commerceiq.html con el mismo contenido. No se publican CSV originales ni credenciales.
