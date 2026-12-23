"""The general check for any Kobo CSV. Runs alone, or as the second screen of m4s_app.py."""
from __future__ import annotations

import json
import pathlib
import sys

import streamlit as st

from dataframe_exports import dataframe_to_xlsx
from kobo_csv_quality import QualityCheckError, findings_summary, read_csv_bytes, run_quality_checks

IN_BROWSER = sys.platform == "emscripten"
PRIVACY = ("Your file stays on this device. The app runs inside your browser and sends the file nowhere." if IN_BROWSER else
           "Your file is processed on a server in the United States and is not saved. For real survey data, use the "
           "[browser version](https://adiatmad.github.io/M4S-field-data-checker/). There, the file stays on your device.")


def render_generic_csv_checker():
    st.title("Check any Kobo survey")
    st.write("For surveys other than M4S. It finds empty cells, repeated rows and unusual numbers. It doesn't know what your questions mean, so it can't say whether an answer is wrong.")
    st.caption(PRIVACY)
    uploaded_csv = st.file_uploader("Kobo export (.csv)", type=["csv"], key="generic_csv_upload")
    missing_text = st.text_input("Words that mean empty, separated by commas", value=",NA,N/A,NULL,null", key="generic_missing_tokens")
    check_duplicates = st.checkbox("Find rows that are exactly the same", value=True, key="generic_duplicates")
    check_outliers = st.checkbox("Find unusual numbers", value=True, key="generic_outliers")
    check_similar_values = st.checkbox("Suggest spelling variants (nothing is changed)", value=False, key="generic_similar_values")
    contract_file = st.file_uploader("Your own rules (.json, optional)", type=["json"], key="generic_contract")
    contract = None
    if contract_file is not None:
        try:
            contract = json.loads(contract_file.getvalue().decode("utf-8"))
            if not isinstance(contract, dict):
                raise ValueError("The contract root must be a JSON object.")
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
            st.error(f"Invalid validation contract: {exc}")
            st.stop()
    if uploaded_csv is None:
        st.info("Choose a CSV file to start.")
        return
    data = uploaded_csv.getvalue()
    try:
        frame = read_csv_bytes(data)
    except ValueError as exc:
        st.error(str(exc))
        return
    tokens = tuple(token.strip() for token in missing_text.split(","))
    try:
        with st.spinner("Checking CSV structure and values…"):
            findings = run_quality_checks(
                data, uploaded_csv.name, frame,
                missing_tokens=tokens,
                duplicate_rows=check_duplicates,
                outlier_checks=check_outliers,
                similar_text_values=check_similar_values,
                contract=contract,
            )
    except QualityCheckError as exc:
        st.error(f"Quality checks could not complete during {exc.stage}. No partial results are shown. Retry; if the problem persists, report the failure without sharing sensitive survey data.")
        return
    summary = findings_summary(findings)
    a, b, c, d = st.columns(4)
    a.metric("Rows", len(frame))
    b.metric("Columns", len(frame.columns))
    c.metric("Findings", summary["findings"])
    d.metric("Affected rows", summary["affected_rows"])
    st.subheader("Findings")
    if findings.empty:
        st.success("The checks found nothing. That doesn't prove that every answer is right.")
    else:
        categories = st.multiselect("Filter categories", sorted(findings["category"].dropna().unique()), key="generic_categories")
        visible = findings[findings["category"].isin(categories)] if categories else findings
        st.caption(f"Preview: first {min(10, len(visible))} of {len(visible):,} findings. Download the Excel workbook for the complete filtered findings.")
        st.dataframe(visible.head(10), width="stretch", hide_index=True)
        st.download_button("Download findings (.xlsx)", dataframe_to_xlsx(visible, sheet_name="Findings"),
                           file_name="kobo_csv_findings.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    with st.expander("Preview input (first 100 rows)"):
        st.dataframe(frame.head(100), width="stretch", hide_index=True)
    st.download_button("Download input data (.xlsx)", dataframe_to_xlsx(frame, sheet_name="Input data"),
                        file_name=f"{pathlib.Path(uploaded_csv.name).stem}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


if __name__ == "__main__":
    st.set_page_config(page_title="Kobo CSV check", layout="wide")
    render_generic_csv_checker()
