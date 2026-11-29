from pathlib import Path

import pandas as pd


# ============================================================
# VALIDACIÓN DE DATOS - PLANT TICKETS
# ============================================================

DEFAULT_FILE = Path("data/BASE_ETIQUETAS.xlsx")
DEFAULT_SHEET = "formato"


# Campos que deben existir en la base.
EXPECTED_COLUMNS = [
    "codigoMuseo",
    "prefijo",
    "numeroCampo",
    "sufijo",
    "clase",
    "orden",
    "familia",
    "genero",
    "obsTaxonomica",
    "fechaDeterminacion",
    "fechaInicioColeccion",
    "fechaFinColeccion",
    "notas",
    "notasCampo",
    "colectorPrincipal",
    "coColectores",
    "identificador",
    "herbarioIdentificador",
    "muestraFisica",
    "tipoEspecimen",
    "proyecto",
    "habitatQCA",
    "estatusTipologico",
    "permisoColeccion",
    "permisoMovilizacion",
    "pais",
    "provincia",
    "canton",
    "parroquia",
    "nombreLocalidad",
    "localidadVerbatim",
    "tieneCoordenadas",
    "latitud",
    "longitud",
    "datum",
    "altMax",
    "altMin",
    "areaProtegida",
    "medida",
    "fuenteCoordenadas",
    "utmn",
    "utme",
    "zona",
    "habito",
    "habitatInformacionEcologica",
    "lapi",
    "herbarios",
]

# ============================================================
# CAMPOS TAXONÓMICOS OPCIONALES
# ============================================================
#
# Estas columnas pueden existir o no en la base.
# Si existen, se utilizarán; si no existen, no son un error.
# También pueden contener valores vacíos.
# ============================================================

OPTIONAL_COLUMNS = [
    "especie",
    "variedad",
    "subespecie",
    "autor",
]



# Campos que sí son indispensables para producir una etiqueta.
# Los taxones especie/variedad/subespecie NO están aquí porque
# pueden estar legítimamente vacíos.
REQUIRED_FIELDS = [
    "codigoMuseo",
    "prefijo",
    "numeroCampo",
    "sufijo",
    "familia",
    "genero",
    "fechaInicioColeccion",
    "colectorPrincipal",
    "pais",
    "provincia",
    "canton",
    "notas"
]


def clean(value):
    if value is None:
        return ""

    try:
        if pd.isna(value):
            return ""
    except Exception:
        pass

    text = str(value).strip()

    if text.lower() == "nan":
        return ""

    return text


def build_field_id(row):
    parts = [
        clean(row.get("codigoMuseo")),
        clean(row.get("prefijo")),
        clean(row.get("numeroCampo")),
        clean(row.get("sufijo")),
    ]

    return "-".join(
        part for part in parts if part
    )


