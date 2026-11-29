from pathlib import Path
import pandas as pd

from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import cm
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph


# ============================================================
# PLANT TICKETS - PDF PROFESIONAL V3
# ============================================================
#
# 4 etiquetas por hoja A4 horizontal
# Cada etiqueta: 12 x 9.3 cm
#
# Mantiene:
#   - Times New Roman
#   - distribución profesional
#   - espaciado entre elementos
#   - pie fijo
#   - línea horizontal
#
# Cambios V3:
#   1. Solo numeroCampo
#   2. Nombre científico + autor
#   3. Determinador + fecha
#   4. Provincia + cantón + parroquia
#   5. Área protegida + localidad + hábitat + ecología
#   6. Coordenadas + altura + fecha
#   7. Notas de campo
#   8. Variable nota en el pie
#
# ============================================================


# ============================================================
# CONFIGURACIÓN
# ============================================================

OUTPUT_DIR = (
    Path.home()
    / "Documents"
    / "Plant Tickets"
    / "output"
)

LABEL_W = 12 * cm
LABEL_H = 9.3 * cm

PAGE_W, PAGE_H = landscape(A4)

# Posición de la cuadrícula:
# 2 etiquetas de 12 cm = 24 cm
# 2 etiquetas de 9.3 cm = 18.6 cm
GRID_X = 2.5 * cm
GRID_TOP = 0.5 * cm


# ============================================================
# FUENTES
# ============================================================

FONT = "Times-Roman"
FONT_BOLD = "Times-Bold"
FONT_ITALIC = "Times-Italic"


# ============================================================
# INTERLINEADO
# ============================================================

# Mantiene la respiración de la versión aprobada.

LEADING_12 = 12 * 1.15
LEADING_10 = 10 * 1.20


# ============================================================
# ESPACIADO ENTRE ELEMENTOS
# ============================================================

GAP_12 = 2.0
GAP_10 = 2.0

SPACE_AFTER_COLLECTORS = 5.0
SPACE_AFTER_NUMBER_FAMILY = 5.0
SPACE_AFTER_SCIENTIFIC = 5.0
SPACE_AFTER_LOCATION = 5.0

# ============================================================
# MÁRGENES INTERNOS
# ============================================================

PAD_X = 0.35 * cm
PAD_TOP = 0.28 * cm

CONTENT_X = PAD_X
CONTENT_W = LABEL_W - 2 * PAD_X


# ============================================================
# PIE FIJO
# ============================================================
#
# El pie NO depende de cuánto texto tenga la ficha.
# Siempre permanece en la misma posición.
# ============================================================

FOOTER_BOTTOM = 0.42 * cm

FOOTER_PROJECT_Y = FOOTER_BOTTOM

FOOTER_HERBARIO_Y = (
    FOOTER_PROJECT_Y
    + LEADING_12
    + 2.5
)

FOOTER_LINE_Y = (
    FOOTER_HERBARIO_Y
    + LEADING_12
    + 4.0
)

CONTENT_BOTTOM = (
    FOOTER_LINE_Y
    + 5.0
)


# ============================================================
# LIMPIEZA DE DATOS
# ============================================================

def clean(value):
    """
    Convierte valores vacíos, NaN y None en texto vacío.
    """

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


# ============================================================
# FECHAS
# ============================================================

def format_date(value):
    """
    Convierte fechas a DD-MM-YYYY.
    """

    if hasattr(value, "strftime"):
        return value.strftime("%d-%m-%Y")

    return clean(value)


# ============================================================
# NÚMERO DE COLECCIÓN
# ============================================================

def get_collection_number(record):
    """
    Devuelve únicamente numeroCampo.

    Ejemplo:

        QCA-A-3592-Z

    se convierte en:

        3592
    """

    return clean(
        record.get("numeroCampo")
    )


# ============================================================
# COLECTORES
# ============================================================

def get_collectors(record):
    """
    Colector principal + cocolectores
    en una sola línea.
    """

    principal = clean(
        record.get("colectorPrincipal")
    )

    co = clean(
        record.get("coColectores")
    )

    if principal and co:
        return f"{principal}, {co}"

    return principal or co


# ============================================================
# ALTITUD
# ============================================================

