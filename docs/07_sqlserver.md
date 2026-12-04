# Entorno SQL Server — 12 de noviembre de 2026

El usuario confirmó SQL Server 2022 en Docker y una conexión funcional desde VS Code. Se creó CommerceIQ y se indicó seleccionarla como base activa. Motor elegido para continuar: SQL Server/T-SQL, sustituyendo PostgreSQL en el plan; SQLite queda como práctica provisional anterior, sin mantener cargas paralelas.

Contenedor observado: sqlserver, imagen mcr.microsoft.com/mssql/server:2022-latest, puerto publicado en 127.0.0.1:1433. No se consultaron credenciales. La conexión desde VS Code fue comprobada por el usuario; no se ha certificado aún la carga.

## Carga inicial

Archivo: sql/00_cargar_pedidos_sqlserver.sql. Copia de trabajo dentro del contenedor: /tmp/commerceiq_olist_orders.csv. El CSV original en data/raw queda intacto. /tmp es temporal y podría desaparecer al recrear el contenedor.

La carga crea dbo.orders con una fila por pedido y fechas como texto, pendientes de tipificación. Usa transacción, clave primaria y control de 99441 filas; ante error revierte. Se detiene si la tabla ya existe para evitar duplicados. Ejecutar el archivo completo en VS Code. Requiere permiso de carga masiva para el usuario conectado.

## Reproducción de la copia

Desde Terminal, con Docker activo:

```bash
docker cp "/Users/salvatorelara/Desktop/data-projects/commerceiq-starter/data/raw/olist_orders_dataset.csv" sqlserver:/tmp/commerceiq_olist_orders.csv
```

Si cambia la ubicación del proyecto, adaptar la ruta local. El archivo dentro del contenedor contiene únicamente pedidos de Olist (Brasil).

## Próximo paso

Confirmar en VS Code CommerceIQ y pedidos_cargados = 99441. Solo entonces completar la práctica 01: el usuario escribe el conteo de pedidos por estado. No confundir preparar el archivo de carga con cargar o verificar la tabla en SQL Server.

## Incidencia de carga: CODEPAGE

El usuario recibió Msg 16202 al compilar el bloque de carga: CODEPAGE no está admitido en su instancia Linux. Se retiró la opción del script. Comprobación local del CSV de pedidos: exclusivamente ASCII, sin BOM y con 99,442 saltos LF (cabecera más datos). En este archivo retirar CODEPAGE no afecta caracteres acentuados porque no contiene bytes fuera de ASCII; no generalizar este tratamiento a otros CSV sin comprobarlos.

El mensaje de éxito inicial correspondía al bloque USE, no a la importación. Pendiente: volver a ejecutar el archivo completo y confirmar el conteo en SQL Server. No se ha verificado aún la ejecución corregida contra el servidor.

## Avance — 13 de noviembre de 2026

El usuario informó carga correcta de pedidos y confirmó 96478 entregados con su consulta. Su salida parcial por estado no permite aún reconciliar el total completo; no marcar esa comprobación como concluida.

Se prepara sql/00b_cargar_articulos_productos.sql: importa dbo.order_items (112650 filas) y dbo.products (32951 filas) en una transacción; se detiene si alguna tabla ya existe. Claves: (order_id, order_item_id) y product_id. Fechas, medidas e importes quedan como texto en esta capa inicial; no sumar importes sin tipificación posterior. Ambos CSV fueron verificados como ASCII. Carga y conteos de servidor pendientes de confirmación del usuario.

Las copias del contenedor se ubican en /tmp/commerceiq_olist_order_items_dataset.csv y /tmp/commerceiq_olist_products_dataset.csv. Los originales permanecen intactos en data/raw.
