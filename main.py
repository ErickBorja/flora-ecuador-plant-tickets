from pathlib import Path

from validate_data import validate_file
from pdf_tickets import generate_pdf


# ============================================================
# PLANT TICKETS - FLUJO COMPLETO
# ============================================================

DATA_FILE = Path(
    "data/BASE_ETIQUETAS.xlsx"
)

SHEET_NAME = "formato"

OUTPUT_FILE = Path(
    "output/ETIQUETAS_A4.pdf"
)


def main():

    print()
    print("=" * 70)
    print("PLANT TICKETS")
    print("VALIDACIÓN + GENERACIÓN DE ETIQUETAS")
    print("=" * 70)

    # ========================================================
    # PASO 1 - VALIDAR
    # ========================================================

    validation = validate_file(
        file_path=DATA_FILE,
        sheet_name=SHEET_NAME,
        verbose=True,
    )

    # ========================================================
    # PASO 2 - DETENER SI EXISTEN ERRORES CRÍTICOS
    # ========================================================

    if not validation["ok"]:

        print()
        print(
            "🚫 El proceso se detuvo."
        )

        print(
            "Corrige los errores indicados "
            "y vuelve a ejecutar."
        )

        return 1

    # ========================================================
    # PASO 3 - OBTENER DATAFRAME VALIDADO
    # ========================================================

    df = validation["data"]

    # ========================================================
    # PASO 4 - GENERAR PDF
    # ========================================================

    print()
    print("=" * 70)
    print("GENERANDO ETIQUETAS")
    print("=" * 70)

    generate_pdf(
        df,
        output_file=OUTPUT_FILE,
    )

    # ========================================================
    # PASO 5 - FINAL
    # ========================================================

    print()
    print("=" * 70)
    print("PROCESO COMPLETADO")
    print("=" * 70)

    print(
        f"PDF generado en:\n"
        f"{OUTPUT_FILE}"
    )

    print()
    print(
        "Las advertencias de validación no impidieron "
        "la generación."
    )

    print("=" * 70)

    return 0


if __name__ == "__main__":
    raise SystemExit(
        main()
    )