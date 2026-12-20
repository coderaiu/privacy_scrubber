"""Minimal automated tests for the Metadata Privacy Scrubber MVP."""

import shutil
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from modules.doc_handler import inspect_docx, inspect_pdf, scrub_docx, scrub_pdf
from modules.image_handler import inspect_image, scrub_image
from scrubber import collect_files

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "sample_data"


class TestMetadataScrubber(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.work_dir = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _copy_sample(self, name: str) -> Path:
        dst = self.work_dir / name
        shutil.copy2(SAMPLE_DIR / name, dst)
        return dst

    def test_jpeg_inspect_and_scrub(self) -> None:
        src = self._copy_sample("sample_photo.jpg")
        out = self.work_dir / "cleaned_sample_photo.jpg"

        before = inspect_image(str(src))
        self.assertIn("Make", before)
        self.assertIn("Model", before)
        self.assertIn("Artist", before)
        self.assertIn("GPSCoordinates", before)

        scrub_image(str(src), str(out))
        self.assertTrue(out.exists())
        self.assertEqual(inspect_image(str(out)), {})
        # Original file must remain untouched
        self.assertEqual(inspect_image(str(src)), before)

    def test_jpeg_orientation_preserved(self) -> None:
        src = self.work_dir / "rotated.jpg"
        out = self.work_dir / "cleaned_rotated.jpg"
        img = Image.new("RGB", (200, 100), (100, 150, 200))
        exif = img.getexif()
        exif[0x0112] = 6  # Orientation: Rotate 90 CW (displays as 100x200)
        img.save(src, "JPEG", exif=exif)

        scrub_image(str(src), str(out))
        with Image.open(out) as cleaned:
            self.assertEqual(cleaned.size, (100, 200))
            self.assertEqual(len(cleaned.getexif()), 0)

    def test_png_scrub_runs_cleanly(self) -> None:
        src = self._copy_sample("sample_image.png")
        out = self.work_dir / "cleaned_sample_image.png"

        before = inspect_image(str(src))
        self.assertIn("Make", before)
        scrub_image(str(src), str(out))
        self.assertTrue(out.exists())
        self.assertEqual(inspect_image(str(out)), {})

    def test_docx_inspect_and_scrub(self) -> None:
        src = self._copy_sample("sample_doc.docx")
        out = self.work_dir / "cleaned_sample_doc.docx"

        before = inspect_docx(str(src))
        self.assertEqual(before.get("Author"), "Test User")
        self.assertEqual(before.get("LastModifiedBy"), "Test Editor")
        self.assertIn("Created", before)

        scrub_docx(str(src), str(out))
        after = inspect_docx(str(out))
        # OpenXML requires revision to be a positive integer
        self.assertEqual(after, {"Revision": "1"})

    def test_pdf_inspect_and_scrub(self) -> None:
        if shutil.which("exiftool") is None:
            self.skipTest("exiftool not installed on PATH")
        src = self._copy_sample("sample_file.pdf")
        out = self.work_dir / "cleaned_sample_file.pdf"

        before = inspect_pdf(str(src))
        self.assertEqual(before.get("Author"), "Test User")
        self.assertEqual(before.get("Title"), "Sample Security Report")
        self.assertEqual(before.get("Creator"), "Synthetic Writer")

        scrub_pdf(str(src), str(out))
        self.assertEqual(inspect_pdf(str(out)), {})

    def test_collect_files_filters_unsupported_and_cleaned(self) -> None:
        self._copy_sample("sample_photo.jpg")
        (self.work_dir / "cleaned_sample_photo.jpg").write_bytes(b"fake")
        (self.work_dir / "notes.txt").write_text("ignore me", encoding="utf-8")

        found = [p.name for p in collect_files(self.work_dir)]
        self.assertEqual(found, ["sample_photo.jpg"])


if __name__ == "__main__":
    unittest.main()
