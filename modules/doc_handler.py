# Library: python-docx (MIT License) - https://github.com/python-openxml/python-docx
# External CLI: ExifTool by Phil Harvey - https://exiftool.org/
# Used to inspect and clear .docx core properties and .pdf metadata via subprocess.

import json
import shutil
import subprocess
from docx import Document

PDF_SENSITIVE_TAGS = {
    "Author",
    "Creator",
    "Producer",
    "Title",
    "Subject",
    "Keywords",
    "CreateDate",
    "ModifyDate",
    "MetadataDate",
}


def inspect_docx(file_path: str) -> dict:
    props = Document(file_path).core_properties
    fields = {
        "Author": props.author,
        "LastModifiedBy": props.last_modified_by,
        "Title": props.title,
        "Subject": props.subject,
        "Comments": props.comments,
        "Revision": props.revision,
        "Created": props.created,
        "Modified": props.modified,
    }
    return {k: str(v).strip() for k, v in fields.items() if v is not None and str(v).strip()}


def scrub_docx(input_path: str, output_path: str) -> None:
    doc = Document(input_path)
    props = doc.core_properties

    props.author = ""
    props.last_modified_by = ""
    props.title = ""
    props.subject = ""
    props.keywords = ""
    props.category = ""
    props.comments = ""
    props.revision = 1  # OpenXML requires a positive integer
    # python-docx raises ValueError if datetime properties are set to None
    core_el = props._element
    for child in list(core_el):
        if child.tag.rsplit("}", 1)[-1] in ("created", "modified", "lastPrinted"):
            core_el.remove(child)

    doc.save(output_path)


def inspect_pdf(file_path: str) -> dict:
    result = subprocess.run(
        ["exiftool", "-j", file_path],
        capture_output=True,
        text=True,
        check=True,
    )
    parsed = json.loads(result.stdout)
    raw = parsed[0] if parsed else {}
    metadata = {}
    for k, v in raw.items():
        if k in PDF_SENSITIVE_TAGS and v is not None:
            text = ", ".join(str(x).strip() for x in v) if isinstance(v, list) else str(v).strip()
            if text:
                metadata[k] = text
    return metadata


def scrub_pdf(input_path: str, output_path: str) -> None:
    shutil.copy2(input_path, output_path)
    subprocess.run(
        ["exiftool", "-all=", "-overwrite_original", output_path],
        capture_output=True,
        text=True,
        check=True,
    )
