import os
from datetime import datetime
import pandas as pd
import streamlit as st

from src import db

# Inicializar base de datos y datos demo en el primer arranque
db.init_db()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RESP_DIR = os.path.join(BASE_DIR, "responsivas")
os.makedirs(RESP_DIR, exist_ok=True)

st.set_page_config(
    page_title="IT Asset & Ticket Tracker",
    page_icon="💻",
    layout="wide",
)

st.sidebar.title("🛠️ IT Support Hub")
st.sidebar.caption("Control de Activos y Mesa de Ayuda")
menu = st.sidebar.radio(
    "Navegación",
    ["📊 Dashboard", "💻 Inventario de Activos", "🎫 Tickets (5 Bloques)", "📄 Responsivas"],
)

# ==============================================================================
# 1. DASHBOARD
# ==============================================================================
if menu == "📊 Dashboard":
    st.title("📊 Resumen Operativo de Soporte TI")

    activos = db.obtener_activos()
    tickets = db.obtener_tickets()

    total_activos = len(activos)
    disponibles = sum(1 for a in activos if a["estatus"] == "Disponible")
    asignados = sum(1 for a in activos if a["estatus"] == "Asignado")
    mantenimiento = sum(1 for a in activos if a["estatus"] == "En Mantenimiento")

    tickets_abiertos = sum(1 for t in tickets if t["estatus"] != "Cerrado")
    tickets_criticos = sum(
        1 for t in tickets if t["estatus"] != "Cerrado" and t["prioridad"] in ("Alta", "Crítica")
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Activos Totales", total_activos)
    c2.metric("Equipos Disponibles", disponibles)
    c3.metric("Tickets Abiertos", tickets_abiertos)
    c4.metric("Prioridad Alta/Crítica", tickets_criticos)

    st.divider()

    col_izq, col_der = st.columns(2)
    with col_izq:
        st.subheader("Activos por Estatus")
        if activos:
            df_act = pd.DataFrame(activos)
            st.bar_chart(df_act["estatus"].value_counts())
        else:
            st.info("Sin activos registrados.")

    with col_der:
        st.subheader("Tickets por Categoría")
        if tickets:
            df_tck = pd.DataFrame(tickets)
            st.bar_chart(df_tck["categoria"].value_counts())
        else:
            st.info("Sin tickets registrados.")

    st.subheader("Últimos Tickets Registrados")
    if tickets:
        df_t = pd.DataFrame(tickets)[
            ["folio", "titulo", "usuario_reporta", "prioridad", "estatus", "fecha_apertura"]
        ]
        st.dataframe(df_t, use_container_width=True, hide_index=True)

# ==============================================================================
# 2. INVENTARIO DE ACTIVOS
# ==============================================================================
elif menu == "💻 Inventario de Activos":
    st.title("💻 Control de Activos (Asset Management)")

    tab_lista, tab_alta, tab_editar = st.tabs(
        ["📋 Listado", "➕ Alta de Equipo", "✏️ Actualizar / Baja"]
    )

    with tab_lista:
        col_f1, col_f2 = st.columns([2, 1])
        busqueda = col_f1.text_input("Buscar por Asset ID, modelo, serie o usuario")
        filtro_est = col_f2.selectbox(
            "Estatus", ["Todos", "Disponible", "Asignado", "En Mantenimiento", "Baja"]
        )

        activos = db.obtener_activos(filtro_estatus=filtro_est, busqueda=busqueda)
        if activos:
            df_act = pd.DataFrame(activos)[
                [
                    "asset_id",
                    "tipo",
                    "marca_modelo",
                    "numero_serie",
                    "ip_address",
                    "usuario_asignado",
                    "departamento",
                    "estatus",
                ]
            ]
            st.dataframe(df_act, use_container_width=True, hide_index=True)
            csv_bytes = df_act.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                label="📥 Exportar inventario a CSV (Excel)",
                data=csv_bytes,
                file_name=f"inventario_activos_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
            )
        else:
            st.warning("No se encontraron activos con ese criterio.")

    with tab_alta:
        with st.form("form_alta_activo", clear_on_submit=True):
            c1, c2 = st.columns(2)
            asset_id = c1.text_input("Asset ID *", placeholder="Ej. TI-LAP-007")
            tipo = c2.selectbox(
                "Tipo *", ["Laptop", "Desktop", "Impresora", "Smartphone", "Monitor", "Red / Switch", "Otro"]
            )
            marca_modelo = c1.text_input("Marca y Modelo *", placeholder="Ej. Dell Latitude 5440")
            numero_serie = c2.text_input("Número de Serie *", placeholder="Ej. SN-DL5440-07")
            mac_address = c1.text_input("Dirección MAC", placeholder="00:1A:2B:3C:4D:07")
            ip_address = c2.text_input("Dirección IP", placeholder="192.168.10.50")
            usuario_asignado = c1.text_input("Usuario Asignado")
            departamento = c2.text_input("Departamento")
            estatus = st.selectbox("Estatus", ["Disponible", "Asignado", "En Mantenimiento", "Baja"])
            notas = st.text_area("Notas / Especificaciones")

            enviado = st.form_submit_button("Guardar Activo")
            if enviado:
                if not asset_id.strip() or not marca_modelo.strip() or not numero_serie.strip():
                    st.error("Los campos marcados con * son obligatorios.")
                else:
                    ok, msg = db.crear_activo(
                        {
                            "asset_id": asset_id,
                            "tipo": tipo,
                            "marca_modelo": marca_modelo,
                            "numero_serie": numero_serie,
                            "mac_address": mac_address,
                            "ip_address": ip_address,
                            "usuario_asignado": usuario_asignado,
                            "departamento": departamento,
                            "estatus": estatus,
                            "notas": notas,
                        }
                    )
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)

    with tab_editar:
        activos_all = db.obtener_activos()
        if not activos_all:
            st.info("No hay activos para editar.")
        else:
            opciones = {a["asset_id"]: a for a in activos_all}
            sel_id = st.selectbox("Selecciona un activo", list(opciones.keys()))
            act = opciones[sel_id]

            with st.form("form_editar_activo"):
                c1, c2 = st.columns(2)
                n_usuario = c1.text_input("Usuario Asignado", value=act["usuario_asignado"] or "")
                n_depto = c2.text_input("Departamento", value=act["departamento"] or "")
                n_ip = c1.text_input("Dirección IP", value=act["ip_address"] or "")
                est_lista = ["Disponible", "Asignado", "En Mantenimiento", "Baja"]
                n_est = c2.selectbox(
                    "Estatus",
                    est_lista,
                    index=est_lista.index(act["estatus"]) if act["estatus"] in est_lista else 0,
                )
                n_notas = st.text_area("Notas", value=act["notas"] or "")

                col_b1, col_b2 = st.columns(2)
                guardar = col_b1.form_submit_button("Actualizar Activo")
                if guardar:
                    db.actualizar_activo(sel_id, n_usuario, n_depto, n_ip, n_est, n_notas)
                    st.success(f"Activo {sel_id} actualizado.")
                    st.rerun()

            with st.expander("Zona de peligro: Eliminar activo"):
                st.warning("Esta acción elimina permanentemente el registro de la base de datos.")
                if st.button(f"Eliminar {sel_id}", type="primary"):
                    db.eliminar_activo(sel_id)
                    st.success(f"Activo {sel_id} eliminado.")
                    st.rerun()

