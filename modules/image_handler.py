# Library: Pillow (MIT-CMU License) - https://pillow.readthedocs.io/
# Used to read EXIF/GPS tags, apply ImageOps.exif_transpose(), and re-save images without metadata.

from pathlib import Path
from PIL import Image, ImageOps, ExifTags

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

SENSITIVE_TAGS = {
    "Make",
    "Model",
    "Software",
    "Artist",
    "Copyright",
    "DateTime",
    "DateTimeOriginal",
    "DateTimeDigitized",
    "LensModel",
    "BodySerialNumber",
}


def _dms_to_decimal(dms, ref) -> float:
    degrees, minutes, seconds = (float(x) for x in dms)
    decimal = degrees + minutes / 60.0 + seconds / 3600.0
    ref_str = ref.decode("utf-8", errors="ignore") if isinstance(ref, bytes) else str(ref)
    if ref_str.strip().strip("\x00").upper() in ("S", "W"):
        decimal = -decimal
    return round(decimal, 6)


def inspect_image(file_path: str) -> dict:
    metadata = {}

    with Image.open(file_path) as img:
        exif = img.getexif()
        if not exif:
            return metadata

        for ifd in (exif, exif.get_ifd(ExifTags.IFD.Exif)):
            for tag_id, value in ifd.items():
                name = ExifTags.TAGS.get(tag_id)
                if name in SENSITIVE_TAGS and str(value).strip():
                    metadata[name] = str(value).strip()

        gps = exif.get_ifd(ExifTags.IFD.GPSInfo)
        if gps:
            gps_tags = {ExifTags.GPSTAGS.get(k): v for k, v in gps.items()}
            required = ("GPSLatitude", "GPSLatitudeRef", "GPSLongitude", "GPSLongitudeRef")
            if all(k in gps_tags for k in required):
                lat = _dms_to_decimal(gps_tags["GPSLatitude"], gps_tags["GPSLatitudeRef"])
                lon = _dms_to_decimal(gps_tags["GPSLongitude"], gps_tags["GPSLongitudeRef"])
                metadata["GPSCoordinates"] = f"{lat}, {lon}"

    return metadata


def scrub_image(input_path: str, output_path: str) -> None:
    dst = Path(output_path)

    with Image.open(input_path) as img:
        clean = ImageOps.exif_transpose(img)
        clean.info.clear()

        if dst.suffix.lower() in (".jpg", ".jpeg") and clean.mode in ("RGBA", "P"):
            clean = clean.convert("RGB")

        clean.save(dst)
