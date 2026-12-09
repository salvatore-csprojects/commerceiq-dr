# CommerceIQ DR

**Analítica de e-commerce y ML con Olist, Brasil. Santo Domingo es un escenario empresarial simulado.**

Proyecto local terminado: pipeline reproducible, SQL Server validado, notebook ejecutado, tablero interactivo, informe ejecutivo y evaluación temporal de un modelo experimental. Repositorio de portafolio en GitHub; sin despliegue productivo.

## La decisión

¿Qué categorías merece priorizar comercialmente la empresa y cuáles requieren revisar sus entregas antes de impulsar ventas? Se comparan unidades, valor, evolución, retrasos y reseñas. Sin costos y márgenes, no se determina rentabilidad.

## Demo en vivo

**[Abrir CommerceIQ DR →](https://salvatore-csprojects.github.io/commerceiq-dr/)**

Demo interactiva accesible desde el navegador, sin instalaciones. Datos históricos de Olist/Brasil; no es un flujo de ventas en tiempo real.

## Tableau Public

**[Ver dashboard en Tableau Public →](https://public.tableau.com/app/profile/salvatore.lara/viz/CommerceIQDR-Categoriasyentregas-OlistBrasil/CommerceIQDRPrioridadcomercial)**

Libro nativo de Tableau con resumen, top 15 categorías por valor, evolución mensual y retrasos de esas categorías. [Descargar el libro empaquetado](dashboards/tableau/CommerceIQ_DR_Tableau.twbx) · [Definiciones y actualización](docs/15_tableau.md). Usa datos históricos agregados; no recibe ventas en tiempo real.

## Abrir los resultados

- **[Tablero interactivo](dashboards/commerceiq.html)**: abrir en navegador; funciona sin internet. Ventas, evolución, entregas, clientes, cohortes y ML. Filtros y descarga CSV.
- **[Informe ejecutivo](reports/informe_ejecutivo.md)**: hallazgos, acciones propuestas y límites.
- **[Notebook ejecutado](notebooks/commerceiq_analysis.ipynb)** y [versión HTML](reports/notebook.html).
- **[SQL completo](sql/10_analytics.sql)**: 12 consultas comentadas, CTE, ventanas, cohortes y reconciliación.
- [Calidad de datos](reports/data_quality.json), [métricas de ML](reports/model_metrics.json), [validaciones](reports/validation.json).

![Vista del tablero](reports/dashboard_desktop.png)

## Hallazgos verificados

Ventana provisional de compras: **febrero de 2017–julio de 2018**, solo pedidos entregados. 89,110 pedidos, 101,825 unidades, **BRL 12,230,652.13** en artículos, sin flete. Retrasos: **6.86%** entre 89,102 pedidos elegibles. Media de reseñas: **4.14/5**.

Belleza/salud y relojes/regalos lideran en valor; cama/mesa/baño lidera en unidades. Las tres tienen razones para revisar operación bajo el criterio exploratorio, por lo que liderazgo comercial no implica recomendación automática de promoción. Deportes/ocio, cool_stuff y utilidades domésticas son candidatas para investigar pilotos, sujetas a costos, capacidad y validación.

Estos resultados usan una ventana restringida. Las prácticas históricas anteriores cubren todo Olist: 110,197 unidades y BRL 13,221,498.11; se conservan en reports/historical_categories.csv y no deben confundirse con los totales de la ventana.

## Arquitectura

CSV originales locales → auditoría de nueve tablas → marts por pedido y artículo → agregados y modelo temporal → notebook, tablero e informe.

En SQL Server: `cq.raw_*` → vistas tipificadas → `cq.orders_fact` y `cq.items_fact` con índices → consultas. El esquema `cq` está separado de tus tablas `dbo` de práctica. Python reproduce independientemente las métricas comerciales y se reconcilia con SQL Server. Pagos y reseñas no se unen directamente al grano de artículos para sumar ventas.

## Reproducir todo el análisis local

Validado en Mac Apple Silicon con Python 3.13. Los nueve CSV originales deben estar en `data/raw/`. No se incluyen ni descargan automáticamente; obtenerlos desde [Olist en Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).

Desde la raíz del proyecto:

```bash
bash scripts/reproduce.sh
```

El comando crea `.venv`, instala versiones fijadas, ejecuta pipeline y notebook y corre los tests. La primera instalación necesita internet. Posteriores ejecuciones mantienen los originales intactos y regeneran resultados derivados. No utiliza claves de Kaggle ni servicios pagos.

Para ejecutar sin reinstalar bibliotecas:

```bash
.venv/bin/python scripts/run_project.py
.venv/bin/python -m unittest discover -s tests -v
```

## Reproducir SQL Server

Docker debe estar activo con el contenedor `sqlserver` y SQL Server 2022. Se usan las credenciales ya presentes dentro del contenedor; no se imprimen ni guardan en archivos del proyecto.

```bash
.venv/bin/python scripts/run_sqlserver.py
```

Carga las nueve fuentes con formato Unicode seguro para Linux, renueva únicamente tablas del esquema propio `cq`, crea marts e índices, ejecuta las 12 consultas y verifica totales contra Python. Tus tablas `dbo` permanecen intactas. En VS Code puedes ejecutar `sql/10_analytics.sql` con CommerceIQ activa. Si el nombre del contenedor es otro, usa `COMMERCEIQ_CONTAINER`.

## ML: evaluación completa, resultado limitado

Regresión logística frente a referencia constante; aprobación como instante de predicción. Entrenamiento feb–dic 2017, validación ene–mar 2018 y prueba abr–jul 2018. Se exige que las etiquetas de train/validación hayan madurado antes del siguiente segmento. Umbral fijado solo en validación.

Test: average precision **0.0718** frente a **0.0410** de referencia; precisión **7.16%**, recall **45.89%**, F1 **0.124**. Las alertas alcanzan **26.26%**, superando el límite hipotético de 20% aplicado en validación. **No se recomienda desplegar**: desempeño insuficiente para una política operativa, población limitada a entregados y disponibilidad de atributos al aprobar asumida. Esto es un resultado válido de evaluación, no un modelo presentado artificialmente como exitoso.

## Contratos, fuentes y cambios de alcance

- [KPIs definitivos](docs/02_kpi_dictionary.md), [charter](docs/01_project_charter.md), [aceptación](docs/03_acceptance_criteria.md), [estado final](docs/00_progreso.md).
- [Modelo de datos](docs/11_arquitectura.md), [model card](docs/12_model_card.md), [fuente y licencia](docs/13_fuente_licencia.md).
- SQL Server reemplaza PostgreSQL para aprovechar el entorno existente. El tablero HTML en GitHub Pages y el dashboard nativo de Tableau Public ofrecen vistas complementarias del análisis; ambos pueden consultarse públicamente.
- Geo y moneda siempre Brasil/BRL. No hay mapas brasileños etiquetados como RD, conversiones a DOP, causalidad demostrada ni beneficios inventados.
- Datos originales, marts con identificadores, archivos temporales y modelo binario están excluidos de Git. Tablero y notebook contienen solo agregados. El modelo puede regenerarse; no cargar binarios joblib de terceros.

## Desarrollo y QA visual opcional

```bash
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m playwright install chromium
.venv/bin/python scripts/qa_dashboard.py
```

Repositorio: [salvatore-csprojects/commerceiq-dr](https://github.com/salvatore-csprojects/commerceiq-dr). Demo en [GitHub Pages](https://salvatore-csprojects.github.io/commerceiq-dr/). También puede abrirse el HTML local sin internet. El modelo no está desplegado como servicio productivo. Se conserva atribución y condiciones de Olist.
