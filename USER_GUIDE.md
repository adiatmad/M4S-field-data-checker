# User guide

For field coordinators and enumerators. You don't need to know Python.

**A problem is a reason to look at the record, not proof that it is wrong.** Compare it with the original KoboToolbox record and the field protocol before you change anything.

## Check the M4S seagrass survey

1. In KoboToolbox, open the project, then **Data** and **Downloads**. Export as XLS or CSV, with the labels in Tetum or English. Keep this file unchanged.
2. Open the app and choose the file.
3. The app says how many records need a look, and shows the number for each enumerator.
4. Select **Reports for the enumerators (.zip)**. It has one Excel file for each enumerator. Prefer one file for everybody? Select **All reports in one Excel file**.
5. Give each enumerator their own report only.

### Find a record

Each problem names the **row in Excel**, the enumerator, the transect, the quadrat and the photo. The row is the row in the file you uploaded. Use the lists above the table to see one enumerator or one kind of problem.

### What the problems mean

| Kind | What the app found | What to do |
|---|---|---|
| Location | No coordinates, a point more than 500 m from the middle of the site, poor GPS accuracy, or coordinates that may be swapped | Check the original record. Never make up coordinates |
| Species | A species is selected without a cover, or has a cover without being selected | Compare both answers with the photo |
| Cover total | The species covers and the Epicover differ by more than 5 points | Add them up again |
| Condition | The general condition is missing | Ask the enumerator |
| Photo | No quadrat photo | Look on the phone |
| Missing or impossible | An empty required answer, a percentage above 100, or an end time before the start | Check the original record |
| Repeated record | The same enumerator, transect, quadrat and day, or the same record twice | Compare both before you remove one |
| Spelling | A word that looks like another word in the survey | Decide which one is right |

The 500 m, the 5 points and the list of species come from the M4S project. Don't use them for another survey.

### Corrected names and places

The app corrects capitals, spaces and word order in the names of enumerators, and clear spelling variants of places, but only in the **clean copy**. Open **Corrected names and places** to see each change.

Two similar names can be two people, such as Domingos and Domingas. Until December 2026 the app made one person out of names that were at least 85 percent alike. Now both keep their own report, and the app lists such names under **Decide yourself**. If they are one person with a typing mistake, correct the name in Kobo, or lower **Enumerator names** in the sidebar.

### More downloads

| File | Use it for |
|---|---|
| Original data with a message for each problem | Correcting the data in Excel |
| Clean copy with corrected names | Analysis, after you have checked the problems |
| List of problems, list of corrections | Your records |
| Original data for each enumerator, errors only | Enumerators who correct their own rows. It has no warnings |
| Summary | A report about the check |

## Check another Kobo survey

Select **Another Kobo survey** on the left and choose a CSV file. This check finds empty cells, repeated rows and unusual numbers. It doesn't know what your questions mean. An unusual number can be right.

## Protect the data

- Use https://adiatmad.github.io/M4S-field-data-checker/. There, the file stays on your device. The Streamlit version processes it on a server in the United States.
- Records can have names, exact places and photos. Share reports only with the people who need them.
- If something goes wrong, send the message on the screen, not the survey file.
