import os
import sqlite3
from datetime import datetime
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "inventario_ti.db")
OUT_DIR = os.path.join(BASE_DIR, "data", "exports")
os.makedirs(OUT_DIR, exist_ok=True)

conn = sqlite3.connect(DB_PATH)
df = pd.read_sql_query("SELECT * FROM activos ORDER BY asset_id;", conn)
conn.close()

archivo = os.path.join(OUT_DIR, f"activos_backup_{datetime.now().strftime('%Y%m%d_%H%M')}.csv")
df.to_csv(archivo, index=False, encoding="utf-8-sig")
print(f"Exportación automática completada: {archivo}")
