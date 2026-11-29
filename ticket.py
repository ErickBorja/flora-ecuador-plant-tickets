from pathlib import Path

from docx import Document
from docx.shared import Cm, Pt
from docx.enum.text import (
    WD_ALIGN_PARAGRAPH,
    WD_TAB_ALIGNMENT,
)
from docx.enum.section import WD_ORIENT
from docx.enum.table import (
    WD_TABLE_ALIGNMENT,
    WD_CELL_VERTICAL_ALIGNMENT,
    WD_ROW_HEIGHT_RULE,
)
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


# ============================================================
# CONFIGURACIÓN
# ============================================================

OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

FONT_NAME = "Times New Roman"

# Tamaño de cada etiqueta
LABEL_WIDTH = 12
LABEL_HEIGHT = 9.3

# Tamaño A4 horizontal
A4_WIDTH = 29.7
A4_HEIGHT = 21

# Espaciado entre elementos
SPACE_ITEM = Pt(1)
LINE_SPACE = 1.08

# Espaciado entre líneas de un mismo elemento
SPACE_MULTILINE = Pt(0.5)


# ============================================================
# LIMPIEZA DE DATOS
# ============================================================

def clean_value(value):
    """Convierte valores vacíos/NaN en texto vacío."""

    if value is None:
        return ""

    try:
        if str(value).lower() == "nan":
            return ""
    except Exception:
        pass

    return str(value).strip()


def format_date(value):
    """Convierte una fecha a DD/MM/YYYY."""

    if value is None:
        return ""

    if hasattr(value, "strftime"):
        return value.strftime("%d/%m/%Y")

    return clean_value(value)


# ============================================================
# IDENTIFICADOR DE COLECCIÓN
# ============================================================

def field_id(record):
    """
    Construye el identificador completo.

    Ejemplo:

    QCA + A + 3592 + Z

    -> QCA-A-3592-Z
    """

    parts = [
        clean_value(record.get("codigoMuseo")),
        clean_value(record.get("prefijo")),
        clean_value(record.get("numeroCampo")),
        clean_value(record.get("sufijo")),
    ]

    return "-".join(
        part for part in parts if part
    )


# ============================================================
# COLECTORES
# ============================================================

def get_collectors(record):
    """
    Une colectorPrincipal y coColectores
    en una sola línea separados por comas.
    """

    principal = clean_value(
        record.get("colectorPrincipal")
    )

    secundarios = clean_value(
        record.get("coColectores")
    )

    if principal and secundarios:
        return f"{principal}, {secundarios}"

    return principal or secundarios


# ============================================================
# NOMBRE CIENTÍFICO
# ============================================================

def add_scientific_name(document, record):
    """
    Construye el nombre científico.

    Con especie:

        Pleurothallis valeriae

    Sin especie:

        Pleurothallis sp.

    Género y especie -> cursiva
    sp. -> NO cursiva
    Autor taxonómico -> NO cursiva
    """

    genero = clean_value(
        record.get("genero")
    )

    especie = clean_value(
        record.get("especie")
    )

    if not genero:
        return

    paragraph = document.add_paragraph()

    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT

    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = SPACE_ITEM
    paragraph.paragraph_format.line_spacing = LINE_SPACE

    # --------------------------------------------------------
    # GÉNERO
    # --------------------------------------------------------

    run = paragraph.add_run(genero)

    run.italic = True
    run.font.name = FONT_NAME
    run.font.size = Pt(12)

    # --------------------------------------------------------
    # ESPECIE
    # --------------------------------------------------------

    if especie:

        run = paragraph.add_run(
            f" {especie}"
        )

        run.italic = True
        run.font.name = FONT_NAME
        run.font.size = Pt(12)

    # --------------------------------------------------------
    # SP.
    # --------------------------------------------------------

    else:

        run = paragraph.add_run(" sp.")

        run.italic = False
        run.font.name = FONT_NAME
        run.font.size = Pt(12)

    # --------------------------------------------------------
    # AUTOR TAXONÓMICO
    # --------------------------------------------------------

    autor = clean_value(
        record.get("autorTaxonomico")
    )

    if autor:

        run = paragraph.add_run(
            f" {autor}"
        )

        run.italic = False
        run.font.name = FONT_NAME
        run.font.size = Pt(12)