def validate_file(
    file_path=DEFAULT_FILE,
    sheet_name=DEFAULT_SHEET,
    verbose=True,
):
    """
    Valida la base y devuelve:

        {
            "ok": True/False,
            "errors": [...],
            "warnings": [...],
            "data": dataframe,
        }

    ERRORES:
        problemas que impiden generar etiquetas.

    ADVERTENCIAS:
        problemas que pueden ser legítimos y no impiden
        generar las etiquetas.
    """

    errors = []
    warnings = []

    file_path = Path(file_path)

    # ========================================================
    # ARCHIVO
    # ========================================================

    if not file_path.exists():
        errors.append(
            f"No existe el archivo: {file_path}"
        )

        return {
            "ok": False,
            "errors": errors,
            "warnings": warnings,
            "data": None,
        }

    # ========================================================
    # LECTURA
    # ========================================================

    try:
        df = pd.read_excel(
            file_path,
            sheet_name=sheet_name,
        )

    except Exception as exc:
        errors.append(
            f"No se pudo leer el Excel: {exc}"
        )

        return {
            "ok": False,
            "errors": errors,
            "warnings": warnings,
            "data": None,
        }

    # ========================================================
    # 1. ESTRUCTURA
    # ========================================================

    missing_columns = [
        column
        for column in EXPECTED_COLUMNS
        if column not in df.columns
    ]

    unexpected_columns = [
        column
        for column in df.columns
        if column not in EXPECTED_COLUMNS
        and column not in OPTIONAL_COLUMNS
    ]

    if missing_columns:
        errors.append(
            "Faltan columnas obligatorias de la estructura: "
            + ", ".join(missing_columns)
        )

    if unexpected_columns:
        warnings.append(
            "Se encontraron columnas adicionales: "
            + ", ".join(unexpected_columns)
        )

    # Si faltan columnas, no podemos continuar con las
    # comprobaciones dependientes de ellas.
    if missing_columns:
        return {
            "ok": False,
            "errors": errors,
            "warnings": warnings,
            "data": df,
        }

    # ========================================================
    # 2. REGISTROS
    # ========================================================

    if len(df) == 0:
        errors.append(
            "La hoja no contiene registros."
        )

    # ========================================================
    # 3. CAMPOS OBLIGATORIOS VACÍOS
    # ========================================================

    for field in REQUIRED_FIELDS:

        empty_mask = (
            df[field]
            .isna()
            | (
                df[field]
                .astype(str)
                .str.strip()
                .str.lower()
                .isin(["", "nan", "none"])
            )
        )

        count = int(empty_mask.sum())

        if count > 0:
            rows = (
                df.index[empty_mask]
                + 2
            ).tolist()

            errors.append(
                f"El campo '{field}' está vacío "
                f"en {count} registro(s). "
                f"Filas Excel: {rows}"
            )

    # ========================================================
    # 4. IDENTIFICADOR DE COLECTA
    # ========================================================

    field_ids = df.apply(
        build_field_id,
        axis=1,
    )

    empty_ids = field_ids.eq("")

    if empty_ids.any():

        rows = (
            df.index[empty_ids]
            + 2
        ).tolist()

        errors.append(
            "Existen registros sin identificador "
            f"de colección. Filas Excel: {rows}"
        )

    # ========================================================
    # 5. NUMERO DE CAMPO
    # ========================================================
    #
    # IMPORTANTE:
    # 4079a ES VÁLIDO.
    #
    # No exigimos que numeroCampo sea únicamente numérico.
    # Puede contener letras, por ejemplo:
    #
    #     4079a
    #
    # La validación aquí solo comprueba que no esté vacío.
    # ========================================================

    # No se genera error por duplicados.
    # Una misma planta puede necesitar dos etiquetas.

    duplicate_mask = field_ids.duplicated(
        keep=False
    )

    if duplicate_mask.any():

        duplicated_ids = (
            field_ids[duplicate_mask]
            .value_counts()
            .to_dict()
        )

        formatted = ", ".join(
            f"{identifier}: {count}"
            for identifier, count
            in duplicated_ids.items()
        )

        warnings.append(
            "Identificadores de colección repetidos. "
            "Se conservarán porque pueden representar "
            "múltiples etiquetas para una misma planta: "
            + formatted
        )

    # ========================================================
    # 6. FECHAS
    # ========================================================

    date_fields = [
        "fechaDeterminacion",
        "fechaInicioColeccion",
        "fechaFinColeccion",
    ]

    for field in date_fields:

        parsed = pd.to_datetime(
            df[field],
            errors="coerce",
        )

        original_nonempty = ~(
            df[field].isna()
        )

        invalid = (
            original_nonempty
            & parsed.isna()
        )

        if invalid.any():

            rows = (
                df.index[invalid]
                + 2
            ).tolist()

            errors.append(
                f"Fechas inválidas en '{field}'. "
                f"Filas Excel: {rows}"
            )

    # ========================================================
    # 7. RANGO DE FECHAS
    # ========================================================

    start_dates = pd.to_datetime(
        df["fechaInicioColeccion"],
        errors="coerce",
    )

    end_dates = pd.to_datetime(
        df["fechaFinColeccion"],
        errors="coerce",
    )

    invalid_date_order = (
        start_dates.notna()
        & end_dates.notna()
        & (end_dates < start_dates)
    )

    if invalid_date_order.any():

        rows = (
            df.index[invalid_date_order]
            + 2
        ).tolist()

        errors.append(
            "fechaFinColeccion es anterior a "
            "fechaInicioColeccion en las filas: "
            f"{rows}"
        )

    # ========================================================
    # 8. COORDENADAS
    # ========================================================

    has_coordinates = (
        df["latitud"].notna()
        & df["longitud"].notna()
    )

    no_coordinates = ~has_coordinates

    if no_coordinates.any():

        warnings.append(
            f"{int(no_coordinates.sum())} registro(s) "
            "no tienen coordenadas."
        )

    # Latitud
    lat = pd.to_numeric(
        df["latitud"],
        errors="coerce",
    )

    invalid_lat = (
        lat.notna()
        & ((lat < -90) | (lat > 90))
    )

    if invalid_lat.any():

        rows = (
            df.index[invalid_lat]
            + 2
        ).tolist()

        errors.append(
            "Latitudes fuera del rango -90 a 90. "
            f"Filas Excel: {rows}"
        )

    # Longitud
    lon = pd.to_numeric(
        df["longitud"],
        errors="coerce",
    )

    invalid_lon = (
        lon.notna()
        & ((lon < -180) | (lon > 180))
    )

    if invalid_lon.any():

        rows = (
            df.index[invalid_lon]
            + 2
        ).tolist()

        errors.append(
            "Longitudes fuera del rango -180 a 180. "
            f"Filas Excel: {rows}"
        )

    # Si una coordenada existe y la otra no.
    incomplete_coordinates = (
        df["latitud"].notna()
        ^ df["longitud"].notna()
    )

    if incomplete_coordinates.any():

        rows = (
            df.index[incomplete_coordinates]
            + 2
        ).tolist()

        warnings.append(
            "Hay registros con solo una coordenada "
            f"(latitud o longitud). Filas: {rows}"
        )

    # ========================================================
    # 9. INFORMACIÓN TAXONÓMICA
    # ========================================================

    # Especie, variedad, subespecie y autor son opcionales.
    for field in OPTIONAL_COLUMNS:

        # La columna puede no existir en la base.
        if field not in df.columns:
            continue

        empty = (
            df[field].isna()
            | (
                df[field]
                .astype(str)
                .str.strip()
                .str.lower()
                .isin(["", "nan", "none"])
            )
        )

        count = int(empty.sum())

        if count > 0:
            warnings.append(
                f"{field}: {count} registro(s) vacío(s). "
                "Se considera válido."
            )

    # ========================================================
    # 10. COLECTORES
    # ========================================================

    empty_co_collectors = (
        df["coColectores"].isna()
        | (
            df["coColectores"]
            .astype(str)
            .str.strip()
            .str.lower()
            .isin(["", "nan", "none"])
        )
    )

    count = int(
        empty_co_collectors.sum()
    )

    if count > 0:

        warnings.append(
            f"coColectores: {count} registro(s) "
            "sin co-colectores. Se considera válido."
        )

    # ========================================================
    # 11. DUPLICADOS COMPLETOS
    # ========================================================

    duplicate_rows = df.duplicated(
        keep=False
    )

    if duplicate_rows.any():

        count = int(
            duplicate_rows.sum()
        )

        warnings.append(
            f"{count} registro(s) son idénticos "
            "a otro registro. Se conservarán porque "
            "cada fila representa una etiqueta."
        )

    # ========================================================
    # RESULTADO
    # ========================================================

    result = {
        "ok": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "data": df,
    }

    # ========================================================
    # INFORME
    # ========================================================

    if verbose:
        print_report(
            result,
            file_path,
            sheet_name,
        )

    return result


