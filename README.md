# Metadata Privacy Scrubber (MVP)

A minimal Python CLI tool that finds and removes identifying metadata from images (`.jpg`, `.jpeg`, `.png`, `.webp`), Word documents (`.docx`), and PDFs (`.pdf`).

## Setup (macOS / Apple Silicon)

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
brew install exiftool
```

### Quick One-Command Run & Evaluation

```bash
bash run_all.sh
```

This sets up `venv` (if missing), installs `requirements.txt`, checks `exiftool`, runs the unit tests, runs `scrubber.py` on a temporary copy of `sample_data/` with timings, cross-checks outputs with `exiftool`, and saves the log to `eval_results.txt`.

## Usage

```bash
# Scan a file or folder (read-only)
python3 scrubber.py scan sample_data/sample_photo.jpg
python3 scrubber.py scan sample_data/

# Clean a file or folder (writes cleaned_<filename>)
python3 scrubber.py clean sample_data/sample_photo.jpg
python3 scrubber.py clean sample_data/
```

## Run Automated Tests

```bash
python3 -m unittest -v
```

## What It Checks & Cleans

- **Images:** Device make/model, lens, body serial number, software, artist, copyright, timestamps, and GPS coordinates. Applies `ImageOps.exif_transpose()` and re-saves upright without EXIF or `info` metadata.
- **Word (`.docx`):** Author, last editor, title, subject, comments, revision (reset to `1` per OpenXML), and timestamps in `docProps/core.xml`.
- **PDF (`.pdf`):** Author, creator, producer, title, subject, keywords, and dates via ExifTool (`exiftool -all=`).

## Verify Manually

```bash
exiftool sample_data/cleaned_sample_photo.jpg
exiftool sample_data/cleaned_sample_file.pdf
```

## Regenerate Synthetic Samples

Pre-built non-personal synthetic test files are already included in `sample_data/`. To regenerate them (requires `exiftool`):

```bash
python3 create_samples.py
```

## Project Layout

```text
metadata-privacy-scrubber/
├── scrubber.py
├── create_samples.py
├── run_all.sh
├── modules/
│   ├── __init__.py
│   ├── image_handler.py
│   ├── doc_handler.py
│   └── reporter.py
├── sample_data/          # Synthetic, non-personal test files
├── tests/
│   └── test_scrubber.py
├── requirements.txt
├── .gitignore
└── README.md
```
