"""Screen for the M4S seagrass survey check. The checks are in m4s_seagrass_qa.py."""
import pathlib
import tempfile

import pandas as pd
import streamlit as st

from correction_review import apply_approved_corrections, suggest_corrections
from dataframe_exports import dataframe_to_xlsx
from enumerator_raw_exports import enumerator_raw_data_zip
from enumerator_reports import enumerator_error_workbook, enumerator_error_zip
from kobo_csv_quality_app import PRIVACY, render_generic_csv_checker
from m4s_seagrass_qa import (ENUMERATOR_MATCH_THRESHOLD, GEO_MATCH_THRESHOLD, SIMILAR_NAME_THRESHOLD, add_qa_columns, correct,
                             generate_qa_report, load_data, standardize, validate)
from qa_message_localization import localize_qa_issue_messages

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
KINDS = {
    "gps": "Location", "species": "Species", "condition": "Condition", "coverage_mismatch": "Cover total",
    "percent": "Percentage", "photo": "Photo", "duplicate": "Repeated record", "logic": "Missing or impossible",
    "numeric": "Not a number", "text_formatting": "Spelling", "schema": "Missing column",
}


def records_to_check(clean, issues):
    """One line for each problem, with what a person needs to find the record."""
    rows = clean.reindex(issues["row_index"])
    column = lambda name: rows[name].to_numpy() if name in rows else None
    return pd.DataFrame({
        "Row in Excel": [i + 2 if pd.notna(i) else None for i in issues["row_index"]],
        "Enumerator": column("Collector Name"), "Transect": column("Transect Number"), "Quadrat": column("Quadrat Number"),
        "Kind": [KINDS.get(c, str(c).replace("_", " ").capitalize()) for c in issues["category"]],
        "Severity": issues["severity"].str.capitalize().to_numpy(), "Problem": issues["message"].to_numpy(),
        "Photo": column("Quadrat Photo_URL"),
    }).sort_values("Row in Excel", kind="stable")


def per_enumerator(clean, table):
    """How many records of each enumerator need a look, the most first."""
    everyone = clean["Collector Name"].fillna("No name").value_counts().rename("Records")
    named = table.assign(Enumerator=table["Enumerator"].fillna("No name"))
    out = pd.DataFrame(everyone)
    out["To check"] = named.groupby("Enumerator")["Row in Excel"].nunique()
    for severity, title in (("Error", "Errors"), ("Warning", "Warnings")):
        out[title] = named[named["Severity"] == severity].groupby("Enumerator").size()
    out = out.fillna(0).astype(int).rename_axis("Enumerator").reset_index()
    return out.sort_values(["To check", "Enumerator"], ascending=[False, True])


def run_checks(uploaded, name_limit, place_limit):
    """Stops with a message that names the step, never with half a result or a traceback."""
    step = "reading the file"
    try:
        raw, df = load_data(uploaded)
        step = "reading the values"
        df = standardize(df)
        step = "checking the records"
        issues = validate(df)
        flagged = add_qa_columns(raw, issues)
        step = "correcting names"
        clean, log = correct(df, enumerator_match_threshold=name_limit, geography_match_threshold=place_limit)
    except ValueError as error:
        if step == "reading the file":
            st.error(f"This file doesn’t look like an M4S survey export. {error}")
            st.stop()
        st.error(f"The check stopped while {step}. There are no results. Your file was not changed.")
        st.stop()
    except Exception:
        st.error(f"The check stopped while {step}. There are no results. Your file was not changed. "
                 "Download it from Kobo again and retry. If you report the problem, don’t send survey data.")
        st.stop()
    return raw, df, issues, flagged, clean, log


def show_corrections(clean, log, proposals):
    st.caption("Only the clean copy has these changes. Your file stays as it is.")
    if log.empty:
        st.write("Nothing was corrected.")
    else:
        counted = log.groupby(["field", "before", "after"], dropna=False).size().rename("Records").reset_index()
        st.dataframe(counted.rename(columns={"field": "Field", "before": "Before", "after": "After"}), width="stretch", hide_index=True)
    if proposals.empty:
        return
    st.markdown("**Decide yourself**")
    st.write("Two similar names can be two people. Select only the changes you are sure about to get your own copy. The reports still show both names.")
    chosen = [int(p["proposal_id"]) for _, p in proposals.iterrows() if st.checkbox(
        f"{p['field']}: “{p['current_value']}” becomes “{p['suggested_value']}” ({p['affected_rows']} records)", key=f"change_{int(p['proposal_id'])}")]
    if chosen:
        reviewed, approved = apply_approved_corrections(clean, proposals, chosen)
        st.download_button("Download the data with these changes (.xlsx)", dataframe_to_xlsx(reviewed, sheet_name="Reviewed dataset"), "m4s_corrected_reviewed.xlsx", XLSX)
        st.download_button("Download the list of these changes (.xlsx)", dataframe_to_xlsx(approved, sheet_name="Approved corrections"), "m4s_approved_correction_log.xlsx", XLSX)


def report_text(clean, issues, log):
    with tempfile.TemporaryDirectory(prefix="m4s_qa_") as folder:
        target = pathlib.Path(folder) / "qa_report.md"
        generate_qa_report(clean, issues, log, target)
        return target.read_text(encoding="utf-8")


