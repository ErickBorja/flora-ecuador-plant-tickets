from pathlib import Path

import pandas as pd

from pdf_tickets import generate_pdf
from validate_data import EXPECTED_COLUMNS, REQUIRED_FIELDS, validate_file


def sample_dataframe():
    row = {column: "" for column in EXPECTED_COLUMNS}
    row.update({
        "codigoMuseo": "QCA",
        "prefijo": "A",
        "numeroCampo": "TEST-001",
        "sufijo": "B",
        "familia": "Orchidaceae",
        "genero": "Pleurothallis",
        "fechaInicioColeccion": "2024-01-15",
        "fechaFinColeccion": "2024-01-15",
        "fechaDeterminacion": "2024-01-20",
        "colectorPrincipal": "Colector de prueba",
        "pais": "Ecuador",
        "provincia": "Pichincha",
        "canton": "Quito",
        "notas": "Registro sintético para prueba",
        "especie": "testiana",
        "autor": "A. Ejemplo",
        "latitud": -0.18,
        "longitud": -78.47,
        "coColectores": "",
    })
    return pd.DataFrame([row])


def test_synthetic_workbook_validates_and_generates_pdf(tmp_path: Path):
    source = tmp_path / "sample.xlsx"
    output = tmp_path / "sample.pdf"
    sample_dataframe().to_excel(source, sheet_name="formato", index=False)

    result = validate_file(
        file_path=source,
        sheet_name="formato",
        verbose=False,
    )

    assert result["ok"], result["errors"]
    assert len(result["data"]) == 1

    generate_pdf(result["data"], output_file=output)

    assert output.exists()
    assert output.stat().st_size > 1000
    assert output.read_bytes().startswith(b"%PDF")


def test_required_fields_are_defined():
    assert "familia" in REQUIRED_FIELDS
    assert "genero" in REQUIRED_FIELDS
    assert "numeroCampo" in REQUIRED_FIELDS