def print_report(
    result,
    file_path,
    sheet_name,
):
    df = result["data"]

    print()
    print("=" * 70)
    print("VALIDACIÓN DE DATOS - PLANT TICKETS")
    print("=" * 70)

    print()
    print(f"Archivo : {file_path}")
    print(f"Hoja    : {sheet_name}")

    if df is not None:
        print(
            f"Registros: {len(df)}"
        )
        print(
            f"Columnas : {len(df.columns)}"
        )

    print()
    print("-" * 70)

    if result["errors"]:

        print()
        print("❌ ERRORES CRÍTICOS")

        for error in result["errors"]:
            print(f"  • {error}")

    else:

        print()
        print(
            "✅ No se encontraron errores críticos."
        )

    if result["warnings"]:

        print()
        print("⚠️ ADVERTENCIAS")

        for warning in result["warnings"]:
            print(f"  • {warning}")

    else:

        print()
        print(
            "✅ No se encontraron advertencias."
        )

    print()
    print("-" * 70)

    if result["ok"]:

        print(
            "✅ VALIDACIÓN APROBADA"
        )

        print(
            "Las etiquetas pueden generarse."
        )

    else:

        print(
            "❌ VALIDACIÓN RECHAZADA"
        )

        print(
            "No se debe generar el PDF hasta "
            "corregir los errores críticos."
        )

    print("=" * 70)


if __name__ == "__main__":

    validate_file()