import sys 
from pathlib import Path
from PIL import Image, ImageOps, ExifTags

def _dms_to_decimal(dms_tuple, direction: str) -> float:
    """Convert GPS (Degrees, Minutes, Seconds) tuple into signed decimal degrees."""
    degrees = float(dms_tuple[0])
    minutes = float(dms_tuple[1])
    seconds = float(dms_tuple[2])

    decimal = degrees + (minutes / 60.0) + (seconds / 3600.0)
    if direction in ("S", "W"):
        decimal = -decimal
    return round(decimal, 6)


def inspect_image(file_path: str) -> dict:
    """
    Extract readable EXIF, camera, and GPS metadata from an image file.
    Return a dictionary of {tag_name: value}.
    """
    metadata = {}
    path = Path(file_path)

    with Image.open(path) as img:
        exif_data = img.getexif()
        if not exif_data:
            return metadata

        for tag_id, value in exif_data.items():
            tag_name = ExifTags.TAGS.get(tag_id, str(tag_id))
            if tag_name in ("ExifOffset", "GPSInfo"):
                continue
            metadata[tag_name] = str(value).strip()

        exif_sub_ifd = exif_data.get_ifd(ExifTags.IFD.Exif)
        for tag_id, value in exif_sub_ifd.items():
            tag_name = ExifTags.TAGS.get(tag_id, str(tag_id))

            if isinstance(value, bytes):
                continue
            metadata[tag_name] = str(value).strip()

        gps_ifd = exif_data.get_ifd(ExifTags.IFD.GPSInfo)
        if gps_ifd:
            gps_decoded = {
                ExifTags.GPSTAGS.get(tag_id, str(tag_id)): val
                for tag_id, val in gps_ifd.items()
            }
            if all(k in gps_decoded for k in ("GPSLatitude", "GPSLatitudeRef", "GPSLongitudeRef")):
                lat = _dms_to_decimal(gps_decoded["GPSLatitude"], gps_decoded["GPSLatitudeRef"])
                lon = _dms_to_decimal(gps_decoded["GPSLongtitude"], gps_decoded["GPSLongtitudeRef"])
                metadata["GPSCoordinates"] = f"{lat}, {lon}"
    return metadata

def scrub_image(input_path: str, output_path: str) -> str:
    """
    Create a sanitized copy of an image with all EXIF, GPS, and embedded info removed.
    Preserves visual orientation before stripping the Orientation tag.
    """

    src = Path(input_path)
    dst = Path(output_path)

    with Image.open(src) as img:
        clean_img = ImageOps.exif_transpose(img)

        clean_img.info.clear()

        if dst.suffix.lower() in (".jpg", ".jpeg") and clean_img.mode in ("RGBA", "P"):
            clean_img = clean_img.convert("RGB")

        clean_img.save(dst)

    return str(dst)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python modules/image_handler.py <path_to_image>")
        sys.exit(1)

    target = sys.argv[1]
    cleaned_target = str(Path(target).with_name(f"cleaned_{Path(target).name}"))

    print(f"--- BEFORE SCRUBBING ({target}) ---")
    before = inspect_image(target)
    for k, v in before.items():
        print(f" {k}: {v}")

    scrub_image(target, cleaned_target)

    print(f"\n--- AFTER SCRUBBING ({cleaned_target}) ---")
    after = inspect_image(cleaned_target)
    print(" No EXIF metadata found!" if not after else after)