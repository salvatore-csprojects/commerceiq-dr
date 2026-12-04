# Revisión del catálogo y categorías

Fecha: 12 de noviembre de 2026. Fuente: CSV locales originales de Olist, Brasil. Contexto de CommerceIQ DR: simulado.

## Propósito

Comprobar si el catálogo permite comparar categorías para apoyar la decisión de prioridad comercial y operativa. Esta revisión no determina qué categorías conviene priorizar.

## Resultados verificados

| Comprobación | Resultado |
|---|---:|
| Productos distintos | 32,951 |
| Categorías no vacías | 73 |
| Productos sin categoría | 610 (1.85% del catálogo) |
| Filas del archivo de traducción | 71 |
| Categorías sin traducción inglesa | 2 |
| Artículos de pedidos entregados | 110,197 |
| Artículos entregados sin categoría | 1,537 (1.39%) |
| Pedidos entregados con al menos un artículo sin categoría | 1,392 |

Las categorías sin traducción son `pc_gamer` y `portateis_cozinha_e_preparadores_de_alimentos`. Su categoría original sí existe; no confundir traducción ausente con categoría ausente.

Las seis categorías con más productos en el catálogo son: `cama_mesa_banho` (3,029), `esporte_lazer` (2,867), `moveis_decoracao` (2,657), `beleza_saude` (2,444), `utilidades_domesticas` (2,335) y `automotivo` (1,900). Esto cuenta productos distintos, no unidades vendidas ni valor de ventas.

## Decisiones de tratamiento

- Conservar categorías originales en portugués como identificadores. Las traducciones son etiquetas de presentación.
- Mantener productos sin categoría en un grupo explícito «Sin categoría» en resultados agregados; conservar el valor vacío en los CSV originales.
- Mantener las dos categorías sin traducción usando su nombre original, sin descartarlas mediante una unión con traducciones.
- No imputar categorías a partir del nombre: el archivo de productos no proporciona nombres comerciales descriptivos.
- No excluir silenciosamente los artículos sin categoría: incluirlos en la reconciliación de unidades y valor total y explicar su cobertura.
- Los 1,392 pedidos con artículos sin categoría pueden contener también artículos clasificados; no son grupos necesariamente excluyentes.

## Estado y siguiente paso

Definición del problema y primera revisión de categorías completadas. Aún faltan auditoría completa de calidad, revisión temporal y análisis de desempeño.

Siguiente paso: definir una tabla de comparación por categoría con unidades entregadas, valor de artículos en BRL y participación. Después incorporar evolución y entregas. No seleccionar ganadores ni establecer puntuaciones antes de revisar evidencia.

## Reproducibilidad

Ejecutar desde cualquier ubicación: `python3 /ruta/al/proyecto/scripts/revisar_categorias.py`. El script solo lee los CSV y muestra conteos; no modifica originales ni requiere paquetes externos.
