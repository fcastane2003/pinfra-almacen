#!/usr/bin/env python3
import sqlite3
from pathlib import Path

db_path = Path("instance/almacen_pinfra.db")
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("SELECT numero, estado FROM ordenes_compra WHERE numero = ?", ("OC-926",))
result = cur.fetchall()
print(result)
conn.close()
