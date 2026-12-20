#!/usr/bin/env bash
set -euo pipefail

OUT_LOG="eval_results.txt"

{
  echo "=== Metadata Privacy Scrubber MVP - Setup & Evaluation ==="
  echo "Date: $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
  echo "Python: $(python3 --version)"

  if [ ! -d "venv" ]; then
    echo ""
    echo "[1/5] Creating virtual environment..."
    python3 -m venv venv
  fi

  # shellcheck disable=SC1091
  source venv/bin/activate

  echo ""
  echo "[2/5] Installing pinned dependencies..."
  pip install --quiet -r requirements.txt
  pip list | grep -iE '^(Pillow|python-docx|lxml|typing_extensions) ' || true

  echo ""
  echo "[3/5] Checking ExifTool..."
  if ! command -v exiftool >/dev/null 2>&1; then
    echo "ERROR: exiftool not found. Install it with: brew install exiftool"
    exit 1
  fi
  echo "ExifTool version: $(exiftool -ver)"

  echo ""
  echo "[4/5] Running automated tests (unittest)..."
  python3 -m unittest -v

  echo ""
  echo "[5/5] Running CLI scan/clean + timing + ExifTool cross-check..."
  TMPDIR_EVAL="$(mktemp -d)"
  trap 'rm -rf "$TMPDIR_EVAL"' EXIT
  cp sample_data/* "$TMPDIR_EVAL"/

  python3 - <<PY
import subprocess, time
from pathlib import Path

d = Path("$TMPDIR_EVAL")
print("--- Tool: scrubber.py scan ---")
subprocess.run(["python3", "scrubber.py", "scan", str(d)], check=True)

print("\n--- Tool: scrubber.py clean (per-file timing) ---")
for f in sorted(d.iterdir()):
    t0 = time.perf_counter()
    subprocess.run(["python3", "scrubber.py", "clean", str(f)], check=True)
    dt_ms = (time.perf_counter() - t0) * 1000
    print(f"  [TIME] {f.name}: {dt_ms:.1f} ms")

print("\n--- Independent Check: exiftool on cleaned outputs ---")
for f in sorted(d.glob("cleaned_*")):
    print(f"\n>>> exiftool {f.name}")
    subprocess.run(["exiftool", str(f)], check=True)
PY

  echo ""
  echo "=== Done! Output saved to $OUT_LOG ==="
} 2>&1 | tee "$OUT_LOG"