# ==============================================================================
# 3. TICKETS (5 BLOQUES INDISPENSABLES)
# ==============================================================================
elif menu == "🎫 Tickets (5 Bloques)":
    st.title("🎫 Gestión de Tickets (Metodología 5 Bloques)")

    tab_lista, tab_nuevo, tab_gestion = st.tabs(
        ["📋 Tickets", "➕ Nuevo Ticket", "🛠️ Atender / Cerrar"]
    )

    with tab_lista:
        filtro_t = st.selectbox("Filtrar por estatus", ["Todos", "Abierto", "En Proceso", "En Espera", "Cerrado"])
        tickets = db.obtener_tickets(filtro_estatus=filtro_t)
        if tickets:
            df_t = pd.DataFrame(tickets)[
                [
                    "folio",
                    "titulo",
                    "categoria",
                    "asset_id",
                    "usuario_reporta",
                    "prioridad",
                    "estatus",
                    "tipo_resolucion",
                    "fecha_apertura",
                ]
            ]
            st.dataframe(df_t, use_container_width=True, hide_index=True)
        else:
            st.info("No hay tickets con ese estatus.")

    with tab_nuevo:
        activos_ids = ["Ninguno"] + [a["asset_id"] for a in db.obtener_activos()]
        with st.form("form_nuevo_ticket", clear_on_submit=True):
            st.subheader("Bloque 1: Datos del Usuario y Contexto de Impacto")
            c1, c2, c3 = st.columns(3)
            usuario_reporta = c1.text_input("Usuario que reporta *")
            departamento = c2.text_input("Departamento")
            contacto = c3.text_input("Extensión / Contacto")
            c4, c5, c6 = st.columns(3)
            asset_id = c4.selectbox("Activo afectado (Asset ID)", activos_ids)
            urgencia = c5.selectbox("Urgencia", ["Baja", "Media", "Alta"])
            impacto = c6.selectbox("Impacto", ["Bajo", "Medio", "Alto"])

            st.subheader("Bloque 2: Clasificación y Descripción del Incidente")
            categoria = st.selectbox(
                "Categoría",
                ["Redes", "Hardware / Impresoras", "Software / Correo", "Accesos / Cuentas", "Sistema Operativo", "Otro"],
            )
            titulo = st.text_input("Título breve del incidente *")
            descripcion = st.text_area("Descripción detallada y síntomas *")

            st.subheader("Bloque 3: Diagnóstico Inicial (opcional)")
            diagnostico_pruebas = st.text_area("Pruebas / comandos ejecutados")
            causa_raiz = st.text_input("Causa raíz preliminar")

            enviado = st.form_submit_button("Registrar Ticket")
            if enviado:
                if not usuario_reporta.strip() or not titulo.strip() or not descripcion.strip():
                    st.error("Completa usuario, título y descripción.")
                else:
                    ok, msg = db.crear_ticket(
                        {
                            "usuario_reporta": usuario_reporta,
                            "departamento": departamento,
                            "contacto": contacto,
                            "asset_id": asset_id,
                            "urgencia": urgencia,
                            "impacto": impacto,
                            "categoria": categoria,
                            "titulo": titulo,
                            "descripcion": descripcion,
                            "diagnostico_pruebas": diagnostico_pruebas,
                            "causa_raiz": causa_raiz,
                        }
                    )
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)

    with tab_gestion:
        tickets_all = db.obtener_tickets()
        if not tickets_all:
            st.info("No hay tickets para atender.")
        else:
            t_map = {f"{t['folio']} — {t['titulo']}": t for t in tickets_all}
            sel_label = st.selectbox("Selecciona un ticket", list(t_map.keys()))
            t = t_map[sel_label]

            st.caption(
                f"Usuario: **{t['usuario_reporta']}** | Activo: **{t['asset_id'] or 'N/A'}** | "
                f"Prioridad: **{t['prioridad']}** | Apertura: **{t['fecha_apertura']}**"
            )
            st.info(f"**Descripción:** {t['descripcion']}")

            with st.form("form_actualizar_ticket"):
                st.subheader("Bloque 3: Diagnóstico y Troubleshooting")
                diag = st.text_area("Pruebas ejecutadas", value=t["diagnostico_pruebas"] or "")
                causa = st.text_input("Causa raíz", value=t["causa_raiz"] or "")

                st.subheader("Bloque 4: Solución Aplicada")
                sol = st.text_area("Detalle técnico de la solución", value=t["solucion_aplicada"] or "")
                rep = st.text_input("Repuestos / insumos usados", value=t["repuestos_usados"] or "")
                validado = st.checkbox("Validado por el usuario", value=bool(t["validado_usuario"]))

                st.subheader("Bloque 5: Cierre y Seguimiento")
                c1, c2 = st.columns(2)
                tipos_res = ["", "Definitiva", "Workaround (Temporal)"]
                tipo_res = c1.selectbox(
                    "Tipo de resolución",
                    tipos_res,
                    index=tipos_res.index(t["tipo_resolucion"]) if t["tipo_resolucion"] in tipos_res else 0,
                )
                est_list = ["Abierto", "En Proceso", "En Espera", "Cerrado"]
                nuevo_est = c2.selectbox(
                    "Estatus del ticket",
                    est_list,
                    index=est_list.index(t["estatus"]) if t["estatus"] in est_list else 0,
                )
                kdb = st.checkbox("Agregar a Base de Conocimiento (KDB)", value=bool(t["agregar_kdb"]))

                if st.form_submit_button("Guardar Cambios"):
                    db.actualizar_ticket(
                        t["folio"], diag, causa, sol, rep, validado, tipo_res, nuevo_est, kdb
                    )
                    st.success(f"Ticket {t['folio']} actualizado.")
                    st.rerun()

