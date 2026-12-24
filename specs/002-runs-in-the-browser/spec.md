# Specification: the check runs inside the browser

**Created**: 2026-12-23
**Status**: Waiting for the owner. Merging it means he agrees.

## Why

The survey file has names of enumerators, locations and photo links. On Streamlit it goes to a server in the United States. The [constitution](../../.specify/memory/constitution.md) says to treat survey files as sensitive and not to upload them elsewhere. The app also sleeps after 12 hours without visitors, and field days are further apart than that.

## Options

| Option | Verdict |
|---|---|
| Stay on Streamlit only | Works, but files go to a server in the United States and the app sleeps after 12 hours |
| Another server (Hugging Face, Render and others) | Moves the same problem to another server |
| Write it again in JavaScript | Smallest download, but every check must be built and tested a second time |
| **Same Python code inside the browser, on GitHub Pages** | **Chosen.** Files stay on the device, nothing sleeps, no code is written twice |

## Requirements

- **FR-001** The file that a person opens MUST NOT leave the device. The page MUST tell the browser to block connections to other sites.
- **FR-002** Both versions MUST run the same code and give the same result.
- **FR-003** While loading, the page MUST say how much it downloads. If loading fails, it MUST say so and offer the Streamlit version.
- **FR-004** The versions of all downloaded parts MUST be fixed, so that a change elsewhere can't break the app.
- **FR-005** It MUST need no build step. Changing a .py file on GitHub is enough.
- **FR-006** Packages that can't run in a browser MUST be replaced without changing a result.
- **FR-007** The general check MUST read the CSV that KoboToolbox writes, with ; between the columns.

## The price

- The first visit downloads about 35 MB. That is slow on a weak connection.
- Old phones with little memory may fail. We did not test one.
- The app depends on stlite, a project kept mostly by one developer. The Streamlit version stays as a way back.

## Plan

One new file, `index.html`, loads stlite 1.14.0 from jsDelivr and the .py files from this repository. GitHub Pages serves the main branch.

- [x] `similarity.py` instead of rapidfuzz. 80,000 comparisons gave the same numbers
- [x] Remove pandera, which accepted every value, and frictionless, which did three simple checks
- [x] Read CSV files with ; in the general check
- [x] Run the app inside a browser, from upload to download
- [x] Block connections to other sites, and test that with a request
- [x] Loading and error messages
- [x] Test that `index.html` lists every file
- [x] README
- [ ] Turn on GitHub Pages (after the merge)
- [ ] Open the live page on a real phone, on a slow connection
