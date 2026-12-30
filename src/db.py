import os
import sqlite3
from datetime import datetime

# Ruta absoluta multiplataforma (funciona igual en Linux, macOS y Windows)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "inventario_ti.db")


def get_connection():
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # Tabla 1: Inventario de Activos de TI (Asset Management)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS activos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            asset_id TEXT UNIQUE NOT NULL,
            tipo TEXT NOT NULL,
            marca_modelo TEXT NOT NULL,
            numero_serie TEXT UNIQUE NOT NULL,
            mac_address TEXT,
            ip_address TEXT,
            usuario_asignado TEXT,
            departamento TEXT,
            estatus TEXT NOT NULL DEFAULT 'Disponible',
            notas TEXT,
            fecha_actualizacion TEXT NOT NULL
        );
    """)

    # Tabla 2: Tickets de Soporte con los 5 bloques indispensables
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            folio TEXT UNIQUE NOT NULL,
            -- Bloque 1: Datos del Usuario y Contexto de Impacto
            usuario_reporta TEXT NOT NULL,
            departamento TEXT,
            contacto TEXT,
            asset_id TEXT,
            urgencia TEXT NOT NULL,
            impacto TEXT NOT NULL,
            prioridad TEXT NOT NULL,
            -- Bloque 2: Clasificacion y Descripcion del Incidente
            categoria TEXT NOT NULL,
            titulo TEXT NOT NULL,
            descripcion TEXT NOT NULL,
            -- Bloque 3: Diagnostico y Troubleshooting
            diagnostico_pruebas TEXT,
            causa_raiz TEXT,
            -- Bloque 4: Solucion Aplicada y Acciones Realizadas
            solucion_aplicada TEXT,
            repuestos_usados TEXT,
            validado_usuario INTEGER NOT NULL DEFAULT 0,
            -- Bloque 5: Cierre y Seguimiento
            tipo_resolucion TEXT,
            estatus TEXT NOT NULL DEFAULT 'Abierto',
            fecha_apertura TEXT NOT NULL,
            fecha_cierre TEXT,
            agregar_kdb INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (asset_id) REFERENCES activos(asset_id) ON DELETE SET NULL
        );
    """)

    conn.commit()
    seed_demo_data(conn)
    conn.close()


