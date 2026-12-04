"""Revisión de categorías Olist; solo lectura, biblioteca estándar."""
from pathlib import Path
from collections import Counter
import csv

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"

def leer(nombre):
    with (RAW / nombre).open(newline="", encoding="utf-8-sig") as archivo:
        return list(csv.DictReader(archivo))

productos = leer("olist_products_dataset.csv")
traducciones = leer("product_category_name_translation.csv")
pedidos = leer("olist_orders_dataset.csv")
articulos = leer("olist_order_items_dataset.csv")
categorias = Counter(p["product_category_name"] for p in productos)
por_producto = {p["product_id"]: p["product_category_name"] for p in productos}
traducidas = {t["product_category_name"] for t in traducciones}
entregados = {p["order_id"] for p in pedidos if p["order_status"] == "delivered"}
articulos_entregados = [a for a in articulos if a["order_id"] in entregados]
sin_categoria = [a for a in articulos_entregados if not por_producto[a["product_id"]]]
print("Productos:", len(productos))
print("Categorías:", sum(bool(c) for c in categorias))
print("Productos sin categoría:", categorias[""])
print("Filas de traducción:", len(traducciones))
print("Categorías sin traducción:", sorted(c for c in categorias if c and c not in traducidas))
print("Artículos entregados:", len(articulos_entregados))
print("Artículos entregados sin categoría:", len(sin_categoria))
print("Pedidos entregados con artículos sin categoría:", len({a["order_id"] for a in sin_categoria}))
print("Mayor variedad de productos (no ventas):", categorias.most_common(6))
