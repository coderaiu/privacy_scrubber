# Metadata Privacy Scrubber (MVP CLI)
# Standard library argparse/pathlib/subprocess used to route supported files to Pillow, python-docx, and ExifTool handlers.

import argparse
import subprocess
from pathlib import Path

from modules.image_handler import IMAGE_EXTENSIONS, inspect_image, scrub_image
from modules.doc_handler import inspect_docx, scrub_docx, inspect_pdf, scrub_pdf
from modules.reporter import print_scan, print_comparison

SUPPORTED = IMAGE_EXTENSIONS | {".docx", ".pdf"}


def get_handlers(path: Path):
    ext = path.suffix.lower()
    if ext in IMAGE_EXTENSIONS:
        return inspect_image, scrub_image
    if ext == ".docx":
        return inspect_docx, scrub_docx
    if ext == ".pdf":
        return inspect_pdf, scrub_pdf
    return None


def collect_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target] if target.suffix.lower() in SUPPORTED else []
    if target.is_dir():
        return sorted(
            p for p in target.iterdir()
            if p.is_file()
            and p.suffix.lower() in SUPPORTED
            and not p.name.startswith("cleaned_")
        )
    return []


def main() -> None:
    parser = argparse.ArgumentParser(description="Minimal Metadata Privacy Scrubber")
    parser.add_argument("action", choices=["scan", "clean"], help="scan or clean metadata")
    parser.add_argument("target", help="File or folder path")
    args = parser.parse_args()

    files = collect_files(Path(args.target))
    if not files:
        print(f"No supported files found at: {args.target}")
        return

    for file_path in files:
        try:
            inspect_fn, scrub_fn = get_handlers(file_path)
            before = inspect_fn(str(file_path))

            if args.action == "scan":
                print_scan(str(file_path), before)
            else:
                out_path = file_path.with_name(f"cleaned_{file_path.name}")
                scrub_fn(str(file_path), str(out_path))
                after = inspect_fn(str(out_path))
                print_comparison(str(file_path), before, after, str(out_path))
        except (OSError, ValueError, FileNotFoundError, subprocess.CalledProcessError) as exc:
            print(f"[ERROR] {file_path}: {exc}")


if __name__ == "__main__":
    main()
