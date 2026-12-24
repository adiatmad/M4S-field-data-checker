"""Runs the screen that people use, with a made-up survey. No real records."""
import io
import zipfile
from pathlib import Path

import openpyxl
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from enumerator_reports import enumerator_error_zip
from m4s_seagrass_qa import SPECIES_LIST, add_qa_columns, correct, load_data, standardize, validate

APP = str(Path(__file__).resolve().parents[1] / "m4s_app.py")


def survey(**changes):
    """Six good records from two enumerators. "changes" maps a column to {record: value}."""
    row = {
        "start": "2026-07-09 08:00:00", "end": "2026-07-09 08:20:00", "Naran Koletor": "Ana Test", "Data no Horas": "2026-07-09 08:00:00",
        "Postu Administrativu": "Metinaro", "Suku": "Sabuli", "_GPS Lokal_latitude": -8.5197, "_GPS Lokal_longitude": 125.7175, "_GPS Lokal_precision": 4.0,
        "Numeru Tranjektu": 1, "Prezensa Du'ut tasi (Seagrass)": "Sim", "General Condition": "Diak", "Persentajen Epicover (%) ": 20,
        "Persentajen (Ho) Halophila ovalis  (%)": 20, "Foto Quadrante_URL": "https://example.invalid/a.jpg",
        **{f"Espesie du'ut tasi (seagrass) ne'ebe prezensa iha Quadrante/{s}": int(s == "Halophila ovalis") for s in SPECIES_LIST},
    }
    frame = pd.DataFrame([{**row, "Numeru Quadrante": i + 1, "_GPS Lokal_latitude": -8.5197 + i / 1e5, "_uuid": f"u{i}",
                           "Naran Koletor": "Ana Test" if i < 3 else "Beto Contoh"} for i in range(6)])
    for column, values in changes.items():
        frame[column] = frame[column].astype(object)
        for index, value in values.items():
            frame.loc[index, column] = value
    return frame


PROBLEMS = {
    "Foto Quadrante_URL": {0: None}, "end": {1: "2026-07-09 07:00:00"}, "Numeru Quadrante": {2: None},
    "_GPS Lokal_precision": {3: 45.0}, "_GPS Lokal_latitude": {4: 125.7175}, "_GPS Lokal_longitude": {4: -8.5197},
}


def as_file(frame, kind):
    buffer = io.BytesIO()
    if kind == "xlsx":
        frame.to_excel(buffer, index=False)
    else:
        frame.to_csv(buffer, index=False, sep=kind, encoding="utf-8-sig")
    return buffer.getvalue()


def check(tmp_path, frame, kind="xlsx"):
    path = tmp_path / ("survey.xlsx" if kind == "xlsx" else "survey.csv")
    path.write_bytes(as_file(frame, kind))
    raw, working = load_data(path)
    working = standardize(working)
    return raw, working, validate(working)


@pytest.mark.parametrize("kind", ["xlsx", ";", ","])
def test_good_survey_has_no_problems_in_any_format(tmp_path, kind):
    assert check(tmp_path, survey(), kind)[2].empty


def test_every_problem_reaches_the_message_column(tmp_path):
    raw, _, issues = check(tmp_path, survey(**PROBLEMS))
    messages = add_qa_columns(raw, issues)["Message"]
    assert set(issues["row_index"]) == {0, 1, 2, 3, 4}
    assert [bool(m) for m in messages] == [True] * 5 + [False]
    for _, issue in issues[issues["category"].isin(["photo", "logic"])].iterrows():
        assert issue["message"] in messages[issue["row_index"]]


def test_swapped_coordinates_say_so(tmp_path):
    issues = check(tmp_path, survey(**PROBLEMS))[2]
    message = issues[issues["row_index"] == 4]["message"].tolist()
    assert message == ["Latitude 125.718 and longitude -8.5197 are not possible. They may be swapped."]


def test_precision_zero_is_a_warning_and_thirty_is_not_zero(tmp_path):
    raw, _, issues = check(tmp_path, survey(**{"_GPS Lokal_precision": {0: 0.0, 1: 30.0}}))
    assert issues["severity"].tolist() == ["warning", "error"]
    assert add_qa_columns(raw, issues)["qa_gps_precision_0"].tolist() == ["Yes", "", "", "", "", ""]