def render_m4s():
    st.title("Check M4S seagrass survey data")
    st.write("Find the records that need a second look, before the data goes into a report or a map.")
    uploaded = st.file_uploader("Kobo export of the M4S survey (.xlsx or .csv)", type=["xlsx", "csv"])
    if uploaded is None:
        st.markdown("1. In KoboToolbox, open the project, then **Data** and **Downloads**.\n"
                    "2. Export as XLS or CSV, with the labels in Tetum or English.\n"
                    "3. Choose the file here. You get one report for each enumerator.")
        st.caption(PRIVACY)
        return

    with st.sidebar.expander("How strict to be with names"):
        name_limit = st.slider("Enumerator names", 80, 100, ENUMERATOR_MATCH_THRESHOLD, help="100 corrects only capitals, spaces and word order. With a lower number, names that are this similar become one person, also in the reports.")
        place_limit = st.slider("Places", 80, 100, GEO_MATCH_THRESHOLD, help="Place names at least this similar are corrected.")
    with st.spinner("Checking the records…"):
        raw, df, issues, flagged, clean, log = run_checks(uploaded, name_limit, place_limit)
    shown = localize_qa_issue_messages(issues)
    table = records_to_check(clean, shown)
    count = issues["row_index"].nunique()

    if not len(issues):
        st.header(f"No problems found in {len(clean)} records")
        st.write("The checks found nothing. That doesn’t prove that every answer is right.")
    else:
        st.header(f"{count} of {len(clean)} records need a look")
        options = dict(include_gps_accuracy=True, include_site_distance=True, include_text_formatting=True)
        buttons = st.container()
        people = st.container()
        with st.expander("What goes into the enumerator reports"):
            options["include_gps_accuracy"] = st.checkbox("GPS accuracy", True)
            options["include_site_distance"] = st.checkbox("Points far from the site", True)
            options["include_text_formatting"] = st.checkbox("Spelling and capitals", True)
        left, right = buttons.columns(2)
        left.download_button("Reports for the enumerators (.zip)", enumerator_error_zip(clean, issues, **options), "m4s_enumerator_error_logs.zip", "application/zip", type="primary", width="stretch", help="One Excel file for each enumerator, with photo links and messages in Tetum where we have them.")
        right.download_button("All reports in one Excel file", enumerator_error_workbook(clean, issues, **options), "m4s_enumerator_error_reports.xlsx", XLSX, width="stretch")
        people.dataframe(per_enumerator(clean, table), width="stretch", hide_index=True)

        st.header("Problems")
        st.write("A problem is a reason to look at the record, not proof that it is wrong.")
        a, b, c = st.columns(3)
        who = a.multiselect("Enumerator", sorted(table["Enumerator"].dropna().unique()), placeholder="Everybody")
        kind = b.multiselect("Kind", sorted(table["Kind"].unique()), placeholder="All kinds")
        severity = c.multiselect("Severity", sorted(table["Severity"].unique()), placeholder="Errors and warnings")
        view = table
        for column, wanted in (("Enumerator", who), ("Kind", kind), ("Severity", severity)):
            if wanted:
                view = view[view[column].isin(wanted)]
        st.dataframe(view, width="stretch", hide_index=True, column_config={
            "Problem": st.column_config.TextColumn(width="large"), "Photo": st.column_config.LinkColumn(display_text="Open")})
        st.caption(f"{len(view)} of {len(table)} problems.")

    proposals = suggest_corrections(clean, enumerator_threshold=min(name_limit, SIMILAR_NAME_THRESHOLD), geography_threshold=place_limit)
    with st.expander(f"Corrected names and places ({len(log)})" + (f", {len(proposals)} to decide" if len(proposals) else "")):
        show_corrections(clean, log, proposals)
    with st.expander("More downloads"):
        st.download_button("Original data with a message for each problem (.xlsx)", dataframe_to_xlsx(flagged, sheet_name="Raw data with QA"), "raw_with_qa_flags.xlsx", XLSX)
        st.download_button("Clean copy with corrected names (.xlsx)", dataframe_to_xlsx(clean, sheet_name="Clean dataset"), "clean_dataset.xlsx", XLSX)
        st.download_button("List of problems (.xlsx)", dataframe_to_xlsx(table, sheet_name="Problems"), "qa_issues.xlsx", XLSX)
        st.download_button("List of corrections (.xlsx)", dataframe_to_xlsx(log, sheet_name="Correction log"), "correction_log.xlsx", XLSX)
        st.download_button("Original data for each enumerator, errors only (.zip)", enumerator_raw_data_zip(raw, issues), "m4s_enumerator_raw_data_with_errors.zip", "application/zip")
        st.download_button("Summary (.md)", report_text(clean, shown, log), "qa_report.md")
    st.caption(PRIVACY)


if __name__ == "__main__":
    st.set_page_config(page_title="M4S field data check", layout="wide")
    if st.sidebar.radio("Which survey?", ["M4S seagrass", "Another Kobo survey"]) == "M4S seagrass":
        render_m4s()
    else:
        render_generic_csv_checker()
