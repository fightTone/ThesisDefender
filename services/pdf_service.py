import os
import re
import fitz  # PyMuPDF
from config import UPLOAD_FOLDER

# Patterns for detecting headings
HEADING_PATTERNS = [
    re.compile(r"^(Chapter\s+\d+[.:]\s*.+)", re.IGNORECASE),
    re.compile(r"^(\d+\.\d+\.\d+\.?\s+[A-Z].{3,})"),   # 5.1.1 Sub-subsection
    re.compile(r"^(\d+\.\d+\.?\s+[A-Z].{3,})"),          # 5.1 Subsection
    re.compile(r"^(\d+\.?\s+[A-Z].{3,})"),                # 5 Section
    re.compile(r"^(Abstract|Introduction|Conclusion|References|Methodology|Results|Discussion|Related Work|Background|Experiments?|Acknowledgements?)", re.IGNORECASE),
]


def extract_pages(pdf_path):
    """Extract text from each page."""
    doc = fitz.open(pdf_path)
    pages = []
    for i, page in enumerate(doc):
        text = page.get_text()
        pages.append({
            "page_number": i + 1,
            "text": text.strip(),
        })
    doc.close()
    return pages


def detect_heading(line):
    """Check if a line is a section/chapter heading. Returns heading text or None."""
    line = line.strip()
    if not line or len(line) > 120:
        return None
    for pattern in HEADING_PATTERNS:
        m = pattern.match(line)
        if m:
            return m.group(1).strip()
    return None


def build_section_map(pages):
    """
    Build a list of (page_number, char_offset, section_name) entries
    so we can assign the correct section to any chunk based on its
    page and character position.
    """
    section_entries = []
    current_section = "Beginning"

    for page in pages:
        text = page["text"]
        page_num = page["page_number"]
        lines = text.split("\n")
        char_pos = 0

        for line in lines:
            heading = detect_heading(line)
            if heading:
                current_section = heading
                section_entries.append({
                    "page_number": page_num,
                    "char_offset": char_pos,
                    "section": current_section,
                })
            char_pos += len(line) + 1  # +1 for newline

        # Ensure every page has at least one entry
        if not section_entries or section_entries[-1]["page_number"] != page_num:
            section_entries.append({
                "page_number": page_num,
                "char_offset": 0,
                "section": current_section,
            })

    return section_entries


def get_section_for_chunk(page_number, char_offset, section_map):
    """Find the section name for a given page + character offset."""
    best = "Unknown"
    for entry in section_map:
        if entry["page_number"] < page_number:
            best = entry["section"]
        elif entry["page_number"] == page_number:
            if entry["char_offset"] <= char_offset:
                best = entry["section"]
            else:
                break
        else:
            break
    return best


def process_pdf(pdf_path):
    """Full pipeline: extract pages and build section map."""
    pages = extract_pages(pdf_path)
    section_map = build_section_map(pages)
    return pages, section_map