def get_altitude(record):
    """
    Si existen altMin y altMax:

        3100 - 3500 m

    Si solo existe uno:

        1320 m
    """

    alt_min = clean(
        record.get("altMin")
    )

    alt_max = clean(
        record.get("altMax")
    )

    unit = clean(
        record.get("medida")
    )

    if alt_min and alt_max:

        return (
            f"{alt_min} - {alt_max} {unit}"
        ).strip()

    if alt_min:

        return (
            f"{alt_min} {unit}"
        ).strip()

    if alt_max:

        return (
            f"{alt_max} {unit}"
        ).strip()

    return ""


# ============================================================
# AUTOR TAXONÓMICO
# ============================================================

def get_taxonomic_author(record):

    return clean(
        record.get("autor")
    )


# ============================================================
# NOMBRE CIENTÍFICO
# ============================================================

def scientific_markup(record):
    """
    Construye el nombre científico.

    Reglas:

    género + especie
        → Pleurothallis penicillata

    género sin especie
        → Pleurothallis sp.

    El nombre científico va en cursiva.

    'sp.' NO va en cursiva.

    El autor se coloca inmediatamente después
    y NO va en cursiva.
    """

    genero = clean(
        record.get("genero")
    )

    especie = clean(
        record.get("especie")
    )

    if not genero:
        return ""

    if especie:

        scientific = (
            f"<i>{genero} {especie}</i>"
        )

    else:

        # Género en cursiva
        # sp. fuera de cursiva

        scientific = (
            f"<i>{genero}</i> sp."
        )

    autor = get_taxonomic_author(
        record
    )

    if autor:
        scientific += f" {autor}"

    return scientific


# ============================================================
# DETERMINACIÓN
# ============================================================

def get_determination(record):
    """
    Construye:

        Det: F. Tobar 24-10-2025
    """

    identifier = clean(
        record.get("identificador")
    )

    date = format_date(
        record.get("fechaDeterminacion")
    )

    if not identifier and not date:
        return ""

    parts = []

    if identifier:
        parts.append(identifier)

    if date:
        parts.append(date)

    return "Det: " + " ".join(parts)


# ============================================================
# LOCALIZACIÓN ADMINISTRATIVA
# ============================================================

def get_admin_location(record):
    """
    Provincia, cantón y parroquia.

    Ejemplo:

        Carchi, Espejo, El Goaltal
    """

    provincia = clean(
        record.get("provincia")
    )

    canton = clean(
        record.get("canton")
    )

    parroquia = clean(
        record.get("parroquia")
    )

    values = [
        provincia,
        canton,
        parroquia,
    ]

    values = [
        value
        for value in values
        if value
    ]

    if not values:
        return ""

    # Primera letra mayúscula,
    # conservando el resto.
    formatted = []

    for value in values:

        formatted.append(
            value[:1].upper()
            + value[1:]
        )

    return ", ".join(
        formatted
    )


# ============================================================
# INFORMACIÓN DE LOCALIDAD / ECOLOGÍA
# ============================================================

def get_ecological_information(record):
    """
    Combina:

        área protegida
        nombre de localidad
        hábitat
        información ecológica

    en un único bloque.

    Los campos vacíos se omiten automáticamente.
    """

    area = clean(
        record.get("areaProtegida")
    )

    localidad = clean(
        record.get("nombreLocalidad")
    )

    habitat = clean(
        record.get("habito")
    )

    ecology = clean(
        record.get(
            "habitatInformacionEcologica"
        )
    )

    values = [
        area,
        localidad,
        habitat,
        ecology,
    ]

    values = [
        value
        for value in values
        if value
    ]

    if not values:
        return ""

    return ". ".join(values)


# ============================================================
# COORDENADAS
# ============================================================

def get_coordinates(record):

    lat = clean(
        record.get("latitud")
    )

    lon = clean(
        record.get("longitud")
    )

    if lat and lon:
        return f"{lat}, {lon}"

    return ""


# ============================================================
# TEXTO ENVUELTO
# ============================================================

def draw_paragraph(
    c,
    text,
    x,
    y_top,
    width,
    style,
):

    if not text:
        return y_top

    p = Paragraph(
        text,
        style,
    )

    _, height = p.wrap(
        width,
        LABEL_H,
    )

    p.drawOn(
        c,
        x,
        y_top - height,
    )

    return (
        y_top
        - height
        - style.spaceAfter
    )


