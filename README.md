# Flora del Ecuador â€” Plant Tickets

AplicaciÃ³n para validar registros botÃ¡nicos desde Excel y generar etiquetas PDF para colecciones de herbario.

La versiÃ³n pÃºblica combina una interfaz web con Streamlit y una aplicaciÃ³n de escritorio para Windows basada en Tkinter. No se incluye la base de datos privada de ninguna colecciÃ³n.

## AplicaciÃ³n web
**URL pÃºblica:** aÃ±ade aquÃ­ la URL de Streamlit Community Cloud.

## Funcionalidades
- Carga de archivos Excel `.xlsx` y `.xlsm`.
- SelecciÃ³n de hoja de cÃ¡lculo.
- ValidaciÃ³n de columnas y registros.
- VisualizaciÃ³n de errores, advertencias y vista previa.
- GeneraciÃ³n y descarga de etiquetas PDF.
- AplicaciÃ³n de escritorio para Windows con Tkinter.
- Pruebas automatizadas con datos sintÃ©ticos.

El generador PDF produce cuatro etiquetas por hoja A4 horizontal; cada etiqueta estÃ¡ diseÃ±ada para medir aproximadamente 12 Ã— 9,3 cm. Comprueba las dimensiones con una impresiÃ³n de prueba antes de usar las etiquetas en una colecciÃ³n oficial.

## Capturas de pantalla
AÃ±ade capturas propias y sin datos sensibles en `docs/images/`, por ejemplo:
- `app-home.png`
- `validation-results.png`
- `pdf-preview.png`

No publiques bases reales de colecciones ni PDF con informaciÃ³n restringida.

## TecnologÃ­as
Python, Streamlit, pandas, openpyxl, ReportLab, pytest y Tkinter.

## InstalaciÃ³n en Windows
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Ejecutar la web localmente
```powershell
python -m streamlit run web_app.py
```

### Ejecutar la aplicaciÃ³n de escritorio
```powershell
python app.py
```

### Ejecutar pruebas
```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m pip check
```

### Compilar ejecutable de Windows
```powershell
python -m pip install -r requirements-build.txt
python -m PyInstaller --clean PlantTickets.spec
```
El ejecutable se genera en `dist/PlantTickets.exe`. Para crear un instalador, instala Inno Setup y compila `PlantTickets.iss`.

## Despliegue en Streamlit Community Cloud
1. Selecciona el repositorio de GitHub.
2. Usa la rama `main`.
3. Configura `web_app.py` como archivo principal.
4. Confirma que `requirements.txt` estÃ¡ en la raÃ­z.
5. Tras cada actualizaciÃ³n, revisa el despliegue y prueba carga de Excel, validaciÃ³n, generaciÃ³n y descarga de PDF.

## Datos y privacidad
En ejecuciÃ³n local, los archivos se procesan en el equipo donde se ejecuta la aplicaciÃ³n. En una aplicaciÃ³n alojada, los archivos cargados se procesan en el entorno del servicio de alojamiento.
- No publiques datos personales, claves, tokens, archivos de licencia, bases privadas ni PDF generados con informaciÃ³n restringida.
- Usa datos sintÃ©ticos o anonimizados para capturas, pruebas y demostraciones.
- AsegÃºrate de contar con autorizaciÃ³n para procesar los datos y revisa las condiciones del servicio de alojamiento.

## Control de calidad
- Revisa los errores y advertencias de la validaciÃ³n.
- Comprueba una muestra del PDF antes de imprimir un lote.
- Imprime al 100 % de escala, sin ajustar a pÃ¡gina, y verifica las dimensiones.
- La herramienta no sustituye la revisiÃ³n taxonÃ³mica ni las polÃ­ticas de la colecciÃ³n.

## Contribuir
Consulta [CONTRIBUTING.md](CONTRIBUTING.md). Para errores o propuestas, utiliza las plantillas de Issues.

## Licencia
Licencia MIT; consulta [`LICENSE`](LICENSE).

## Estado
VersiÃ³n inicial pÃºblica en desarrollo. La versiÃ³n web pasÃ³ una prueba manual de carga, validaciÃ³n y generaciÃ³n/descarga de PDF. Se recomienda ampliar las pruebas automatizadas antes de utilizarla en flujos institucionales crÃ­ticos.

