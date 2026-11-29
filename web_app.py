from pathlib import Path
import hashlib
import re
import tempfile

import pandas as pd
import streamlit as st

from validate_data import validate_file
from pdf_tickets import generate_pdf


# ---------------------------------------------------------------------------
# Configuración de página y estilo visual
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Flora del Ecuador | Plant Tickets",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root {
        --flora-forest: #163b2d;
        --flora-green: #2f6b4f;
        --flora-mint: #eaf3ed;
        --flora-gold: #d7b56d;
        --flora-ink: #1f2b25;
        --flora-muted: #68766e;
    }

    .stApp {
        background: #f6f8f6;
    }

    [data-testid="stHeader"] {
        background: rgba(246, 248, 246, 0.88);
    }

    .block-container {
        max-width: 1280px;
        padding-top: 1.6rem;
        padding-bottom: 3rem;
    }

    [data-testid="stSidebar"] {
        background: #edf3ee;
        border-right: 1px solid #dce6de;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #43594a !important;
        opacity: 1 !important;
    }

    /* Contraste accesible para títulos y textos secundarios de Streamlit. */
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] h4,
    [data-testid="stSidebar"] h5,
    [data-testid="stSidebar"] h6 {
        color: #203c2d !important;
        opacity: 1 !important;
    }

    [data-testid="stCaptionContainer"] p {
        color: #53675a !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
        color: #4b6152 !important;
        opacity: 1 !important;
    }

    [data-testid="stHorizontalBlock"] [data-testid="stMarkdownContainer"] strong {
        color: #244533 !important;
    }

    [data-testid="stHorizontalBlock"] [data-testid="stCaptionContainer"] p {
        color: #52665a !important;
        opacity: 1 !important;
    }

    /* Texto legible dentro de tarjetas con borde, incluida la guía inicial. */
    [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"],
    [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] li,
    [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] li p {
        color: #34483b !important;
        opacity: 1 !important;
    }

    [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] strong {
        color: #203c2d !important;
        opacity: 1 !important;
    }

    /* Refuerzo de contraste para el texto normal de la página. */
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] li,
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] li p {
        color: #34483b;
    }

    [data-testid="stFileUploaderDropzoneInstructions"] span,
    [data-testid="stFileUploaderDropzoneInstructions"] small {
        color: #43594a !important;
        opacity: 1 !important;
    }

    .flora-brand {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        padding: 0.35rem 0 1.15rem 0;
    }

    .flora-brand-mark {
        display: flex;
        align-items: center;
        justify-content: center;
        width: 46px;
        height: 46px;
        border-radius: 15px;
        background: #dbe9de;
        font-size: 1.6rem;
    }

    .flora-brand-name {
        color: var(--flora-forest);
        font-size: 1.04rem;
        font-weight: 750;
        line-height: 1.2;
    }

    .flora-brand-subtitle {
        color: #708174;
        font-size: 0.75rem;
        margin-top: 0.18rem;
    }

    .flora-hero {
        position: relative;
        overflow: hidden;
        padding: 2.1rem 2.2rem;
        border-radius: 24px;
        color: #fff;
        background: linear-gradient(118deg, #153b2d 0%, #23563e 62%, #36734f 100%);
        margin-bottom: 1.25rem;
        box-shadow: 0 12px 28px rgba(22, 59, 45, 0.12);
    }

    .flora-hero:after {
        content: "✳";
        position: absolute;
        right: 3.2rem;
        top: -2.4rem;
        color: rgba(255,255,255,0.08);
        font-size: 13rem;
        line-height: 1;
        pointer-events: none;
    }

    .flora-eyebrow {
        color: #d7e7d9;
        font-size: 0.76rem;
        font-weight: 750;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        margin-bottom: 0.65rem;
    }

    .flora-hero h1 {
        color: #fff;
        font-size: clamp(2rem, 3vw, 2.75rem);
        line-height: 1.08;
        letter-spacing: -0.04em;
        margin: 0 0 0.7rem 0;
    }

    .flora-hero p {
        max-width: 650px;
        color: #e1eee4;
        font-size: 1rem;
        line-height: 1.6;
        margin: 0;
    }

    .flora-hero-tag {
        display: inline-block;
        margin-top: 1.2rem;
        padding: 0.38rem 0.75rem;
        border: 1px solid rgba(255,255,255,0.25);
        border-radius: 999px;
        color: #f0f7f1;
        background: rgba(255,255,255,0.08);
        font-size: 0.78rem;
    }

    .flora-section-kicker {
        color: #64806d;
        font-size: 0.73rem;
        font-weight: 750;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        margin-bottom: 0.25rem;
    }

    .flora-section-title {
        color: var(--flora-forest);
        font-size: 1.35rem;
        font-weight: 750;
        letter-spacing: -0.025em;
        margin-bottom: 0.25rem;
    }

    .flora-section-help {
        color: var(--flora-muted);
        font-size: 0.92rem;
        margin-bottom: 1rem;
    }

    .flora-step-number {
        display: inline-flex;
        width: 28px;
        height: 28px;
        align-items: center;
        justify-content: center;
        border-radius: 9px;
        color: #22543b;
        background: #e1eee4;
        font-size: 0.82rem;
        font-weight: 800;
        margin-right: 0.45rem;
    }

    .flora-file-label {
        color: #627267;
        font-size: 0.8rem;
        margin-top: -0.25rem;
    }

    .flora-footer {
        border-top: 1px solid #e0e8e1;
        margin-top: 2.2rem;
        padding-top: 1rem;
        color: #7b887f;
        font-size: 0.78rem;
        text-align: center;
    }

    div[data-testid="stMetric"] {
        background: #fff;
        border: 1px solid #e2eae3;
        border-radius: 16px;
        padding: 0.9rem 1rem;
        box-shadow: 0 3px 10px rgba(28, 57, 39, 0.025);
    }

    div[data-testid="stMetricLabel"] p {
        color: #66776b;
        font-size: 0.8rem;
    }

    div[data-testid="stMetricValue"] {
        color: #193e2d;
    }

    div[data-testid="stFileUploader"] section {
        background: #fbfdfb;
        border: 1px dashed #b8cbbd;
        border-radius: 15px;
    }

    .stButton > button, .stDownloadButton > button {
        border-radius: 11px;
        font-weight: 650;
        min-height: 2.8rem;
    }

    .stButton > button[kind="primary"],
    .stDownloadButton > button[kind="primary"] {
        background: #245b3e;
        border-color: #245b3e;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #e1e9e2;
        border-radius: 12px;
        overflow: hidden;
    }

    @media (max-width: 700px) {
        .flora-hero {
            padding: 1.5rem;
            border-radius: 18px;
        }
        .flora-hero:after {
            right: -1rem;
            top: 0;
            font-size: 7rem;
        }
        .block-container {
            padding-top: 1rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Encabezado y navegación lateral
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div class="flora-brand">
            <div class="flora-brand-mark">🌿</div>
            <div>
                <div class="flora-brand-name">Flora del Ecuador</div>
                <div class="flora-brand-subtitle">Plant Tickets · Herramientas botánicas</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.divider()
    st.markdown("#### Tu proceso")
    st.markdown("<span class='flora-step-number'>1</span> Carga el Excel", unsafe_allow_html=True)
    st.markdown("<span class='flora-step-number'>2</span> Valida los registros", unsafe_allow_html=True)
    st.markdown("<span class='flora-step-number'>3</span> Genera el PDF", unsafe_allow_html=True)
    st.divider()
    st.caption("Procesamiento local cuando ejecutas esta aplicación en tu propio equipo.")
    st.caption("Versión inicial · Código abierto")

st.markdown(
    """
    <section class="flora-hero">
        <div class="flora-eyebrow">Herbario · Datos · Documentación</div>
        <h1>De tus registros<br> a etiquetas botánicas.</h1>
        <p>
            Valida tus datos de colección y prepara etiquetas listas para revisar
            e imprimir, en un flujo sencillo y reproducible.
        </p>
        <span class="flora-hero-tag">🌱 Herramienta para colecciones botánicas</span>
    </section>
    """,
    unsafe_allow_html=True,
)

# Indicador de flujo: el estado cambia según el archivo y la validación.
step_cols = st.columns(3)
with step_cols[0]:
    st.markdown("**①  Cargar datos**")
    st.caption("Selecciona tu archivo Excel")
with step_cols[1]:
    st.markdown("**②  Revisar calidad**")
    st.caption("Detecta errores y advertencias")
with step_cols[2]:
    st.markdown("**③  Crear etiquetas**")
    st.caption("Descarga el documento PDF")

st.divider()

# ---------------------------------------------------------------------------
# Paso 1: cargar Excel
# ---------------------------------------------------------------------------
st.markdown('<div class="flora-section-kicker">PASO 01</div>', unsafe_allow_html=True)
st.markdown('<div class="flora-section-title">Carga tu base de datos</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="flora-section-help">Selecciona un libro de Excel. El archivo debe contener las columnas que utiliza el validador de Plant Tickets.</div>',
    unsafe_allow_html=True,
)

upload_col, tips_col = st.columns([1.55, 1], gap="large")
with upload_col:
    uploaded_file = st.file_uploader(
        "Archivo de datos",
        type=["xlsx", "xlsm"],
        help="Formatos admitidos: .xlsx y .xlsm.",
        label_visibility="collapsed",
    )
with tips_col:
    with st.container(border=True):
        st.markdown("**Antes de empezar**")
        st.markdown("- Comprueba que la primera fila contiene los nombres de las columnas.")
        st.markdown("- Selecciona la hoja que contiene los registros botánicos.")
        st.markdown("- Conserva una copia de seguridad de tu archivo original.")

if uploaded_file is None:
    st.info("**Esperando un archivo Excel.** Cárgalo en el recuadro para comenzar la validación.")
    st.markdown(
        '<div class="flora-footer">Flora del Ecuador · Plant Tickets · Etiquetas botánicas</div>',
        unsafe_allow_html=True,
    )
    st.stop()

file_bytes = uploaded_file.getvalue()
file_digest = hashlib.sha256(file_bytes).hexdigest()

try:
    excel_file = pd.ExcelFile(uploaded_file)
    sheet_names = excel_file.sheet_names
    excel_file.close()
    if not sheet_names:
        st.error("El archivo no contiene hojas de cálculo.")
        st.stop()
except Exception as exc:
    st.error(f"No se pudo abrir el archivo Excel: {exc}")
    st.stop()

default_sheet = "formato" if "formato" in sheet_names else sheet_names[0]
selected_sheet = st.selectbox(
    "Hoja que contiene los registros",
    options=sheet_names,
    index=sheet_names.index(default_sheet),
)

signature = (uploaded_file.name, file_digest, selected_sheet)
if st.session_state.get("source_signature") != signature:
    st.session_state["source_signature"] = signature
    st.session_state["pdf_bytes"] = None
    st.session_state["pdf_name"] = None

file_meta_cols = st.columns([1.5, 1, 1])
with file_meta_cols[0]:
    st.markdown(f"**Archivo seleccionado**  \n`{uploaded_file.name}`")
with file_meta_cols[1]:
    st.markdown(f"**Tamaño**  \n{uploaded_file.size / 1024:,.1f} KB")
with file_meta_cols[2]:
    st.markdown(f"**Hoja**  \n`{selected_sheet}`")

# ---------------------------------------------------------------------------
# Paso 2: validación
# ---------------------------------------------------------------------------
st.divider()
st.markdown('<div class="flora-section-kicker">PASO 02</div>', unsafe_allow_html=True)
st.markdown('<div class="flora-section-title">Revisa la calidad de los datos</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="flora-section-help">La validación comprueba la estructura y los campos requeridos antes de crear las etiquetas.</div>',
    unsafe_allow_html=True,
)

with st.spinner("Revisando el archivo y validando los registros…"):
    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "base_datos.xlsx"
            input_path.write_bytes(file_bytes)
            validation = validate_file(
                file_path=input_path,
                sheet_name=selected_sheet,
                verbose=False,
            )
    except Exception as exc:
        st.error(f"Se produjo un error durante la validación: {exc}")
        st.stop()

errors = validation.get("errors", [])
warnings = validation.get("warnings", [])
df = validation.get("data")

if errors:
    with st.container(border=True):
        st.error(f"Se encontraron {len(errors)} error(es) que requieren atención.")
        for error in errors:
            st.markdown(f"- {error}")

if warnings:
    with st.expander(f"⚠️ Revisar advertencias · {len(warnings)}", expanded=bool(errors)):
        for warning in warnings:
            st.warning(str(warning))

if not validation.get("ok", False):
    st.warning("Corrige los errores indicados en tu archivo y vuelve a cargarlo para continuar.")
    st.stop()

if df is None or df.empty:
    st.error("La validación no devolvió registros para generar etiquetas.")
    st.stop()

metric_cols = st.columns(3, gap="medium")
with metric_cols[0]:
    st.metric("Registros validados", f"{len(df):,}")
with metric_cols[1]:
    st.metric("Errores críticos", f"{len(errors):,}", delta="Sin errores" if not errors else None)
with metric_cols[2]:
    st.metric("Advertencias", f"{len(warnings):,}")

st.success("Validación completada. Los datos pueden pasar a la generación de etiquetas.")

with st.expander("Explorar vista previa de los registros", expanded=False):
    preview_count = min(10, len(df))
    st.dataframe(df.head(preview_count), use_container_width=True, hide_index=True)
    st.caption(f"Mostrando {preview_count:,} de {len(df):,} registros.")

# ---------------------------------------------------------------------------
# Paso 3: generación y descarga PDF
# ---------------------------------------------------------------------------
st.divider()
st.markdown('<div class="flora-section-kicker">PASO 03</div>', unsafe_allow_html=True)
st.markdown('<div class="flora-section-title">Genera tus etiquetas</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="flora-section-help">Se conserva el diseño del generador actual: cuatro etiquetas por hoja A4 horizontal.</div>',
    unsafe_allow_html=True,
)

pdf_col, pdf_info_col = st.columns([1.15, 1], gap="large")
with pdf_col:
    with st.container(border=True):
        st.markdown("**Documento de salida**")
        st.markdown("📄  `ETIQUETAS_A4.pdf`")
        st.caption(f"{len(df):,} registros · {((len(df) + 3) // 4):,} página(s) A4 estimadas")
        if st.button("Generar PDF", type="primary", use_container_width=True):
            try:
                with tempfile.TemporaryDirectory() as temp_dir:
                    output_path = Path(temp_dir) / "ETIQUETAS_A4.pdf"
                    with st.spinner("Preparando las etiquetas PDF…"):
                        generate_pdf(df, output_file=output_path)
                    if not output_path.exists():
                        raise FileNotFoundError("El generador no creó el archivo PDF esperado.")
                    pdf_bytes = output_path.read_bytes()
                safe_stem = re.sub(r"[^A-Za-z0-9_-]+", "_", Path(uploaded_file.name).stem).strip("_")
                output_name = f"Etiquetas_{safe_stem or 'Flora_Ecuador'}.pdf"
                st.session_state["pdf_bytes"] = pdf_bytes
                st.session_state["pdf_name"] = output_name
                st.session_state["pdf_signature"] = signature
                st.success("PDF generado correctamente.")
            except Exception as exc:
                st.error(f"No se pudo generar el PDF: {exc}")

with pdf_info_col:
    with st.container(border=True):
        st.markdown("**Antes de imprimir**")
        st.markdown("- Revisa una muestra de las etiquetas.")
        st.markdown("- Imprime al 100 % de escala, sin ajustar a página.")
        st.markdown("- Verifica dimensiones y márgenes con una impresión de prueba.")

if st.session_state.get("pdf_bytes") and st.session_state.get("pdf_signature") == signature:
    st.download_button(
        label="⬇ Descargar PDF de etiquetas",
        data=st.session_state["pdf_bytes"],
        file_name=st.session_state["pdf_name"],
        mime="application/pdf",
        type="primary",
        use_container_width=True,
    )

st.markdown(
    '<div class="flora-footer">Flora del Ecuador · Plant Tickets · Herramienta de apoyo para colecciones botánicas</div>',
    unsafe_allow_html=True,
)
