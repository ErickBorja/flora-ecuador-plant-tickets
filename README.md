# Flora del Ecuador — Plant Tickets

Aplicación para validar registros botánicos desde Excel y generar etiquetas en PDF para colecciones de herbario.

La versión pública incluye una interfaz web con Streamlit y conserva la aplicación de escritorio en Tkinter. El generador PDF existente produce cuatro etiquetas por hoja A4 horizontal; cada etiqueta está diseñada para medir aproximadamente 12 × 9,3 cm.

## Funcionalidades

- Carga de archivos Excel (`.xlsx` y `.xlsm`) desde la interfaz web.
- Selección de hoja de cálculo.
- Validación de columnas y registros.
- Visualización de errores, advertencias y una vista previa.
- Generación y descarga de etiquetas PDF.
- Aplicación de escritorio para Windows (Tkinter).

## Requisitos

- Python 3.11 o posterior compatible con las dependencias.
- Para la interfaz web: Streamlit, pandas, openpyxl y ReportLab.
- Para compilar la aplicación de escritorio: PyInstaller y, opcionalmente, Inno Setup para el instalador.

## Instalación en Windows

Abre PowerShell en la carpeta del proyecto y ejecuta:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Ejecutar la interfaz web

```powershell
python -m streamlit run web_app.py
```

Streamlit mostrará una dirección local en la terminal; ábrela en el navegador.

### Ejecutar la aplicación de escritorio

```powershell
python app.py
```

La aplicación de escritorio necesita un entorno gráfico de Windows.

### Ejecutar las pruebas

Instala las dependencias de desarrollo y ejecuta la prueba con datos sintéticos:

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest
```

Las pruebas no necesitan la base de datos privada de un herbario.

### Compilar el ejecutable de Windows

```powershell
python -m pip install -r requirements-build.txt
python -m PyInstaller --clean PlantTickets.spec
```

El ejecutable se crea en `dist/PlantTickets.exe`. Para crear un instalador, instala Inno Setup y compila `PlantTickets.iss`.

## Datos y privacidad

No se incluye la base de datos de colecciones. La aplicación web procesa el archivo que el usuario carga y genera el PDF para su descarga. En la ejecución local, el procesamiento ocurre en el equipo donde se ejecuta la aplicación.

Si despliegas Streamlit en un servidor, los archivos cargados se procesarán en ese servidor. No publiques información sensible ni datos de colecciones sin autorización y revisa las obligaciones de privacidad antes de desplegar.

Los Excel locales, archivos de licencia, claves privadas, ejecutables y PDF generados están excluidos del repositorio mediante `.gitignore`.

## Licencia

Este proyecto se distribuye bajo la licencia MIT. Consulta el archivo `LICENSE`.

## Estado del proyecto

Versión inicial de desarrollo. Antes de usarlo para una colección oficial, revisa las etiquetas generadas y confirma su formato físico mediante una impresión de prueba.