# ============================================================
# PÁRRAFO GENERAL
# ============================================================

def add_paragraph(
    document,
    text="",
    size=10,
    alignment=WD_ALIGN_PARAGRAPH.LEFT,
    bold=False,
    italic=False,
    uppercase=False,
    space_after=SPACE_ITEM,
):
    """
    Añade un párrafo con:

    - Times New Roman
    - interlineado sencillo
    - espaciado de 1 pt entre elementos
    """

    paragraph = document.add_paragraph()

    paragraph.alignment = alignment

    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = space_after
    paragraph.paragraph_format.line_spacing = LINE_SPACE

    if uppercase:
        text = text.upper()

    run = paragraph.add_run(text)

    run.font.name = FONT_NAME
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic

    return paragraph


# ============================================================
# LÍNEA DE TRES COLUMNAS
# ============================================================

def add_three_column_paragraph(
    document,
    left_text,
    center_text,
    right_text,
    size=10,
):
    """
    Crea una línea:

    izquierda          centro          derecha
    """

    paragraph = document.add_paragraph()

    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = SPACE_ITEM
    paragraph.paragraph_format.line_spacing = LINE_SPACE

    # Centro de la etiqueta
    paragraph.paragraph_format.tab_stops.add_tab_stop(
        Cm(5.65),
        WD_TAB_ALIGNMENT.CENTER,
    )

    # Derecha de la etiqueta
    paragraph.paragraph_format.tab_stops.add_tab_stop(
        Cm(11.3),
        WD_TAB_ALIGNMENT.RIGHT,
    )

    # Izquierda
    run = paragraph.add_run(left_text)

    run.font.name = FONT_NAME
    run.font.size = Pt(size)

    # Centro
    paragraph.add_run("\t")

    run = paragraph.add_run(center_text)

    run.font.name = FONT_NAME
    run.font.size = Pt(size)

    # Derecha
    paragraph.add_run("\t")

    run = paragraph.add_run(right_text)

    run.font.name = FONT_NAME
    run.font.size = Pt(size)

    return paragraph


# ============================================================
# ALTITUD
# ============================================================

def get_altitude(record):
    """
    Construye:

    min - max m

    o solamente el valor disponible.
    """

    alt_min = clean_value(
        record.get("altMin")
    )

    alt_max = clean_value(
        record.get("altMax")
    )

    medida = clean_value(
        record.get("medida")
    )

    if alt_min and alt_max:

        return (
            f"{alt_min} - {alt_max} {medida}"
        ).strip()

    if alt_min:

        return (
            f"{alt_min} {medida}"
        ).strip()

    if alt_max:

        return (
            f"{alt_max} {medida}"
        ).strip()

    return ""


# ============================================================
# LÍNEA HORIZONTAL
# ============================================================

def add_horizontal_line(document):

    paragraph = document.add_paragraph()

    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = SPACE_ITEM

    p = paragraph._p
    pPr = p.get_or_add_pPr()

    pBdr = OxmlElement("w:pBdr")

    bottom = OxmlElement("w:bottom")

    bottom.set(
        qn("w:val"),
        "single"
    )

    bottom.set(
        qn("w:sz"),
        "6"
    )

    bottom.set(
        qn("w:space"),
        "1"
    )

    bottom.set(
        qn("w:color"),
        "000000"
    )

    pBdr.append(bottom)
    pPr.append(pBdr)


# ============================================================
# CONFIGURAR CELDA
# ============================================================

def configure_cell(cell):

    cell.width = Cm(LABEL_WIDTH)

    cell.vertical_alignment = (
        WD_CELL_VERTICAL_ALIGNMENT.TOP
    )

    # Márgenes internos de la etiqueta
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()

    tcMar = tcPr.first_child_found_in("w:tcMar")

    if tcMar is None:
        tcMar = OxmlElement("w:tcMar")
        tcPr.append(tcMar)

    margins = {
        "top": 0.25,
        "start": 0.35,
        "bottom": 0.25,
        "end": 0.35,
    }

    for margin, value in margins.items():

        node = tcMar.find(
            qn(f"w:{margin}")
        )

        if node is None:

            node = OxmlElement(
                f"w:{margin}"
            )

            tcMar.append(node)

        node.set(
            qn("w:w"),
            str(int(value * 567))
        )

        node.set(
            qn("w:type"),
            "dxa"
        )


