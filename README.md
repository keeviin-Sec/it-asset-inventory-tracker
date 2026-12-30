Instalación y uso por sistema operativo
Requisitos previos
Python 3.10 o superior instalado (en Windows, asegúrate de marcar la casilla "Add Python to PATH" durante la instalación).

Windows 10 / 11
Abre la carpeta del proyecto.

Haz doble clic sobre Iniciar_Inventario.bat.

La primera vez creará automáticamente el entorno virtual e instalará las dependencias de requirements.txt.

Se abrirá el navegador automáticamente en http://localhost:8501.

Linux (Arch, Ubuntu, Debian, etc.)
Abre una terminal dentro de la carpeta del proyecto:

Bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
Inicia la aplicación:

Bash
streamlit run app.py
Si el navegador no se abre solo, entra a http://localhost:8501.

macOS
Abre Terminal dentro de la carpeta del proyecto:

Bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
Inicia la aplicación:

Bash
streamlit run app.py
Entra a http://localhost:8501 en Safari o Chrome.

Datos de demostración: En el primer arranque, si data/inventario_ti.db no existe, src/db.py crea las tablas y carga automáticamente 6 activos y 3 tickets de ejemplo para explorar la aplicación de inmediato.


Mini manual de uso:

Exportación de lista de activos (CSV / Excel)
Los archivos exportados usan codificación utf-8-sig, por lo que puedes abrirlos directamente con doble clic en Microsoft Excel, LibreOffice Calc o Google Sheets sin que se dañen los acentos ni la letra ñ.

1. Exportación manual (desde la interfaz web)
Ideal para descargar reportes puntuales o entregar un corte rápido a tu jefe o a un usuario.

Abre la aplicación y en el menú lateral selecciona -Inventario de Activos-

Asegúrate de estar en la pestaña  -Listado-

(Opcional) Usa la barra de búsqueda o el selector de Estatus (ej. Disponible o Asignado) para filtrar solo los equipos que necesitas exportar.

Debajo de la tabla, haz clic en el botón  -Exportar inventario a CSV -

Tu navegador descargará un archivo con el formato inventario_activos_YYYYMMDD.csv.

2. Exportación automática (respaldos programados)
Ideal para generar copias de seguridad periódicas del inventario sin intervención humana mediante el script src/exportar_activos.py.

Ejecución rápida de prueba
Con el entorno virtual activo, corre:

Bash
python3 src/exportar_activos.py
El respaldo se guardará automáticamente en data/exports/activos_backup_YYYYMMDD_HHMM.csv.

Programarlo en Windows (Programador de tareas)
Abre el menú Inicio y busca Programador de tareas (Task Scheduler).

Haz clic en Crear tarea básica… y ponle un nombre (ej. Backup Inventario TI).

Elige la frecuencia deseada (ej. Semanalmente, todos los viernes a las 18:00).

En Acción, selecciona Iniciar un programa:

Programa o script: C:\ruta\a\it-asset-inventory-tracker\venv\Scripts\python.exe

Agregar argumentos: src\exportar_activos.py

Iniciar en: C:\ruta\a\it-asset-inventory-tracker

Finaliza y prueba haciendo clic derecho sobre la tarea → Ejecutar.

Programarlo en Linux o macOS (cron)
Abre el editor de tareas programadas:

Bash
crontab -e
Agrega la siguiente línea al final para exportar todos los viernes a las 6:00 PM (sustituye la ruta por la de tu equipo):

Bash
0 18 * * 5 /ruta/a/it-asset-inventory-tracker/venv/bin/python /ruta/a/it-asset-inventory-tracker/src/exportar_activos.py
Guarda y sal del editor. Verifica que quedó registrado con crontab -l.
