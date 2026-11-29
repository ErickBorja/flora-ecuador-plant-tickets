# Guía para contribuir

Gracias por tu interés en Flora del Ecuador — Plant Tickets.

## Entorno de desarrollo
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m pip check
```

## Flujo sugerido
1. Abre un Issue para discutir cambios importantes.
2. Crea una rama desde `main`.
3. Realiza un cambio pequeño y enfocado.
4. Añade o actualiza pruebas cuando cambie el comportamiento.
5. Ejecuta las pruebas localmente.
6. Revisa el diff para asegurarte de no incluir datos privados, archivos generados o secretos.
7. Abre un Pull Request explicando el problema, el cambio y las pruebas realizadas.

## Criterios de calidad
- Mantén mensajes y errores claros para usuarios hispanohablantes.
- No cambies silenciosamente los nombres o el significado de campos botánicos.
- No afirmes que el programa confirma identidades taxonómicas si solo valida estructura o consistencia.
- Si cambias el PDF, revisa visualmente y físicamente las dimensiones de las etiquetas.

## Privacidad
No adjuntes bases reales de herbario, datos personales ni credenciales en Issues o Pull Requests. Usa datos sintéticos o anonimizados.
