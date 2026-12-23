# M4S Field Data Checker

**Finds the survey records that need a second look, before the data goes into a report or a map.**

Made for the M4S seagrass survey in Metinaro, Timor-Leste. The survey team used it on real KoboToolbox data: enumerators got its reports, and records were corrected because of them. It is a small tool that was used a few times, not a finished product.

[Open the app](https://m4s-field-data-checker.streamlit.app/) · [User guide](USER_GUIDE.md)

## What it does

1. You choose the Kobo export, as .xlsx or .csv, with labels in Tetum or English.
2. It says how many records need a look, for each enumerator.
3. You download one Excel report for each enumerator, with the row in Excel, the photo link, and a message in Tetum where we have a translation.

It checks locations, species and cover, missing answers and photos, impossible times and percentages, repeated records, and the spelling of names. These rules belong to the M4S project. For any other survey there is a second, general check for CSV files. It finds empty cells, repeated rows and unusual numbers.

## What happens to my data?

The app reads your file, checks it and doesn't save it. Your file never changes. Corrected names are only in the clean copy, and each correction is listed.

The general CSV check keeps CSV values as text during checks, so an identifier like `0012` is not silently changed to `12`. It does not automatically correct your original CSV. The M4S-specific command-line workflow can make a limited set of documented corrections; it also keeps a raw copy and correction log in its output.

**Important:** A result with no findings means only that the checks you ran did not report a problem. It does not prove that every answer is correct.

## How to run the app

If your team already provides a hosted version, follow their instructions and check how your data is handled before uploading it. Otherwise, you can run the app on your own computer.

You will need Python installed.

1. Download or clone this repository.
2. Open a terminal in the project folder.
3. Create and activate a Python environment, then install the required packages.
4. Start the app with the command below.

```bash
python -m venv .venv
# Windows:
.venv/Scripts/Activate.ps1
# macOS/Linux:
source .venv/bin/activate

python -m pip install -r requirements.txt
streamlit run m4s_app.py
```

The app opens in your browser. 

For the standalone generic CSV checker, you can also run:

```bash
streamlit run kobo_csv_quality_app.py
```

## Optional: Run the M4S checks from the command line

This is for users who are comfortable using a terminal or need to process a file in a repeatable batch workflow:

```bash
python3 m4s_seagrass_qa.py raw_export.xlsx
```

By default, the results are written to an `output/` folder. You can choose another output folder as the second argument.

## Important limits

- **This tool supports review; it does not replace your survey form or field protocol.** For complete checks of required answers, skip logic, choices, and repeat groups, the matching KoboToolbox XLSForm or another authoritative schema may be needed.
- **Do not accept a flag blindly.** Check the original record and the survey context before deciding what to change.
- **Unusual values are not automatically errors.** An outlier may be a genuine observation. Similar-text suggestions can also be false positives; they are opt-in review aids, not automatic corrections.
- **Survey-specific rules need evidence.** Ecological thresholds and species rules should match the approved M4S protocol. Species cover is compared with Epicover using a 5-percentage-point tolerance; confirm this tolerance and the meaning of Epicover against the current field protocol before treating the check as authoritative.
- **Protect field data.** The apps process uploaded files on the server where they run. Running locally keeps processing on your computer; before using a hosted version, confirm its access controls, retention, and data-protection arrangements. Never commit real survey exports, credentials, or personal information to this repository.

## For developers and advanced users

- `m4s_app.py`: the screen. It has no checks of its own.
- `m4s_seagrass_qa.py`: all M4S checks, also for the command line.
- `kobo_csv_quality_app.py` and `kobo_csv_quality.py`: the general check, its screen and its functions.
- `csv_contract.py`: optional checks based on rules explicitly provided in a JSON contract. It does not infer survey meaning or implement all XLSForm logic.

Read [docs/SPEC.md](docs/SPEC.md), [docs/VALIDATION_RULES.md](docs/VALIDATION_RULES.md), the [Loop and Graph contract](docs/LOOP_GRAPH_CONTRACT.md), and the [UI/UX guidelines](docs/UI_UX_GUIDELINES.md) for implementation details and validation behavior.