def seed_demo_data(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM activos;")
    if cur.fetchone()[0] > 0:
        return

    ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    activos_demo = [
        ("TI-LAP-001", "Laptop", "Dell Latitude 5430", "SN-DL5430-01", "00:1A:2B:3C:4D:01", "192.168.10.21", "Ana Morales", "Finanzas", "Asignado", "Windows 11 Pro, 16GB RAM", ahora),
        ("TI-LAP-002", "Laptop", "Lenovo ThinkPad T14", "SN-LN-T14-02", "00:1A:2B:3C:4D:02", "192.168.10.22", "Carlos Ruiz", "Operaciones", "Asignado", "Windows 11 Pro, SSD 512GB", ahora),
        ("TI-LAP-003", "Laptop", "HP ProBook 450 G9", "SN-HP450-03", "00:1A:2B:3C:4D:03", "", "", "Almacen TI", "Disponible", "Lista para entrega, imagen corporativa cargada", ahora),
        ("TI-PC-004", "Desktop", "Dell OptiPlex 7010", "SN-DL7010-04", "00:1A:2B:3C:4D:04", "192.168.10.45", "", "Sistemas", "En Mantenimiento", "Pendiente cambio de pasta termica y limpieza", ahora),
        ("TI-IMP-005", "Impresora", "HP LaserJet Pro M404dn", "SN-HP404-05", "00:1A:2B:3C:4D:05", "192.168.10.200", "Uso Compartido", "Piso 2", "Asignado", "IP estatica configurada", ahora),
        ("TI-CEL-006", "Smartphone", "Samsung Galaxy A54", "SN-SG-A54-06", "00:1A:2B:3C:4D:06", "", "Laura Gomez", "Ventas", "Asignado", "MDM activo y correo corporativo configurado", ahora),
    ]

    cur.executemany("""
        INSERT INTO activos (
            asset_id, tipo, marca_modelo, numero_serie, mac_address,
            ip_address, usuario_asignado, departamento, estatus, notas, fecha_actualizacion
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, activos_demo)

    tickets_demo = [
        (
            "TCK-2026-001", "Ana Morales", "Finanzas", "Ext. 104", "TI-LAP-001",
            "Alta", "Medio", "Alta",
            "Redes", "Sin acceso a internet ni carpetas compartidas",
            "Al encender el equipo muestra triangulo amarillo y no abre sistema ERP.",
            "ipconfig /all arrojo APIPA 169.254.45.12. Ping al gateway sin respuesta.",
            "Concesion DHCP caida por cable de red flojo en roseta.",
            "Se reconecto patch cord y se ejecuto ipconfig /release, /renew y /flushdns.",
            "Ninguno", 1,
            "Definitiva", "Cerrado", "2026-12-28 09:15:00", "2026-12-28 09:42:00", 0
        ),
        (
            "TCK-2026-002", "Carlos Ruiz", "Operaciones", "Ext. 210", "TI-IMP-005",
            "Media", "Alto", "Alta",
            "Hardware / Impresoras", "Impresora de Piso 2 no imprime trabajos pendientes",
            "Varios usuarios mandan documentos y se quedan en cola sin salir.",
            "Ping a 192.168.10.200 exitoso. Servicio Spooler con archivo corrupto en PRINTERS.",
            "Trabajo PDF corrupto bloqueando cola de impresion.",
            "Pendiente reiniciar Spooler y purgar C:\\Windows\\System32\\spool\\PRINTERS.",
            "Ninguno", 0,
            "", "En Proceso", "2026-12-29 10:05:00", "", 0
        ),
        (
            "TCK-2026-003", "Laura Gomez", "Ventas", "Ext. 305", "TI-CEL-006",
            "Baja", "Bajo", "Baja",
            "Software / Correo", "Configurar firma y sincronizacion de Outlook en smartphone",
            "Cambio de equipo reciente, requiere sincronizar correo corporativo.",
            "Verificacion de credenciales M365 y politicas de acceso.",
            "Requerimiento de configuracion estandar.",
            "", "Ninguno", 0,
            "", "Abierto", "2026-12-29 13:20:00", "", 0
        ),
    ]

    cur.executemany("""
        INSERT INTO tickets (
            folio, usuario_reporta, departamento, contacto, asset_id,
            urgencia, impacto, prioridad, categoria, titulo, descripcion,
            diagnostico_pruebas, causa_raiz, solucion_aplicada, repuestos_usados,
            validado_usuario, tipo_resolucion, estatus, fecha_apertura, fecha_cierre, agregar_kdb
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, tickets_demo)

    conn.commit()


# ==============================================================================
# CRUD: ACTIVOS
# ==============================================================================

def obtener_activos(filtro_estatus=None, busqueda=None):
    conn = get_connection()
    query = "SELECT * FROM activos WHERE 1=1"
    params = []
    if filtro_estatus and filtro_estatus != "Todos":
        query += " AND estatus = ?"
        params.append(filtro_estatus)
    if busqueda:
        query += " AND (asset_id LIKE ? OR marca_modelo LIKE ? OR usuario_asignado LIKE ? OR numero_serie LIKE ?)"
        like = f"%{busqueda}%"
        params.extend([like, like, like, like])
    query += " ORDER BY id DESC;"
    rows = [dict(r) for r in conn.execute(query, params).fetchall()]
    conn.close()
    return rows


def crear_activo(data):
    conn = get_connection()
    ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        conn.execute("""
            INSERT INTO activos (
                asset_id, tipo, marca_modelo, numero_serie, mac_address,
                ip_address, usuario_asignado, departamento, estatus, notas, fecha_actualizacion
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """, (
            data["asset_id"].strip(),
            data["tipo"],
            data["marca_modelo"].strip(),
            data["numero_serie"].strip(),
            data.get("mac_address", "").strip(),
            data.get("ip_address", "").strip(),
            data.get("usuario_asignado", "").strip(),
            data.get("departamento", "").strip(),
            data["estatus"],
            data.get("notas", "").strip(),
            ahora,
        ))
        conn.commit()
        return True, f"Activo {data['asset_id']} registrado correctamente."
    except sqlite3.IntegrityError as e:
        return False, f"Error: Asset ID o numero de serie duplicado ({e})."
    finally:
        conn.close()


def actualizar_activo(asset_id, usuario_asignado, departamento, ip_address, estatus, notas):
    conn = get_connection()
    ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute("""
        UPDATE activos
        SET usuario_asignado = ?, departamento = ?, ip_address = ?,
            estatus = ?, notas = ?, fecha_actualizacion = ?
        WHERE asset_id = ?;
    """, (usuario_asignado.strip(), departamento.strip(), ip_address.strip(), estatus, notas.strip(), ahora, asset_id))
    conn.commit()
    conn.close()


def eliminar_activo(asset_id):
    conn = get_connection()
    conn.execute("DELETE FROM activos WHERE asset_id = ?;", (asset_id,))
    conn.commit()
    conn.close()


# ==============================================================================
# CRUD: TICKETS (5 BLOQUES)
# ==============================================================================

def calcular_prioridad(urgencia, impacto):
    matriz = {
        ("Alta", "Alto"): "Crítica",
        ("Alta", "Medio"): "Alta",
        ("Alta", "Bajo"): "Media",
        ("Media", "Alto"): "Alta",
        ("Media", "Medio"): "Media",
        ("Media", "Bajo"): "Baja",
        ("Baja", "Alto"): "Media",
        ("Baja", "Medio"): "Baja",
        ("Baja", "Bajo"): "Baja",
    }
    return matriz.get((urgencia, impacto), "Media")


def generar_folio():
    conn = get_connection()
    year = datetime.now().year
    count = conn.execute("SELECT COUNT(*) FROM tickets;").fetchone()[0] + 1
    conn.close()
    return f"TCK-{year}-{count:03d}"


def obtener_tickets(filtro_estatus=None):
    conn = get_connection()
    query = "SELECT * FROM tickets WHERE 1=1"
    params = []
    if filtro_estatus and filtro_estatus != "Todos":
        query += " AND estatus = ?"
        params.append(filtro_estatus)
    query += " ORDER BY id DESC;"
    rows = [dict(r) for r in conn.execute(query, params).fetchall()]
    conn.close()
    return rows


def crear_ticket(data):
    conn = get_connection()
    folio = generar_folio()
    prioridad = calcular_prioridad(data["urgencia"], data["impacto"])
    ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    asset_val = data["asset_id"] if data.get("asset_id") not in ("", "Ninguno", None) else None
    fecha_cierre = ahora if data.get("estatus") == "Cerrado" else ""

    try:
        conn.execute("""
            INSERT INTO tickets (
                folio, usuario_reporta, departamento, contacto, asset_id,
                urgencia, impacto, prioridad, categoria, titulo, descripcion,
                diagnostico_pruebas, causa_raiz, solucion_aplicada, repuestos_usados,
                validado_usuario, tipo_resolucion, estatus, fecha_apertura, fecha_cierre, agregar_kdb
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """, (
            folio,
            data["usuario_reporta"].strip(),
            data.get("departamento", "").strip(),
            data.get("contacto", "").strip(),
            asset_val,
            data["urgencia"],
            data["impacto"],
            prioridad,
            data["categoria"],
            data["titulo"].strip(),
            data["descripcion"].strip(),
            data.get("diagnostico_pruebas", "").strip(),
            data.get("causa_raiz", "").strip(),
            data.get("solucion_aplicada", "").strip(),
            data.get("repuestos_usados", "").strip(),
            1 if data.get("validado_usuario") else 0,
            data.get("tipo_resolucion", ""),
            data.get("estatus", "Abierto"),
            ahora,
            fecha_cierre,
            1 if data.get("agregar_kdb") else 0,
        ))
        conn.commit()
        return True, f"Ticket {folio} creado con prioridad {prioridad}."
    except sqlite3.Error as e:
        return False, f"Error al crear ticket: {e}"
    finally:
        conn.close()


def actualizar_ticket(folio, diagnostico_pruebas, causa_raiz, solucion_aplicada,
                      repuestos_usados, validado_usuario, tipo_resolucion, estatus, agregar_kdb):
    conn = get_connection()
    fecha_cierre = datetime.now().strftime("%Y-%m-%d %H:%M:%S") if estatus == "Cerrado" else ""
    conn.execute("""
        UPDATE tickets
        SET diagnostico_pruebas = ?, causa_raiz = ?, solucion_aplicada = ?,
            repuestos_usados = ?, validado_usuario = ?, tipo_resolucion = ?,
            estatus = ?, fecha_cierre = ?, agregar_kdb = ?
        WHERE folio = ?;
    """, (
        diagnostico_pruebas.strip(),
        causa_raiz.strip(),
        solucion_aplicada.strip(),
        repuestos_usados.strip(),
        1 if validado_usuario else 0,
        tipo_resolucion,
        estatus,
        fecha_cierre,
        1 if agregar_kdb else 0,
        folio,
    ))
    conn.commit()
    conn.close()
