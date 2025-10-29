import sqlite3
import json

conn = sqlite3.connect("mi_proyecto.db")
conn.row_factory = sqlite3.Row

print("\nContenido de la tabla tareas:\n")
for row in conn.execute("SELECT * FROM tareas"):
    print(dict(row))

conn.close()
