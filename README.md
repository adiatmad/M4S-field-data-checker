# M4S Field Data Checker

**Finds the survey records that need a second look, before the data goes into a report or a map.**

Made for the M4S seagrass survey in Metinaro, Timor-Leste. The survey team used it on real KoboToolbox data: enumerators got its reports, and records were corrected because of them. It is a small tool that was used a few times, not a finished product.

[Open the app](https://adiatmad.github.io/M4S-field-data-checker/) · [User guide](USER_GUIDE.md)

## What it does

1. You choose the Kobo export, as .xlsx or .csv (UTF-8), with labels in Tetum or English.
2. It says how many records need a look, for each enumerator.
3. You download one Excel report for each enumerator, with the row in Excel, the photo link, and a message in Tetum where we have a translation.

It checks locations, species and cover, missing answers and photos, impossible times and percentages, repeated records, and the spelling of names. These rules belong to the M4S project. For any other survey there is a second, general check for CSV files. It finds empty cells, repeated rows and unusual numbers.

## What happens to my data?

| | [Browser version](https://adiatmad.github.io/M4S-field-data-checker/) | [Streamlit version](https://m4s-field-data-checker.streamlit.app/) |
|---|---|---|
| Where your file goes | Nowhere. It stays on your device | To a server in the United States |
| First visit | Downloads about 35 MB | Downloads less |
| After 12 hours without visitors | Always there | Asleep. Select the button and wait a minute or two |
| Best for | Normal use, and files with names or phone numbers | A slow connection or an old phone |

Both run the same code. The browser version uses [stlite](https://github.com/whitphx/stlite), which runs Python and Streamlit inside the browser.

Neither version saves your file. Your file never changes. Corrected names are only in the clean copy, and each correction is listed.

## Names that look alike

Domingos and Domingas are two people. The app corrects only capitals, spaces and word order in the names of enumerators. For other similar names it asks you, and both names keep their own report until you decide. Before 24 December 2026 it made one person out of names that were at least 85% alike, so check older reports if your team has such names.

The general CSV check keeps CSV values as text during checks, so an identifier like `0012` is not silently changed to `12`. It does not automatically correct your original CSV. The M4S-specific command-line workflow can make a limited set of documented corrections; it also keeps a raw copy and correction log in its output.

**Important:** A result with no findings means only that the checks you ran did not report a problem. It does not prove that every answer is correct.

## Run it on your own computer

Most people don't need this. Use the browser version above. For your own copy you need Python.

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
- **Protect field data.** Use the browser version for real survey data. The Streamlit version sends the file to a server, so check first that your project allows that. Never commit real survey exports, credentials, or personal information to this repository.

## For developers and advanced users

- `index.html`: the browser version for GitHub Pages. It lists every .py file that the app needs, so add new files there. A test checks the list.
- `m4s_app.py`: the screen. It has no checks of its own.
- `m4s_seagrass_qa.py`: all M4S checks, also for the command line.
- `kobo_csv_quality_app.py` and `kobo_csv_quality.py`: the general check, its screen and its functions.
- `csv_contract.py`: optional checks based on rules explicitly provided in a JSON contract. It does not infer survey meaning or implement all XLSForm logic.

Read [docs/SPEC.md](docs/SPEC.md), [docs/VALIDATION_RULES.md](docs/VALIDATION_RULES.md), the [Loop and Graph contract](docs/LOOP_GRAPH_CONTRACT.md), and the [UI/UX guidelines](docs/UI_UX_GUIDELINES.md) for implementation details and validation behavior.