# ============================================================
# ESTILOS
# ============================================================

STYLE_HEADER = ParagraphStyle(
    "header_v3",
    fontName=FONT_BOLD,
    fontSize=12,
    leading=LEADING_12,
    alignment=TA_CENTER,
    spaceBefore=0,
    spaceAfter=GAP_12,
)


STYLE_COLLECTORS = ParagraphStyle(
    "collectors_v3",
    fontName=FONT,
    fontSize=10,
    leading=LEADING_10,
    alignment=TA_CENTER,
    spaceBefore=0,
    spaceAfter=GAP_12,
)


STYLE_LEFT12 = ParagraphStyle(
    "left12_v3",
    fontName=FONT,
    fontSize=12,
    leading=LEADING_12,
    alignment=TA_LEFT,
    spaceBefore=0,
    spaceAfter=GAP_12,
)


STYLE_RIGHT12 = ParagraphStyle(
    "right12_v3",
    fontName=FONT,
    fontSize=12,
    leading=LEADING_12,
    alignment=TA_RIGHT,
    spaceBefore=0,
    spaceAfter=GAP_12,
)


STYLE_LEFT10 = ParagraphStyle(
    "left10_v3",
    fontName=FONT,
    fontSize=10,
    leading=LEADING_10,
    alignment=TA_LEFT,
    spaceBefore=0,
    spaceAfter=GAP_10,
)


STYLE_CENTER10 = ParagraphStyle(
    "center10_v3",
    fontName=FONT,
    fontSize=10,
    leading=LEADING_10,
    alignment=TA_CENTER,
    spaceBefore=0,
    spaceAfter=GAP_10,
)


STYLE_RIGHT10 = ParagraphStyle(
    "right10_v3",
    fontName=FONT,
    fontSize=10,
    leading=LEADING_10,
    alignment=TA_RIGHT,
    spaceBefore=0,
    spaceAfter=GAP_10,
)


STYLE_DESCRIPTION = ParagraphStyle(
    "description_v3",
    fontName=FONT,
    fontSize=10,
    leading=LEADING_10,
    alignment=TA_JUSTIFY,
    spaceBefore=0,
    spaceAfter=GAP_10,
)


STYLE_FOOTER = ParagraphStyle(
    "footer_v3",
    fontName=FONT,
    fontSize=12,
    leading=LEADING_12,
    alignment=TA_CENTER,
    spaceBefore=0,
    spaceAfter=0,
)


# ============================================================
# LÍNEA DE COORDENADAS / ALTURA / FECHA
# ============================================================

def draw_location_row(
    c,
    record,
    x,
    y_top,
    width,
):

    coordinates = get_coordinates(
        record
    )

    altitude = get_altitude(
        record
    )

    collection_date = format_date(
        record.get(
            "fechaInicioColeccion"
        )
    )

    col_w = width / 3

    if coordinates:

        p = Paragraph(
            coordinates,
            STYLE_LEFT10,
        )

        _, h = p.wrap(
            col_w,
            LABEL_H,
        )

        p.drawOn(
            c,
            x,
            y_top - h,
        )

    if altitude:

        p = Paragraph(
            altitude,
            STYLE_CENTER10,
        )

        _, h = p.wrap(
            col_w,
            LABEL_H,
        )

        p.drawOn(
            c,
            x + col_w,
            y_top - h,
        )

    if collection_date:

        p = Paragraph(
            collection_date,
            STYLE_RIGHT10,
        )

        _, h = p.wrap(
            col_w,
            LABEL_H,
        )

        p.drawOn(
            c,
            x + 2 * col_w,
            y_top - h,
        )

    return (
    y_top
    - LEADING_10
    - SPACE_AFTER_LOCATION
)


# ============================================================
# PIE FIJO
# ============================================================

