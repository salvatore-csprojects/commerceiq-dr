# Arquitectura y granos

Fuente de verdad: los nueve CSV originales y sus SHA-256 en reports/data_quality.json. Todos los originales son de Brasil.

| Capa | Grano | Regla |
|---|---|---|
| orders / orders_fact | order_id | Una fila por pedido, cliente persona mediante customer_unique_id |
| items / items_fact | order_id + order_item_id | Un artículo por fila; importes en centavos en Python y DECIMAL en SQL |
| products | product_id | Una categoría original; faltante se conserva como Sin categoria |
| payments | order_id + payment_sequential | Agregar a pedido antes de comparar con artículos+flete |
| reviews_one | order_id | Última respuesta, creación, review_id, SHA256 de título+separador+mensaje UTF16LE, score como desempate final |
| puente pedido-categoría | order_id + category | Elimina peso de múltiples artículos en tasas logísticas y medias de reseña |
| geolocation | Registro original, ZIP repetible | Solo auditoría; no unir ZIP repetido a artículos |

El cliente o vendedor puede tener muchas ubicaciones con mismo prefijo ZIP en geolocation. Usar estado del cliente para análisis geográfico agregado; no inventar rutas ni asignar municipios dominicanos.

Python usa merges con validate y aserciones de grano. SQL Server materializa marts e índices para evitar repetir vistas costosas en cohortes/recompra. El esquema cq contiene solo objetos de este proyecto; los dbo originales se preservan.

`src/pipeline.py` implementa reglas y ML, `src/dashboard.py` construye una página sin dependencias externas, `scripts/build_notebook.py` genera y ejecuta un recorrido analítico. El notebook no reentrena ocultamente: lee resultados del pipeline y presenta su evidencia y límites; la implementación de entrenamiento está enlazada en su introducción.

Reproducción local no requiere SQL Server: Python vuelve a leer fuentes originales. La validación SQL se ejecuta adicionalmente y compara los mismos totales. Cambiar una regla exige actualizar ambos caminos y reconciliarlos.
