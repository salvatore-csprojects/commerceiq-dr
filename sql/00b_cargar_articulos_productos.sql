-- Preparación técnica: capa de datos originales Olist, Brasil.
-- Fechas, importes y medidas quedan como texto; se tipificarán explícitamente después.
USE CommerceIQ;
GO
SET NOCOUNT ON;
SET XACT_ABORT ON;
IF OBJECT_ID(N'dbo.order_items', N'U') IS NOT NULL
    THROW 50001, 'dbo.order_items ya existe. No se sobrescribe.', 1;
IF OBJECT_ID(N'dbo.products', N'U') IS NOT NULL
    THROW 50001, 'dbo.products ya existe. No se sobrescribe.', 1;

BEGIN TRY
    BEGIN TRANSACTION;
    CREATE TABLE dbo.order_items (
        order_id VARCHAR(100) NOT NULL,
        order_item_id VARCHAR(100) NOT NULL,
        product_id VARCHAR(100) NOT NULL,
        seller_id VARCHAR(100) NULL,
        shipping_limit_date VARCHAR(100) NULL,
        price VARCHAR(100) NULL,
        freight_value VARCHAR(100) NULL,
        PRIMARY KEY (order_id, order_item_id)
    );
    BULK INSERT dbo.order_items
    FROM '/tmp/commerceiq_olist_order_items_dataset.csv'
    WITH (FORMAT = 'CSV', FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '0x0a', KEEPNULLS, TABLOCK);
    IF (SELECT COUNT_BIG(*) FROM dbo.order_items) <> 112650
        THROW 50002, 'Conteo inesperado en order_items; se revierte la carga.', 1;

    CREATE TABLE dbo.products (
        product_id VARCHAR(100) NOT NULL,
        product_category_name VARCHAR(100) NULL,
        product_name_lenght VARCHAR(100) NULL,
        product_description_lenght VARCHAR(100) NULL,
        product_photos_qty VARCHAR(100) NULL,
        product_weight_g VARCHAR(100) NULL,
        product_length_cm VARCHAR(100) NULL,
        product_height_cm VARCHAR(100) NULL,
        product_width_cm VARCHAR(100) NULL,
        PRIMARY KEY (product_id)
    );
    BULK INSERT dbo.products
    FROM '/tmp/commerceiq_olist_products_dataset.csv'
    WITH (FORMAT = 'CSV', FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '0x0a', KEEPNULLS, TABLOCK);
    IF (SELECT COUNT_BIG(*) FROM dbo.products) <> 32951
        THROW 50002, 'Conteo inesperado en products; se revierte la carga.', 1;

    COMMIT TRANSACTION;
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    THROW;
END CATCH;

SELECT 'order_items' AS tabla, COUNT_BIG(*) AS filas FROM dbo.order_items
UNION ALL
SELECT 'products', COUNT_BIG(*) FROM dbo.products;
