"""Importa pedidos a una base SQLite nueva sin modificar el CSV original."""
from pathlib import Path
import csv
import os
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
ORIGEN = ROOT / "data/raw/olist_orders_dataset.csv"
DESTINO = ROOT / "data/processed/commerceiq_practica.sqlite"

def main():
    if DESTINO.exists():
        raise SystemExit("La base ya existe. Se conserva sin cambios.")
    temporal = DESTINO.with_suffix(".sqlite.tmp")
    if temporal.exists():
        raise SystemExit("Existe una preparación temporal pendiente; revísala antes de continuar.")
    with ORIGEN.open(newline="", encoding="utf-8-sig") as archivo:
        lector = csv.reader(archivo)
        columnas = next(lector)
        # Los nombres proceden de la cabecera; se escapan como identificadores SQL.
        campos = ", ".join('"' + c.replace('"', '""') + '" TEXT' for c in columnas)
        with sqlite3.connect(temporal) as conexion:
            conexion.execute(f"CREATE TABLE orders ({campos})")
            conexion.executemany(
                "INSERT INTO orders VALUES (" + ",".join("?" for _ in columnas) + ")",
                (tuple(None if x == "" else x for x in fila) for fila in lector),
            )
            total, unicos = conexion.execute("SELECT COUNT(*), COUNT(DISTINCT order_id) FROM orders").fetchone()
            if total != unicos or total == 0:
                raise RuntimeError("No se cumple la unicidad esperada de pedidos")
    os.rename(temporal, DESTINO)
    print(f"Base de práctica preparada: {total} pedidos. CSV original intacto.")

if __name__ == "__main__":
    main()