# ==============================================================================
# 4. GENERADOR DE RESPONSIVAS
# ==============================================================================
elif menu == "📄 Responsivas":
    st.title("📄 Generador de Responsivas de Entrega")

    activos = db.obtener_activos()
    if not activos:
        st.info("Registra al menos un activo en el inventario.")
    else:
        a_map = {f"{a['asset_id']} — {a['marca_modelo']} ({a['usuario_asignado'] or 'Sin asignar'})": a for a in activos}
        sel = st.selectbox("Selecciona el activo", list(a_map.keys()))
        act = a_map[sel]

        c1, c2 = st.columns(2)
        nombre_recibe = c1.text_input("Nombre de quien recibe", value=act["usuario_asignado"] or "")
        depto_recibe = c2.text_input("Departamento", value=act["departamento"] or "")
        entrega_por = st.text_input("Entregado por (Soporte TI)", value="Kevin Hernández Guadarrama")
        accesorios = st.text_input("Accesorios incluidos", value="Cargador original, mochila")

        fecha_hoy = datetime.now().strftime("%Y-%m-%d")
        contenido_md = f"""# Carta Responsiva de Entrega de Equipo de TI

**Fecha:** {fecha_hoy}  
**Entregado por:** {entrega_por}  
**Recibido por:** {nombre_recibe or "________________"}  
**Departamento:** {depto_recibe or "________________"}  

---

## Datos del Activo Asignado

| Campo | Detalle |
| --- | --- |
| **Asset ID** | {act["asset_id"]} |
| **Tipo** | {act["tipo"]} |
| **Marca / Modelo** | {act["marca_modelo"]} |
| **Número de Serie** | {act["numero_serie"]} |
| **MAC Address** | {act["mac_address"] or "N/A"} |
| **IP Asignada** | {act["ip_address"] or "DHCP"} |
| **Accesorios** | {accesorios} |
| **Notas** | {act["notas"] or "Sin observaciones"} |

---

## Términos de Resguardo

El colaborador declara recibir el equipo descrito en óptimas condiciones de operación y se compromete a darle un uso estrictamente laboral, resguardar su integridad física y reportar de inmediato cualquier falla, daño o extravío al área de Soporte TI.

---

**Firma de Entrega (TI):** ________________________  
**Firma de Conformidad (Usuario):** ________________________
"""
        st.subheader("Vista previa")
        st.markdown(contenido_md)

        nombre_archivo = f"responsiva_{act['asset_id']}_{fecha_hoy}.md"
        col_g1, col_g2 = st.columns(2)
        if col_g1.button("Guardar en carpeta responsivas/"):
            ruta = os.path.join(RESP_DIR, nombre_archivo)
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(contenido_md)
            st.success(f"Guardada en `{ruta}`")

        col_g2.download_button(
            label="Descargar responsiva (.md)",
            data=contenido_md,
            file_name=nombre_archivo,
            mime="text/markdown",
        )
