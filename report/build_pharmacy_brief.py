"""Build report/Aerimune-pharmacy-brief.pdf: a short brief for a pharmacy professional.

Run from the repo root: python report/build_pharmacy_brief.py
"""

import os

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

BLUE = colors.HexColor("#1660d9")
INK = colors.HexColor("#0c1a2b")
MUTE = colors.HexColor("#56657a")
AIR = colors.HexColor("#eef4ff")
TEAL = colors.HexColor("#0f8f7e")
CORAL = colors.HexColor("#ff5a4e")
LINE = colors.HexColor("#c9d6e8")

TITLE = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=24, leading=28, textColor=INK)
SUB = ParagraphStyle("st", fontName="Helvetica", fontSize=12, leading=16, textColor=MUTE)
H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=12.5, leading=16, textColor=BLUE, spaceBefore=10, spaceAfter=4)
BODY = ParagraphStyle("b", fontName="Helvetica", fontSize=10, leading=14, textColor=INK, spaceAfter=5)
SMALL = ParagraphStyle("s", parent=BODY, fontSize=8.5, leading=11, textColor=MUTE)
CELL = ParagraphStyle("c", parent=BODY, fontSize=9, leading=12, spaceAfter=0)
CELLB = ParagraphStyle("cb", parent=CELL, fontName="Helvetica-Bold", textColor=colors.white)
BUL = ParagraphStyle("bl", parent=BODY, leftIndent=14, bulletIndent=2, spaceAfter=3)
NUM = ParagraphStyle("n", parent=BUL)


def P(t, s=BODY):
    return Paragraph(t, s)


def bullets(items):
    return [Paragraph(i, BUL, bulletText="\u2022") for i in items]


def numbered(items):
    return [Paragraph(i, NUM, bulletText=f"{n}.") for n, i in enumerate(items, 1)]