# ============================================================
# AGREGAR UNA ETIQUETA A UNA CELDA
# ============================================================

def add_label_to_cell(cell, record):

    # Eliminar el párrafo vacío inicial
    cell.paragraphs[0].text = ""

    document = cell

    # ========================================================
    # 1. FLORA DEL ECUADOR
    # ========================================================

    add_paragraph(
        document,
        "FLORA DEL ECUADOR",
        size=12,
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
        bold=True,
        uppercase=True,
    )

    # ========================================================
    # 2. COLECTORES
    # ========================================================

    collectors = get_collectors(record)

    if collectors:

        add_paragraph(
            document,
            collectors,
            size=10,
            alignment=WD_ALIGN_PARAGRAPH.CENTER,
        )

    # ========================================================
    # 3. NÚMERO DE COLECCIÓN | FAMILIA
    # ========================================================

    collection_number = field_id(record)

    family = clean_value(
        record.get("familia")
    ).upper()

    add_three_column_paragraph(
        document,
        collection_number,
        "",
        family,
        size=12,
    )

    # ========================================================
    # 4. NOMBRE CIENTÍFICO
    # ========================================================

    add_scientific_name(
        document,
        record
    )

    # ========================================================
    # 5. CANTÓN
    # ========================================================

    canton = clean_value(
        record.get("canton")
    )

    if canton:

        canton = (
            canton[0].upper()
            + canton[1:]
        )

        add_paragraph(
            document,
            canton,
            size=12,
            alignment=WD_ALIGN_PARAGRAPH.LEFT,
        )

    # ========================================================
    # 6. DESCRIPCIÓN
    # ========================================================

    descripcion = clean_value(
        record.get("notasCampo")
    )

    if descripcion:

        paragraph = add_paragraph(
            document,
            descripcion,
            size=10,
            alignment=WD_ALIGN_PARAGRAPH.JUSTIFY,
        )

        paragraph.paragraph_format.line_spacing = 1

    # ========================================================
    # 7. ESPACIO EN BLANCO
    # ========================================================

    paragraph = document.add_paragraph()

    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = SPACE_ITEM
    paragraph.paragraph_format.line_spacing = LINE_SPACE

    paragraph.add_run(" ")

    # ========================================================
    # 8. COORDENADAS | ALTITUD | FECHA
    # ========================================================

    latitud = clean_value(
        record.get("latitud")
    )

    longitud = clean_value(
        record.get("longitud")
    )

    coordenadas = ""

    if latitud and longitud:

        coordenadas = (
            f"{latitud}, {longitud}"
        )

    altitude = get_altitude(record)

    fecha = format_date(
        record.get("fechaInicioColeccion")
    )

    add_three_column_paragraph(
        document,
        coordenadas,
        altitude,
        fecha,
        size=10,
    )

    # ========================================================
    # 9. HÁBITAT
    # ========================================================

    habito = clean_value(
        record.get("habito")
    )

    if habito:

        add_paragraph(
            document,
            habito,
            size=10,
            alignment=WD_ALIGN_PARAGRAPH.LEFT,
        )

    # ========================================================
    # 10. ESPACIO EN BLANCO
    # ========================================================

    paragraph = document.add_paragraph()

    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = SPACE_ITEM
    paragraph.paragraph_format.line_spacing = LINE_SPACE

    paragraph.add_run(" ")

    # ========================================================
    # 11. LÍNEA
    # ========================================================

    add_horizontal_line(document)

    # ========================================================
    # 12. HERBARIO
    # ========================================================

    add_paragraph(
        document,
        "HERBARIO QCA - Escuela de Ciencias Biológicas - PUCE",
        size=12,
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
    )

    # ========================================================
    # 13. PROYECTO
    # ========================================================

    add_paragraph(
        document,
        "PROYECTO ARCA DE NOE",
        size=12,
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
        uppercase=True,
        space_after=Pt(0),
    )


