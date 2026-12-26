"""Turn the CV content into an A4 PDF. This file only decides the look."""

import io
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate

MAX_PAGES = 2

TEXT = ParagraphStyle("text", fontName="Helvetica", fontSize=10, leading=13)
NAME = ParagraphStyle(
    "name", TEXT, fontName="Helvetica-Bold", fontSize=16, leading=20, spaceAfter=2
)
# keepWithNext stops a title from standing alone at the end of a page.
SECTION = ParagraphStyle(
    "section",
    TEXT,
    fontName="Helvetica-Bold",
    fontSize=12,
    leading=15,
    spaceBefore=10,
    keepWithNext=True,
)
ENTRY = ParagraphStyle(
    "entry", TEXT, fontName="Helvetica-Bold", spaceBefore=4, keepWithNext=True
)
DETAILS = ParagraphStyle("details", TEXT, keepWithNext=True)
FACT = ParagraphStyle("fact", TEXT, leftIndent=12, bulletIndent=2)


def make_pdf(content):
    """Return the finished PDF as bytes."""
    contact = dict(content["contact"])
    name = contact.pop("name")
    parts = [
        paragraph(name, NAME),
        paragraph(" | ".join(value for value in contact.values() if value), TEXT),
    ]
    add_entries(parts, "Education", content["education"])
    add_entries(parts, "Experience", content["experience"])
    add_entries(parts, "Projects", content["projects"])
    languages = [
        f"{language}: {level}" for language, level in content["languages"].items()
    ]
    add_line(parts, "Skills", content["skills"])
    add_line(parts, "Languages", languages)
    add_line(parts, "Certificates", content["certificates"])

    file = io.BytesIO()
    document = SimpleDocTemplate(
        file,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm,
        title=f"CV {name}",
        author=name,
    )
    document.build(parts)
    if document.page > MAX_PAGES:
        raise ValueError(f"the CV has {document.page} pages, but {MAX_PAGES} is the limit")
    return file.getvalue()


def add_section(parts, title):
    line = HRFlowable(width="100%", thickness=0.5, color="black", spaceAfter=3)
    line.keepWithNext = True
    parts += [paragraph(title, SECTION), line]


def add_entries(parts, title, entries):
    if not entries:
        return
    add_section(parts, title)
    for entry in entries:
        details = [entry["place"], format_period(entry), entry["link"]]
        parts.append(paragraph(entry["title"], ENTRY))
        parts.append(paragraph(" | ".join(d for d in details if d), DETAILS))
        for fact in entry["facts"]:
            parts.append(paragraph(fact, FACT, bullet="•"))


def add_line(parts, title, texts):
    if texts:
        add_section(parts, title)
        parts.append(paragraph(", ".join(texts), TEXT))


def format_period(entry):
    """Example: 05/2024 – present"""
    end = format_date(entry["end"]) if entry["end"] else "present"
    return f"{format_date(entry['start'])} – {end}"


def format_date(date):
    """Turn 2024-05 into 05/2024. A year alone stays as it is."""
    year, _, month = date.partition("-")
    return f"{month}/{year}" if month else year


def paragraph(text, style, bullet=None):
    try:
        text.encode("cp1252")  # The characters that the font can show.
    except UnicodeEncodeError as error:
        bad = text[error.start]
        raise ValueError(f"the font cannot show {bad!r} in: {text}") from None
    # escape() is needed because reportlab reads < and & as commands.
    return Paragraph(escape(text), style, bulletText=bullet)