def draw_footer(
    c,
    record,
    x0,
    y0,
):

    left = x0 + PAD_X
    center = x0 + LABEL_W / 2
    right = x0 + LABEL_W - PAD_X

    # --------------------------------------------------------
    # Línea
    # --------------------------------------------------------

    c.setStrokeColor(
        colors.black
    )

    c.setLineWidth(
        1.0
    )

    c.line(
        left,
        y0 + FOOTER_LINE_Y,
        right,
        y0 + FOOTER_LINE_Y,
    )

    # --------------------------------------------------------
    # Herbario
    # --------------------------------------------------------

    c.setFont(
        FONT,
        10,
    )

    c.drawCentredString(
        center,
        y0 + FOOTER_HERBARIO_Y,
        "HERBARIO QCA - Escuela de Ciencias Biológicas - PUCE",
    )

    # --------------------------------------------------------
    # NOTA
    # --------------------------------------------------------
    #
    # IMPORTANTE:
    # La base suministrada actualmente no contiene
    # una columna llamada "nota".
    #
    # Por eso, si el campo no existe, simplemente
    # no se imprime nada en esta posición.
    #
    # Cuando la columna "nota" exista, se imprimirá
    # automáticamente.
    # --------------------------------------------------------

    note = clean(
        record.get("notas")
    )

    if note:

        c.drawCentredString(
            center,
            y0 + FOOTER_PROJECT_Y,
            note.upper(),
        )


# ============================================================
# UNA ETIQUETA
# ============================================================

def draw_label(
    c,
    record,
    x0,
    y0,
):

    left = (
        x0
        + CONTENT_X
    )

    right = (
        x0
        + LABEL_W
        - PAD_X
    )

    center = (
        x0
        + LABEL_W / 2
    )

    y = (
        y0
        + LABEL_H
        - PAD_TOP
    )


    # ========================================================
    # BORDE
    # ========================================================

    c.setStrokeColor(
        colors.black
    )

    c.setLineWidth(
        0.3
    )

    c.rect(
        x0,
        y0,
        LABEL_W,
        LABEL_H,
    )


    # ========================================================
    # 1. FLORA DEL ECUADOR
    # ========================================================

    y = draw_paragraph(
        c,
        "FLORA DEL ECUADOR",
        left,
        y,
        CONTENT_W,
        STYLE_HEADER,
    )


    # ========================================================
    # 2. COLECTORES
    # ========================================================

    collectors = get_collectors(
        record
    )

    if collectors:

        y = draw_paragraph(
            c,
            collectors,
            left,
            y,
            CONTENT_W,
            STYLE_COLLECTORS,
        )

        y -= SPACE_AFTER_COLLECTORS

    # ========================================================
    # 3. NÚMERO / FAMILIA
    # ========================================================

    number = get_collection_number(
        record
    )

    family = clean(
        record.get("familia")
    ).upper()

    number_width = (
        CONTENT_W * 0.58
    )

    family_width = (
        CONTENT_W * 0.42
    )

    p_num = Paragraph(
        number,
        STYLE_LEFT12,
    )

    _, h_num = p_num.wrap(
        number_width,
        LABEL_H,
    )

    p_num.drawOn(
        c,
        left,
        y - h_num,
    )

    p_fam = Paragraph(
        family,
        STYLE_RIGHT12,
    )

    _, h_fam = p_fam.wrap(
        family_width,
        LABEL_H,
    )

    p_fam.drawOn(
        c,
        left + number_width,
        y - h_fam,
    )

    y -= (
    max(
        h_num,
        h_fam,
    )
    + SPACE_AFTER_NUMBER_FAMILY
)


    # ========================================================
    # 4. NOMBRE CIENTÍFICO + AUTOR
    # ========================================================

    scientific = scientific_markup(
        record
    )

    if scientific:

        y = draw_paragraph(
            c,
            scientific,
            left,
            y,
            CONTENT_W,
            STYLE_LEFT12,
        )

        y -= SPACE_AFTER_SCIENTIFIC


    # ========================================================
    # 5. DETERMINACIÓN
    # ========================================================
    #
    # Siempre debajo del nombre científico.
    # Alineado a la derecha.
    #
    # Ejemplo:
    # Det: F. Tobar 24/10/2025
    # ========================================================

    determination = get_determination(
        record
    )

    if determination:

        y = draw_paragraph(
            c,
            determination,
            left,
            y,
            CONTENT_W,
            STYLE_RIGHT10,
        )


    # ========================================================
    # 6. PROVINCIA / CANTÓN / PARROQUIA
    # ========================================================

    admin_location = get_admin_location(
        record
    )

    if admin_location:

        y = draw_paragraph(
            c,
            admin_location,
            left,
            y,
            CONTENT_W,
            STYLE_LEFT12,
        )


    # ========================================================
    # 7. ÁREA PROTEGIDA / LOCALIDAD /
    #    HÁBITAT / INFORMACIÓN ECOLÓGICA
    # ========================================================

    ecological = (
        get_ecological_information(
            record
        )
    )

    if ecological:

        y = draw_paragraph(
            c,
            ecological,
            left,
            y,
            CONTENT_W,
            STYLE_DESCRIPTION,
        )


    # ========================================================
    # 8. COORDENADAS / ALTURA / FECHA
    # ========================================================

    y = draw_location_row(
        c,
        record,
        left,
        y,
        CONTENT_W,
    )


    # ========================================================
    # 9. DESCRIPCIÓN
    # ========================================================
    #
    # Utiliza notasCampo.
    #
    # Texto justificado y 10 pt.
    # ========================================================

    description = clean(
        record.get("notasCampo")
    )

    if description:

        y = draw_paragraph(
            c,
            description,
            left,
            y,
            CONTENT_W,
            STYLE_DESCRIPTION,
        )


    # ========================================================
    # ESPACIO ANTES DEL PIE
    # ========================================================

    # No comprimimos el contenido.
    # El pie permanece fijo.
    #
    # Si el contenido termina antes,
    # simplemente queda espacio en blanco.
    #
    # Si un registro extremadamente largo
    # invade el área inferior, lo dejamos
    # llegar hasta el límite reservado.
    # ========================================================


    # ========================================================
    # 10. PIE FIJO
    # ========================================================

    draw_footer(
        c,
        record,
        x0,
        y0,
    )


