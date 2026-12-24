import io
import zipfile
from datetime import datetime, timezone, timedelta

import pandas as pd
from openpyxl import load_workbook

from dataframe_exports import dataframe_to_xlsx
from enumerator_raw_exports import enumerator_raw_data_zip
from enumerator_reports import enumerator_error_workbook, enumerator_error_zip


def test_xlsx_export_preserves_timezone_aware_timestamps_as_iso_text():
    frame = pd.DataFrame({
        "submission_time": pd.to_datetime([
            "2026-10-20T06:30:00+00:00",
            "2026-10-20T13:30:00+07:00",
        ], utc=True),
    })

    workbook = load_workbook(io.BytesIO(dataframe_to_xlsx(frame)), data_only=True)
    sheet = workbook["Data"]

    assert sheet["A2"].value == "2026-10-20T06:30:00+00:00"
    assert sheet["A3"].value == "2026-10-20T06:30:00+00:00"


def test_xlsx_export_handles_timezone_values_inside_mixed_object_column():
    frame = pd.DataFrame({
        "identifier": [670, "_670__76394171"],
        "timestamp": [
            datetime(2026, 10, 20, 13, 0, tzinfo=timezone(timedelta(hours=7))),
            "not a timestamp",
        ],
    }, dtype=object)

    workbook = load_workbook(io.BytesIO(dataframe_to_xlsx(frame)), data_only=True)
    sheet = workbook["Data"]

    assert sheet["A2"].value == 670
    assert sheet["A3"].value == "_670__76394171"
    assert sheet["B2"].value == "2026-10-20T13:00:00+07:00"
    assert sheet["B3"].value == "not a timestamp"


def test_xlsx_export_keeps_filters_and_frozen_header():
    frame = pd.DataFrame({"identifier": ["a"], "value": [1]})

    workbook = load_workbook(io.BytesIO(dataframe_to_xlsx(frame, sheet_name="QA issues")))
    sheet = workbook["QA issues"]

    assert sheet.freeze_panes == "A2"
    assert sheet.auto_filter.ref == "A1:B2"


def test_every_excel_download_keeps_text_as_text():
    """A comment such as =1+1 is an answer, not a formula. Excel can't store control characters at all."""
    comments = ["=1+1", '=HYPERLINK("http://example.invalid")', "pasted\x0bfrom Word", "+670 7712"]
    frame = pd.DataFrame({"Collector Name": "Ana", "=note": comments})
    issues = pd.DataFrame([{"row_index": i, "uuid": None, "category": "logic", "field": "note", "severity": "error", "message": text}
                           for i, text in enumerate(comments)])
    zipped = [zipfile.ZipFile(io.BytesIO(z)) for z in (enumerator_error_zip(frame, issues), enumerator_raw_data_zip(frame, issues))]
    books = [dataframe_to_xlsx(frame), enumerator_error_workbook(frame, issues), *(z.read(n) for z in zipped for n in z.namelist() if n.endswith(".xlsx"))]
    assert len(books) == 4
    for book in books:
        cells = [c for sheet in load_workbook(io.BytesIO(book)) for row in sheet for c in row]
        assert not [c.value for c in cells if c.data_type == "f"]
        assert any("=1+1" in str(c.value) for c in cells) and any("pastedfrom Word" in str(c.value) for c in cells)
