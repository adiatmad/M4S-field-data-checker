# Specification: the M4S survey check comes first

**Created**: 2026-12-23
**Status**: Agreed. The owner answered questions first and left the details open.

## Why

The M4S team used this app a few times on real survey data. Reports went to enumerators, and the team corrected data because of them. The owner remembers that it worked, but not what was difficult.

So we used it again with a made-up survey of 180 records and 15 planted mistakes. The rules found 13 of them and corrected the other two (spelling of a name). The screen and the files did not pass that on:

| Problem | Effect |
|---|---|
| "Show only rows with issues" found 5 of 14 problem records | 9 records looked fine |
| The Message column was empty for 7 of 14 problem records | The main download left out missing photos, impossible times, missing quadrat numbers and more |
| "Source row" in the enumerator reports was two lower than the row in Excel | Enumerators opened the wrong record |
| Swapped latitude and longitude read as "8182948 m from the configured site centroid" | Nobody could guess the reason |
| The reports for enumerators were at the bottom, among 12 download buttons | The most useful result was the hardest to find |
| The app had its own copy of the checks. The tests ran on the other copy | The tests said nothing about the app people used |

## User stories

1. **After a field day (P1).** A coordinator uploads the Kobo export and sees how many records need a look, per enumerator. One button gives a report for each enumerator.
2. **Checking one record (P1).** Each problem names the row in Excel, the enumerator, transect and quadrat, and links the photo.
3. **Name corrections (P2).** Corrected spellings are listed before and after. The original file never changes.
4. **Another survey (P3).** The general CSV check stays available, but second.

## Requirements

- **FR-001** Every problem that the checks find MUST appear in the Message column, on the screen and in the reports.
- **FR-002** Row numbers in reports for people MUST be the row in the Excel file.
- **FR-003** The app and the command line MUST use the same checks, and the tests MUST cover them.
- **FR-004** The M4S check MUST accept the Kobo export as .xlsx and as .csv.
- **FR-005** A latitude outside -90 to 90 MUST say that latitude and longitude may be swapped.
- **FR-006** The first screen after an upload MUST show the number of records to check and the button for the enumerator reports.
- **FR-007** Limits, species, places and the Tetum messages stay as they are.

## Success

- All 14 problem records of the test survey have a message and show up on the screen.
- A person who doesn't know the app can download the enumerator reports without scrolling.

## Not included

New ecological rules, a map, and saving results between visits.

## Plan

Python and Streamlit as before, no new package. The checks stay in `m4s_seagrass_qa.py`, the general ones in `kobo_csv_quality.py`. `m4s_app.py` keeps only the screen. `kobo_csv_quality_app.py` holds the general screen for both ways to start it.

- [x] Test: every problem reaches the Message column
- [x] Test: rows in reports match Excel
- [x] Test: swapped coordinates, CSV upload
- [x] Remove the copied checks from the app
- [x] New order of the screen
- [x] README and user guide
