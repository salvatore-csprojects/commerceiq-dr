# CommerceIQ DR — progreso del proyecto

Última actualización: 16 de noviembre de 2026.

## Decisión que apoyamos

¿Qué categorías debería priorizar la empresa, considerando sus ventas, su evolución y la experiencia de entrega al cliente?

Datos: Olist, Brasil. Santo Domingo: escenario empresarial simulado. No se evalúa rentabilidad sin costos y márgenes.

## Ahora

**En curso: evolución mensual, tras revisar fechas y cobertura.**

16 de noviembre de 2026: usuario confirmó 99441 fechas válidas y compartió cobertura mensual. Ventana provisional de análisis: febrero de 2017 a julio de 2018; extremos excluidos por precaución, no por garantía de completitud del resto. Ver docs/10_cobertura_temporal.md. Rankings previos usan todo el período.

Siguiente acción: obtener unidades y valor por mes para el negocio; después desglosar por categoría. El usuario recibe consultas completas con explicación.

## Etapas

- [x] Definir la decisión principal y registrarla en el charter.
- [x] Obtener los nueve CSV y registrar inventario y huellas.
- [x] Revisar inicialmente claves y categorías; documentar faltantes.
- [x] Preparar SQLite local de práctica con pedidos.
- [x] Escribir el conteo por estado y comprobar el filtro de entregados (96,478).
- [ ] Reconciliar el resultado completo por estado con el total cargado.
- [x] Confirmar SQL Server en Docker y conexión desde VS Code; base CommerceIQ creada por el usuario.
- [x] Cargar pedidos en SQL Server (éxito informado por el usuario); filtro entregado verificado.
- [x] Cargar y verificar artículos y productos; practicar JOIN y reconciliar unidades.
- [x] Obtener unidades entregadas por categoría y reconciliar el total.
- [ ] Completar Git y documentación del entorno definitivo.
- [ ] Completar auditoría de datos: fechas, nulos, duplicados, relaciones y cobertura.
- [ ] Revisar y cerrar definiciones de KPIs según la calidad observada.
- [x] Calcular unidades y valor de artículos entregados por categoría; reconciliar totales.
- [ ] Completar participación y evolución por categoría.
- [ ] Analizar retrasos y calificaciones por categoría.
- [ ] Desarrollar notebook de exploración y visualización.
- [ ] Formular recomendaciones y comunicar resultados en tablero e informe.
- [ ] Evaluar ampliación de ML con separación temporal y control de fuga de información.
- [ ] Preparar publicación reproducible del portafolio.

## Forma de trabajo

El usuario escribe SQL, Python analítico y notebooks e interpreta resultados con acompañamiento. Codex mantiene preparación repetitiva, documentación y comprobaciones auxiliares. Un paso se marca completo cuando existe evidencia y se ha revisado su significado, no solo por crear un archivo. Actualizar esta lista con cada hito; no usar porcentajes artificiales.

## Documentos de referencia

- [Charter](01_project_charter.md)
- [KPIs provisionales](02_kpi_dictionary.md)
- [Criterios de aceptación](03_acceptance_criteria.md)
- [Inventario de datos](04_data_inventory.json)
- [Revisión de categorías](05_revision_categorias.md)
- [Práctica SQL](06_practica_sql.md)
