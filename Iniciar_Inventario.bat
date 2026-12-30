@echo off
title IT Asset Inventory & Ticket Tracker
cd /d "%~dp0"

if not exist "venv\Scripts\activate.bat" (
    echo Creando entorno virtual por primera vez...
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate.bat
)

echo Iniciando interfaz web en el navegador...
streamlit run app.py
