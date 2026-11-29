# Compilar Plant Tickets para Windows

## Requisitos

- Windows 10/11
- Python compatible con las dependencias del proyecto
- Inno Setup 6 o 7, únicamente si se desea crear el instalador

## Preparar el entorno

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-build.txt
```

## Probar antes de compilar

Ejecuta `python app.py` y prueba la selección de Excel, la validación y la generación del PDF. Para la interfaz web, ejecuta `python -m streamlit run web_app.py`.

## Crear el ejecutable

```powershell
python -m PyInstaller --clean PlantTickets.spec
```

El ejecutable se encontrará en `dist\PlantTickets.exe`.

## Crear un instalador

Instala Inno Setup y abre/compila `PlantTickets.iss`. El instalador se generará en la carpeta `installer`.

## Importante

La distribución pública de este proyecto no incorpora el antiguo sistema de activación de licencias. No añadas claves privadas, archivos `.lic`, bases de datos privadas, instaladores ni PDF generados al repositorio público.
