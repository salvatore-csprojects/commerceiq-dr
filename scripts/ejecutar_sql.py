"""Ejecuta una consulta SQL sobre la base de práctica, en modo de solo lectura."""
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
if len(sys.argv) != 2:
    raise SystemExit("Uso: python3 scripts/ejecutar_sql.py sql/01_pedidos_por_estado.sql")
archivo = Path(sys.argv[1])
if not archivo.is_absolute():
    archivo = ROOT / archivo
consulta = archivo.read_text(encoding="utf-8")
if not any(line.strip() and not line.lstrip().startswith("--") for line in consulta.splitlines()):
    raise SystemExit("El archivo aún no contiene una consulta. Escribe tu SQL y guárdalo.")
db = ROOT / "data" / "processed" / "commerceiq_practica.sqlite"
if not db.exists():
    raise SystemExit("No se encuentra la base de práctica.")
try:
    with sqlite3.connect(db.as_uri() + "?mode=ro", uri=True) as conexion:
        cursor = conexion.execute(consulta)
        if cursor.description:
            print(" | ".join(col[0] for col in cursor.description))
            filas = cursor.fetchmany(101)
            for fila in filas[:100]:
                print(" | ".join("NULL" if x is None else str(x) for x in fila))
            if len(filas) > 100:
                print("Vista limitada a 100 filas.")
except sqlite3.Error as error:
    raise SystemExit(f"Revisa tu SQL: {error}")