# ============================================================
# CONFIGURAR TABLA 2 × 2
# ============================================================

def configure_table(table):

    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    table.autofit = False

    # --------------------------------------------------------
    # Ancho de columnas
    # --------------------------------------------------------

    for column in table.columns:

        column.width = Cm(LABEL_WIDTH)

        for cell in column.cells:

            cell.width = Cm(LABEL_WIDTH)

    # --------------------------------------------------------
    # Alto de filas
    # --------------------------------------------------------

    for row in table.rows:

        row.height = Cm(LABEL_HEIGHT)

        row.height_rule = (
            WD_ROW_HEIGHT_RULE.EXACTLY
        )

        for cell in row.cells:

            configure_cell(cell)


# ============================================================
# GENERAR TODAS LAS ETIQUETAS
# ============================================================

def generate_all_labels(df):
    """
    Cada fila del Excel genera UNA etiqueta.

    Si una misma colecta aparece dos veces en el Excel,
    se generan dos etiquetas.

    No se duplica artificialmente ningún registro.

    Las etiquetas se distribuyen 4 por hoja A4.
    """

    document = Document()

    # ========================================================
    # A4 HORIZONTAL
    # ========================================================

    section = document.sections[0]

    section.orientation = WD_ORIENT.LANDSCAPE

    section.page_width = Cm(A4_WIDTH)
    section.page_height = Cm(A4_HEIGHT)

    # --------------------------------------------------------
    # MÁRGENES CORREGIDOS
    # --------------------------------------------------------

    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

    section.top_margin = Cm(0.5)
    section.bottom_margin = Cm(0.5)

    # ========================================================
    # ESTILO GENERAL
    # ========================================================

    normal = document.styles["Normal"]

    normal.font.name = FONT_NAME
    normal.font.size = Pt(10)

    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = SPACE_ITEM
    normal.paragraph_format.line_spacing = 1

    # ========================================================
    # INFORMACIÓN
    # ========================================================

    total_labels = len(df)

    total_pages = (
        (total_labels + 3) // 4
    )

    print()
    print("=" * 60)
    print("GENERADOR DE ETIQUETAS - HERBARIO QCA")
    print("=" * 60)

    print(
        f"Registros en Excel: {total_labels}"
    )

    print(
        f"Etiquetas a generar: {total_labels}"
    )

    print(
        "Etiquetas por hoja: 4"
    )

    print(
        f"Hojas A4 necesarias: {total_pages}"
    )

    print("=" * 60)
    print()

    # ========================================================
    # CREAR LAS HOJAS
    # ========================================================

    for page_start in range(
        0,
        total_labels,
        4
    ):

        page_records = df.iloc[
            page_start:page_start + 4
        ]

        # ----------------------------------------------------
        # Tabla 2 × 2
        # ----------------------------------------------------

        table = document.add_table(
            rows=2,
            cols=2
        )

        configure_table(table)

        # ----------------------------------------------------
        # Colocar etiquetas
        # ----------------------------------------------------

        for position, (_, row) in enumerate(
            page_records.iterrows()
        ):

            record = row.to_dict()

            row_number = position // 2
            col_number = position % 2

            cell = table.cell(
                row_number,
                col_number
            )

            collection_number = field_id(
                record
            )

            print(
                f"[{page_start + position + 1}/"
                f"{total_labels}] "
                f"{collection_number}"
            )

            add_label_to_cell(
                cell,
                record
            )

        # ----------------------------------------------------
        # Nueva hoja
        # ----------------------------------------------------

        if page_start + 4 < total_labels:

            document.add_page_break()

    # ========================================================
    # GUARDAR
    # ========================================================

    output_file = (
        OUTPUT_DIR
        / "ETIQUETAS_QCA_A4.docx"
    )

    document.save(output_file)

    print()
    print("=" * 60)
    print("GENERACIÓN COMPLETADA")
    print("=" * 60)

    print(
        f"Etiquetas generadas: {total_labels}"
    )

    print(
        f"Hojas A4: {total_pages}"
    )

    print(
        f"Archivo: {output_file}"
    )

    print("=" * 60)

    return output_file