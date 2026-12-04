-- Preparación técnica: importar pedidos Olist (Brasil) a SQL Server.
-- Ejecutar este archivo completo desde la conexión local de VS Code.
-- Requiere copia previa del CSV en /tmp/commerceiq_olist_orders.csv del contenedor.
USE CommerceIQ;
GO
SET NOCOUNT ON;
SET XACT_ABORT ON;

IF OBJECT_ID(N'dbo.orders', N'U') IS NOT NULL
    THROW 50001, 'dbo.orders ya existe. Se conserva; no se repetirá la carga.', 1;

BEGIN TRY
    BEGIN TRANSACTION;
    -- Capa inicial: fechas como texto; no es aún el modelo analítico final.
    CREATE TABLE dbo.orders (
        order_id VARCHAR(32) NOT NULL PRIMARY KEY,
        customer_id VARCHAR(32) NOT NULL,
        order_status VARCHAR(30) NOT NULL,
        order_purchase_timestamp VARCHAR(40) NULL,
        order_approved_at VARCHAR(40) NULL,
        order_delivered_carrier_date VARCHAR(40) NULL,
        order_delivered_customer_date VARCHAR(40) NULL,
        order_estimated_delivery_date VARCHAR(40) NULL
    );

    -- CSV verificado como ASCII; no requiere CODEPAGE (incompatible aquí en Linux).
    BULK INSERT dbo.orders
    FROM '/tmp/commerceiq_olist_orders.csv'
    WITH (
        FORMAT = 'CSV',
        FIRSTROW = 2,
        FIELDTERMINATOR = ',',
        ROWTERMINATOR = '0x0a',
        KEEPNULLS,
        TABLOCK
    );

    IF (SELECT COUNT_BIG(*) FROM dbo.orders) <> 99441
        THROW 50002, 'El conteo no coincide con las 99441 filas originales.', 1;

    COMMIT TRANSACTION;
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    THROW;
END CATCH;

SELECT DB_NAME() AS base_actual, COUNT_BIG(*) AS pedidos_cargados
FROM dbo.orders;