# ============================================================
# GENERAR PDF
# ============================================================

def generate_pdf(
    df,
    output_file=None,
):

    if output_file is None:

        output_file = (
            OUTPUT_DIR
            / "ETIQUETAS_QCA_A4.pdf"
        )
        output_file = Path(output_file)

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    total = len(df)

    pages = (
        (total + 3)
        // 4
    )

    c = canvas.Canvas(
        str(output_file),
        pagesize=landscape(A4),
    )

    c.setTitle(
        "Etiquetas Herbario QCA"
    )


    # ========================================================
    # POSICIONES
    # ========================================================

    positions = [

        (
            GRID_X,
            PAGE_H
            - GRID_TOP
            - LABEL_H,
        ),

        (
            GRID_X
            + LABEL_W,

            PAGE_H
            - GRID_TOP
            - LABEL_H,
        ),

        (
            GRID_X,

            PAGE_H
            - GRID_TOP
            - 2 * LABEL_H,
        ),

        (
            GRID_X
            + LABEL_W,

            PAGE_H
            - GRID_TOP
            - 2 * LABEL_H,
        ),
    ]


    # ========================================================
    # ETIQUETAS
    # ========================================================

    for start in range(
        0,
        total,
        4,
    ):

        records = df.iloc[
            start:start + 4
        ]


        for position, (_, row) in enumerate(
            records.iterrows()
        ):

            draw_label(
                c,
                row.to_dict(),
                *positions[position],
            )


        c.showPage()


    # ========================================================
    # GUARDAR
    # ========================================================

    c.save()


    print()
    print("=" * 60)
    print(
        "PLANT TICKETS - PDF PROFESIONAL V3"
    )
    print("=" * 60)

    print(
        f"Registros: {total}"
    )

    print(
        f"Etiquetas: {total}"
    )

    print(
        "Etiquetas por hoja: 4"
    )

    print(
        f"Hojas A4: {pages}"
    )

    print(
        f"Archivo: {output_file}"
    )

    print("=" * 60)


    return output_file


# ============================================================
# EJECUCIÓN DIRECTA
# ============================================================

if __name__ == "__main__":

    FILE = (
        "data/BASE_ETIQUETAS.xlsx"
    )

    df = pd.read_excel(
        FILE,
        sheet_name="formato",
    )

    generate_pdf(df)
