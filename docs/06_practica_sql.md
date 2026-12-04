# Práctica SQL 1 — pedidos por estado

12 de noviembre de 2026. Etapa: comprensión de datos, antes de comparar categorías.

## Acuerdo de aprendizaje

El usuario escribe SQL, análisis en notebooks y Python analítico, interpreta resultados y participa en ML. Codex mantiene documentación, entorno y automatizaciones; aporta pistas y revisa los intentos antes de resolver ejercicios completos.

## Decisión de entorno

SQLite local, incluido con Python, para este primer ejercicio sin instalaciones nuevas. Es una base de práctica, no el almacén definitivo. El plan mantiene PostgreSQL para la fase de carga/modelado; se evaluará su configuración de forma separada. Se practica SQL estándar transferible, aunque existen diferencias de tipos, fechas y funciones entre motores.

La base derivada `data/processed/commerceiq_practica.sqlite` contiene solo `orders`, importada del CSV original. Conserva columnas como texto y convierte campos vacíos en NULL. No constituye una auditoría completa ni un modelo analítico final. Los datos derivados están excluidos de Git por las reglas existentes.

## Propósito del ejercicio

Contar pedidos por estado para entender la población de análisis. No calcula todavía ventas por categoría ni recomienda prioridades. La consulta de pedidos entregados será un paso posterior.

Archivo de trabajo: `sql/01_pedidos_por_estado.sql`.

Resultado solicitado: una fila por estado, con columnas `order_status` y `total_pedidos`, ordenadas por conteo descendente. El usuario escribe la consulta.

Ejecución desde la raíz del proyecto:

```bash
python3 scripts/ejecutar_sql.py sql/01_pedidos_por_estado.sql
```

El ejecutor abre la base en modo de solo lectura y limita la salida a 100 filas. Funciona sin paquetes adicionales. Para reproducir la preparación en una copia nueva: `python3 scripts/preparar_practica_sql.py`. No sobrescribe una base existente.

## Comprobación esperada

La suma de conteos debe reconciliarse con 99,441 pedidos. Interpretar qué significa cada estado y por qué contar todo el universo no equivale a contar ventas entregadas. Datos de Brasil; contexto dominicano ficticio.
