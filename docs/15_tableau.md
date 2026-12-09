# Tableau Public — dashboard publicado

Actualizado: 8 de diciembre de 2026.

[Ver dashboard público](https://public.tableau.com/app/profile/salvatore.lara/viz/CommerceIQDR-Categoriasyentregas-OlistBrasil/CommerceIQDRPrioridadcomercial).

## Entregable

`dashboards/tableau/CommerceIQ_DR_Tableau.twbx` es la copia descargada de la publicación real. Contiene cuatro hojas, un dashboard y el extracto de datos. El CSV público también se conserva en `dashboards/tableau/Data/commerceiq_public.csv`: 93 registros agregados (74 categorías, 18 meses y un resumen), sin identificadores personales ni reseñas individuales.

El dashboard se construyó y publicó desde Tableau Public web después de observar cierres inesperados en la aplicación de escritorio. La publicación web se comprobó visualmente; no se afirma que el fallo de escritorio esté resuelto.

## Decisión y vistas

Apoya la comparación de categorías para investigar prioridades comerciales y revisar entregas antes de promover ventas. El volumen y el valor no bastan para recomendar inversión: faltan costos, márgenes y capacidad operativa.

- Resumen: 89,110 pedidos; 101,825 unidades; BRL 12,230,652.13 en artículos entregados, sin flete; retrasos 6.86%; reseñas 4.14/5.
- Top 15 categorías ordenadas por valor de artículos.
- Evolución mensual del valor, febrero de 2017–julio de 2018.
- Retrasos en las mismas 15 categorías seleccionadas por valor; no son las 15 con más retrasos. Esta vista permite desplazamiento vertical.

## Definiciones y granularidad

Las vistas por categoría filtran registros de categorías; la evolución filtra registros mensuales. Los indicadores globales usan solo el registro de resumen: sumar los tres tipos duplicaría valores. Retraso significa entrega posterior a la fecha estimada, entre pedidos entregados con fechas elegibles; el total global elegible es 89,102. Las medias globales de reseñas no se obtienen promediando medias de categorías.

Los datos son Olist de Brasil, en BRL. Santo Domingo es únicamente el escenario empresarial simulado; los resultados no representan RD. Valor de artículos no equivale a utilidad.

## Flujo de trabajo y actualización

1. Ejecutar el pipeline del repositorio y revisar `reports/kpis.json`, `reports/categories.csv` y `reports/monthly.csv`.
2. Preparar agregados públicos por categoría, mes y resumen, manteniendo su tipo de registro y sin datos personales.
3. Conectar el CSV en Tableau Public; filtrar el tipo de registro en cada hoja y crear las cuatro vistas descritas.
4. Montar el dashboard, conservar las notas de procedencia y validar cifras contra los reportes.
5. Publicar en Tableau Public, comprobar la vista pública y descargar el TWBX para versionarlo junto con su CSV.

La publicación es una instantánea histórica; no tiene actualización automática. Regenerar el análisis en Python no actualiza por sí solo Tableau: requiere renovar la fuente, validar y volver a publicar. El script experimental que generaba XML se archivó en `work/` y no forma parte de los entregables.

## Validación y límites

Se verificaron la publicación y su renderizado, las cuatro vistas, el orden comercial y los indicadores frente a los reportes del proyecto. Se revisó la estructura del TWBX descargado: cuatro hojas y un dashboard. No se realizó QA independiente del diseño móvil. El dashboard no despliega el modelo ML ni implica que ese modelo esté aprobado para producción.

Fuente: Olist / Kaggle. Se conserva la atribución y licencia CC BY-NC-SA 4.0; ver `docs/13_fuente_licencia.md`.
