"""Generate synthetic, non-personal test files in sample_data/ for demos and testing.

Libraries/tools used:
- Pillow (MIT-CMU License): https://pillow.readthedocs.io/
- python-docx (MIT License): https://github.com/python-openxml/python-docx
- ExifTool by Phil Harvey: https://exiftool.org/
"""

from datetime import datetime
from pathlib import Path
import subprocess

from docx import Document
from PIL import Image


OUT_DIR = Path("sample_data")


def _run_exiftool(args: list[str], file_path: Path) -> None:
    subprocess.run(
        ["exiftool", "-overwrite_original", *args, str(file_path)],
        check=True,
        capture_output=True,
        text=True,
    )


def create_all() -> None:
    OUT_DIR.mkdir(exist_ok=True)

    # 1. Synthetic JPEG with fake EXIF and GPS coordinates
    jpg_path = OUT_DIR / "sample_photo.jpg"
    Image.new("RGB", (200, 300), (70, 130, 180)).save(jpg_path, "JPEG")
    _run_exiftool(
        [
            "-Make=TestCam",
            "-Model=Model-X1",
            "-Software=SyntheticGen 1.0",
            "-Artist=Test User",
            "-Copyright=Synthetic Test",
            "-DateTimeOriginal=2026:01:15 10:30:00",
            "-GPSLatitude=12.3456",
            "-GPSLatitudeRef=N",
            "-GPSLongitude=34.5678",
            "-GPSLongitudeRef=E",
        ],
        jpg_path,
    )

    # 2. Synthetic PNG with fake EXIF chunk
    png_path = OUT_DIR / "sample_image.png"
    exif_png = Image.Exif()
    exif_png[0x010F] = "TestCam"    # Make
    exif_png[0x0110] = "Model-PNG"  # Model
    exif_png[0x013B] = "Test User"  # Artist
    Image.new("RGB", (120, 120), (40, 140, 200)).save(
        png_path, "PNG", exif=exif_png.tobytes()
    )

    # 3. Synthetic Word document (.docx) with fake core properties (naive UTC datetimes)
    docx_path = OUT_DIR / "sample_doc.docx"
    doc = Document()
    doc.add_paragraph("Synthetic test document for metadata scrubbing.")
    props = doc.core_properties
    props.author = "Test User"
    props.last_modified_by = "Test Editor"
    props.title = "Sample Doc"
    props.subject = "Metadata Privacy Test"
    props.comments = "Synthetic comment"
    props.revision = 3
    props.created = datetime(2026, 1, 15, 10, 30, 0)
    props.modified = datetime(2026, 1, 16, 12, 0, 0)
    doc.save(docx_path)

    # 4. Synthetic PDF (minimal PDF 1.4 via Pillow) with fake PDF metadata
    pdf_path = OUT_DIR / "sample_file.pdf"
    Image.new("RGB", (200, 200), "white").save(pdf_path, "PDF")
    _run_exiftool(
        [
            "-Author=Test User",
            "-Creator=Synthetic Writer",
            "-Producer=Synthetic PDF Tool",
            "-Title=Sample Security Report",
            "-Subject=Metadata Privacy Test",
            "-Keywords=test, metadata, synthetic",
            "-CreateDate=2026:01:15 10:30:00",
            "-ModifyDate=2026:01:16 12:00:00",
        ],
        pdf_path,
    )

    print(f"Created 4 synthetic test files in {OUT_DIR}/")


if __name__ == "__main__":
    create_all()
