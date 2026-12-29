import json
from io import BytesIO
from pathlib import Path

from odfdo import Container, Document, Table

import odsparsator.odsparsator as parser

DATA = Path(__file__).parent / "data"
FILE_FORMULA = DATA / "formula.ods"
FILE_JSON = DATA / "json.ods"
FILE_MINIMAL = DATA / "minimal.ods"
FILE_USE_CASE = DATA / "use_case.ods"
FILE_RESULT = DATA / "result_formula.json"
FILE_RESULT_M = DATA / "result_formula_m.json"
FILES = (FILE_FORMULA, FILE_JSON, FILE_MINIMAL, FILE_USE_CASE)


def test_run(tmp_path):
    for file in FILES:
        output = tmp_path / (file.stem + "1.json")
        parser.ods_to_json(file, output)
        assert output.is_file()


def test_run_min(tmp_path):
    for file in FILES:
        output = tmp_path / (file.stem + "2.json")
        parser.ods_to_json(file, output, True)
        assert output.is_file()


def test_run_min_styles(tmp_path):
    for file in FILES:
        output = tmp_path / (file.stem + "3.json")
        parser.ods_to_json(file, output, True)
        assert output.is_file()


def test_run_styles(tmp_path):
    for file in FILES:
        output = tmp_path / (file.stem + "4.json")
        parser.ods_to_json(file, output, False, True)
        assert output.is_file()


def test_load_json(tmp_path):
    for file in FILES:
        output = tmp_path / (file.stem + "5.json")
        parser.ods_to_json(file, output)
        with open(output, encoding="utf8") as rfile:
            content = json.load(rfile)
        assert isinstance(content, dict)
        assert isinstance(content["body"], list)


def test_input_types(tmp_path):
    doc = Document("spreadsheet")
    doc.body.clear()
    table = Table("items", width=2, height=1)
    table.set_values([["café", 7]])
    doc.body.append(table)
    path = tmp_path / "données.ods"
    doc.save(path)
    ods_bytes = path.read_bytes()
    expected = {"body": [{"name": "items", "table": [["café", 7]]}]}

    inputs = (
        lambda: str(path),
        lambda: path,
        lambda: str(path).encode("utf8"),
        lambda: BytesIO(ods_bytes),
        lambda: Container(BytesIO(ods_bytes)),
    )
    for i, make_input in enumerate(inputs):
        assert (
            parser.ods_to_python(input_path=make_input(), export_minimal=True)
            == expected
        )
        output = tmp_path / f"input_{i}.json"
        parser.ods_to_json(
            input_path=make_input(), output_path=output, export_minimal=True
        )
        assert json.loads(output.read_text(encoding="utf8")) == expected