def table(rows, widths):
    data = [[Paragraph(c, CELLB) for c in rows[0]]] + [[Paragraph(c, CELL) for c in r] for r in rows[1:]]
    t = Table(data, colWidths=widths)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLUE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, AIR]),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def callout(text, color):
    t = Table([[Paragraph(text, CELL)]], colWidths=[6.5 * inch])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), AIR),
        ("LINEBEFORE", (0, 0), (0, -1), 3, color),
        ("LEFTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return t


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(BLUE)
    canvas.rect(0, letter[1] - 0.22 * inch, letter[0], 0.22 * inch, stroke=0, fill=1)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(MUTE)
    canvas.drawString(inch, 0.55 * inch, "Aerimune  |  Student research concept. Not a medical device. Does not diagnose anyone. All demo data simulated.")
    canvas.drawRightString(letter[0] - inch, 0.55 * inch, str(doc.page))
    canvas.restoreState()


def build(path):
    doc = SimpleDocTemplate(path, pagesize=letter, leftMargin=inch, rightMargin=inch,
                            topMargin=0.7 * inch, bottomMargin=0.8 * inch,
                            title="Aerimune: brief for pharmacy review", author="Michael")
    s = []
    head = Table([[Image(os.path.join(ROOT, "brand", "logo.png"), width=0.9 * inch, height=0.9 * inch),
                   [P("Aerimune", TITLE), P("A short brief for pharmacy review", SUB)]]],
                 colWidths=[1.1 * inch, 5.4 * inch])
    head.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    s += [head, Spacer(1, 8),
          callout("<b>In one line:</b> Aerimune is a student concept for a small room unit that watches indoor air for "
                  "respiratory viruses and, when a rise is confirmed, turns up fresh air and filtration. "
                  "It is an early-warning and air-cleaning idea, not a diagnostic test.", BLUE),
          P("Why a pharmacy view would help", H2),
          P("Pharmacies sit where this idea meets real life: busy waiting areas, flu and COVID-19 seasons, "
            "vaccination rooms, point-of-care tests and careful handling of biological reagents. "
            "Your practical experience could sharpen the concept before it goes to a professor."),
          P("How it works, in familiar terms", H2),
          table([["Aerimune part", "Closest thing in pharmacy practice"],
                 ["Recognition molecules on the cartridge catch a viral protein",
                  "A rapid antigen test: antibodies catch a viral protein and show a line"],
                 ["An electrode turns that binding into a tiny electric current",
                  "A glucose meter strip: an enzyme reaction is read as a current"],
                 ["A calibration curve turns current into a 0 to 100 signal",
                  "Meter calibration and control solutions"],
                 ["Two high readings in a row are needed before acting",
                  "Confirming a result before acting on it"],
                 ["The sealed cartridge is swapped on a schedule",
                  "Test kits with expiry dates and storage conditions"]],
                [3.1 * inch, 3.4 * inch]),
          Spacer(1, 4),
          P("When a rise is confirmed, the room boosts fresh air, turns on HEPA filtration and runs UV-C only inside a closed duct. "
            "Alerts name a room, never a person, and say \"increase ventilation\", not \"someone is sick\"."),
          P("Where it could fit", H2)]
    s += bullets([
        "Pharmacy waiting areas and consultation rooms, especially during respiratory virus season",
        "Clinic and vaccination rooms where people who are sick and people who are vulnerable share air",
        "Schools and care homes, the main target of the first version",
    ])
    s += [P("Safety and regulation", H2)]
    s += bullets([
        "<b>No diagnostic claims.</b> A product meant to diagnose disease would be an FDA medical device, so Aerimune is described only as an air early-warning tool.",
        "<b>No pathogens and no engineered organisms.</b> The work so far is design, software and simulation. Any real cartridge testing would be done by a licensed lab under its biosafety committee.",
        "<b>Disinfection claims are regulated.</b> UV lights that claim to kill viruses fall under EPA rules, so claims stay modest.",
        "<b>Privacy.</b> The unit measures room air only: no cameras, microphones or health records.",
    ])
    s += [P("Questions where your expertise would help", H2)]
    s += numbered([
        "Which respiratory viruses matter most in a community pharmacy across the year?",
        "If staff got a room-air alert, what action would be realistic in a busy pharmacy?",
        "From experience with rapid tests and glucose meters, what false-alarm rate would people tolerate before ignoring alerts?",
        "Antibody-based reagents often need controlled storage. What should a cartridge's storage and shelf-life rules look like?",
        "Is there any wording here that could mislead patients or customers into treating it like a test?",
    ])
    s += [P("A safe demo you could help with", H2),
          P("The project includes a classroom demo of the sensing principle using an over-the-counter glucose meter and "
            "food-grade glucose solutions at known strengths. No blood, no lancets and no pathogens are used. Readings are "
            "fitted to a calibration curve with the Aerimune code. A meter used for the demo should not then be used for "
            "anyone's health decisions. Guidance from someone who knows these meters well would make the demo more accurate."),
          P("What exists so far", H2)]
    s += bullets([
        "A working software simulation with 26 passing tests, including biosensor calibration and detection-limit models",
        "A live web demo, a project website and a full project report",
        "Firmware for a safe low-voltage prototype that measures CO<sub>2</sub> (a ventilation signal, not a virus detector) and switches a fan",
    ])
    s += [Spacer(1, 6),
          P("Credits: the idea builds on ARPA-H's BRAVE project (Virginia Tech and Washington University) and a Washington University "
            "real-time air monitor prototype that reported SARS-CoV-2 in room air in about 5 minutes, 77 to 83% accurate in lab tests.", SMALL),
          P("Prepared by Michael, December 2026. The full project report is available on request.", SMALL)]
    doc.build(s, onFirstPage=footer, onLaterPages=footer)


if __name__ == "__main__":
    out = os.path.join(HERE, "Aerimune-pharmacy-brief.pdf")
    build(out)
    print(out)