def test_reports_name_the_row_in_excel(tmp_path):
    raw, working, issues = check(tmp_path, survey(**{"Foto Quadrante_URL": {4: None}}))
    with zipfile.ZipFile(io.BytesIO(enumerator_error_zip(working, issues))) as archive:
        sheet = openpyxl.load_workbook(io.BytesIO(archive.read(archive.namelist()[0]))).active
    assert (sheet["A1"].value, sheet["A2"].value) == ("Row in Excel", 6)
    # The same row of the file they uploaded has the record with the missing photo.
    book = openpyxl.load_workbook(io.BytesIO(as_file(survey(**{"Foto Quadrante_URL": {4: None}}), "xlsx"))).active
    photo = [cell.value for cell in book[1]].index("Foto Quadrante_URL")
    assert book[6][photo].value is None and book[5][photo].value


def upload(frame, kind="xlsx"):
    app = AppTest.from_file(APP, default_timeout=60).run()
    app.file_uploader[0].upload("survey." + ("xlsx" if kind == "xlsx" else "csv"), as_file(frame, kind), "application/octet-stream").run()
    assert not app.exception
    return app


def test_start_explains_what_to_do():
    app = AppTest.from_file(APP, default_timeout=60).run()
    assert not app.exception and "Downloads" in app.markdown[1].value


def test_screen_counts_the_records_and_offers_the_reports():
    app = upload(survey(**PROBLEMS))
    assert app.header[0].value == "5 of 6 records need a look"
    assert app.download_button[0].label == "Reports for the enumerators (.zip)"
    people = app.dataframe[0].value
    assert people[["Enumerator", "Records", "To check"]].values.tolist() == [["Ana Test", 3, 3], ["Beto Contoh", 3, 2]]
    table = app.dataframe[1].value
    assert set(table["Row in Excel"]) == {2, 3, 4, 5, 6}
    app.multiselect[0].select("Beto Contoh").run()
    assert set(app.dataframe[1].value["Row in Excel"]) == {5, 6}


def test_clean_survey_and_wrong_file():
    assert upload(survey(), ";").header[0].value == "No problems found in 6 records"
    wrong = upload(pd.DataFrame({"a": [1]}))
    assert "doesn’t look like an M4S survey export" in wrong.error[0].value and not wrong.header


def test_the_general_check_is_second():
    app = AppTest.from_file(APP, default_timeout=60).run()
    app.sidebar.radio[0].set_value("Another Kobo survey").run()
    assert not app.exception and app.title[0].value == "Check any Kobo survey"


def test_a_number_instead_of_a_name_does_not_stop_the_check():
    upload = as_file(survey(**{**PROBLEMS, "Naran Koletor": {0: 12, 1: 12.0}}), "xlsx")
    app = AppTest.from_file(APP, default_timeout=60).run()
    app.file_uploader[0].upload("survey.xlsx", upload, "application/octet-stream").run()
    assert not app.exception and not app.error
    assert "12" in next(m for m in app.multiselect if m.label == "Enumerator").options


def test_commas_inside_the_questions_do_not_hide_the_semicolons(tmp_path):
    frame = survey()
    for i in range(3):
        frame[f"Extra question {i}, " + "with, many, commas, " * 12] = 1
    raw, _, issues = check(tmp_path, frame, ";")
    assert issues.empty and len(raw.columns) == len(frame.columns)


def test_a_csv_with_another_encoding_says_what_to_do(tmp_path):
    path = tmp_path / "survey.csv"
    path.write_bytes(survey(**{"Naran Koletor": {0: "José"}}).to_csv(index=False).encode("cp1252"))
    with pytest.raises(ValueError, match="CSV UTF-8"):
        load_data(path)


def test_two_people_with_similar_names_stay_two_people():
    """Domingos and Domingas are two names. One report for both would give one person the mistakes of the other."""
    names = {i: "Domingos Alves" if i < 2 else "Domingas Alves" for i in range(6)}
    app = AppTest.from_file(APP, default_timeout=60).run()
    app.file_uploader[0].upload("survey.xlsx", as_file(survey(**{**PROBLEMS, "Naran Koletor": names}), "xlsx"), "application/octet-stream").run()
    assert not app.exception
    assert next(m for m in app.multiselect if m.label == "Enumerator").options == ["Domingas Alves", "Domingos Alves"]
    assert any("Domin" in c.label and "becomes" in c.label for c in app.checkbox)
    assert any("1 to decide" in e.label for e in app.expander)


def test_capitals_spaces_and_underscores_are_still_corrected():
    names = {0: "maria_soares", 1: "Maria  Soares", 2: "MARIA SOARES", 3: "Maria Soares", 4: "Maria Soares", 5: "Maria Soares"}
    frame = standardize(survey(**{"Naran Koletor": names}).rename(columns={"Naran Koletor": "Collector Name"}).assign(**{"Administration Post": "Metinaro", "Village": "Sabuli"}))
    assert set(correct(frame)[0]["Collector Name"]) == {"Maria Soares"}
