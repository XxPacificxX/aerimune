"""Build report/Aerimune-report.pdf.  Run from the repo root: python report/build_report.py"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from reportlab.graphics.shapes import Circle, Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

from aerimune.system import Building

BLUE = colors.HexColor("#1660d9")
INK = colors.HexColor("#0c1a2b")
MUTE = colors.HexColor("#56657a")
AIR = colors.HexColor("#e8f1ff")
CORAL = colors.HexColor("#ff5a4e")
LINE = colors.HexColor("#c9d6e8")

H1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=20, leading=24, textColor=INK, spaceBefore=6, spaceAfter=10)
H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=13, leading=16, textColor=BLUE, spaceBefore=10, spaceAfter=6)
BODY = ParagraphStyle("b", fontName="Helvetica", fontSize=10.5, leading=15, textColor=INK, alignment=TA_LEFT, spaceAfter=6)
SMALL = ParagraphStyle("s", parent=BODY, fontSize=9, leading=12, textColor=MUTE)
CELL = ParagraphStyle("c", parent=BODY, fontSize=9, leading=12, spaceAfter=0)
CELLB = ParagraphStyle("cb", parent=CELL, fontName="Helvetica-Bold", textColor=colors.white)
BULLET = ParagraphStyle("bl", parent=BODY, leftIndent=14, bulletIndent=2)


def P(t, s=BODY):
    return Paragraph(t, s)


def bullets(items):
    return [Paragraph(i, BULLET, bulletText="\u2022") for i in items]


def table(rows, widths):
    data = [[Paragraph(c, CELLB) for c in rows[0]]] + [[Paragraph(c, CELL) for c in r] for r in rows[1:]]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLUE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, AIR]),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def logo(size=60):
    d = Drawing(size, size)
    k = size / 120.0
    d.add(Circle(60 * k, 60 * k, 44 * k, strokeColor=BLUE, strokeWidth=8 * k, fillColor=None))
    d.add(Circle(60 * k, 60 * k, 22 * k, strokeColor=None, fillColor=BLUE))
    d.add(Circle(60 * k, 60 * k, 9 * k, strokeColor=None, fillColor=colors.white))
    d.add(Circle(60 * k, 110 * k, 7 * k, strokeColor=None, fillColor=CORAL))
    d.add(Circle(103 * k, 35 * k, 5 * k, strokeColor=None, fillColor=BLUE))
    d.add(Circle(17 * k, 35 * k, 5 * k, strokeColor=None, fillColor=BLUE))
    return d


def arrow(d, x1, y1, x2, y2):
    d.add(Line(x1, y1, x2, y2, strokeColor=MUTE, strokeWidth=1.2))
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    s = 6
    d.add(Polygon([x2, y2, x2 - s * math.cos(a - 0.4), y2 - s * math.sin(a - 0.4),
                   x2 - s * math.cos(a + 0.4), y2 - s * math.sin(a + 0.4)],
                  fillColor=MUTE, strokeColor=None))


def loop_diagram():
    W, H = 468, 170
    d = Drawing(W, H)
    names = [("Sense", "cartridge samples air"), ("Decide", "2 readings to confirm"),
             ("Respond", "fresh air, HEPA, UV-C"), ("Learn", "trends, early warning")]
    bw, bh, gap, y = 102, 56, 20, 96
    for i, (n, sub) in enumerate(names):
        x = i * (bw + gap)
        first = i == 0
        d.add(Rect(x, y, bw, bh, rx=6, ry=6, fillColor=AIR if first else colors.white,
                   strokeColor=BLUE if first else LINE, strokeWidth=1.6 if first else 1))
        d.add(String(x + bw / 2, y + 33, n, fontName="Helvetica-Bold", fontSize=11, fillColor=INK, textAnchor="middle"))
        d.add(String(x + bw / 2, y + 16, sub, fontName="Helvetica", fontSize=7.8, fillColor=MUTE, textAnchor="middle"))
        if i < 3:
            arrow(d, x + bw, y + bh / 2, x + bw + gap, y + bh / 2)
    lx, dx = 3 * (bw + gap) + bw / 2, (bw + gap) + bw / 2
    d.add(Line(lx, y, lx, 74, strokeColor=MUTE, strokeWidth=1.2))
    d.add(Line(lx, 74, dx, 74, strokeColor=MUTE, strokeWidth=1.2))
    arrow(d, dx, 74, dx, y)
    d.add(String((lx + dx) / 2, 62, "trends tune the alert line", fontName="Helvetica", fontSize=8, fillColor=MUTE, textAnchor="middle"))
    d.add(Rect(0, 8, W - 6, 38, rx=6, ry=6, fillColor=colors.HexColor("#f2f5fa"), strokeColor=LINE))
    d.add(String((W - 6) / 2, 23, "Protect: signed firmware, device allowlist and signed readings around everything",
                 fontName="Helvetica", fontSize=9.5, fillColor=INK, textAnchor="middle"))
    return d


def tier_diagram():
    W, H = 468, 150
    d = Drawing(W, H)
    tiers = [("Room unit", ["Sensor cartridge", "Microcontroller", "Secure element", "Fan, damper, UV-C"]),
             ("Building hub", ["Decision engine", "Response controller", "Trend monitor"]),
             ("Dashboard", ["Room status", "Event log", "Early warnings"])]
    bw, gap = 136, 30
    for i, (n, items) in enumerate(tiers):
        x = i * (bw + gap)
        d.add(Rect(x, 10, bw, 130, rx=6, ry=6, fillColor=colors.white, strokeColor=BLUE, strokeWidth=1.2))
        d.add(Rect(x, 112, bw, 28, rx=6, ry=6, fillColor=BLUE, strokeColor=None))
        d.add(String(x + bw / 2, 121, n, fontName="Helvetica-Bold", fontSize=10.5, fillColor=colors.white, textAnchor="middle"))
        for j, it in enumerate(items):
            d.add(String(x + 12, 92 - j * 19, it, fontName="Helvetica", fontSize=9, fillColor=INK))
        if i < 2:
            arrow(d, x + bw, 80, x + bw + gap, 80)
            arrow(d, x + bw + gap, 56, x + bw, 56)
    return d


def run_scenario():
    b = Building(seed=7)
    for name in ["Classroom 101", "Classroom 102", "Library", "Nurse office"]:
        b.add_room(name)
    b.run(5); b.dust_spike("Library"); b.run(3)
    b.set_level("Classroom 101", 60); b.run(6)
    b.device_tries_to_join("rogue-77"); b.tamper_firmware("Nurse office"); b.run(3)
    b.restore_firmware("Nurse office"); b.run(25)
    return b


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTE)
    canvas.drawString(inch, 0.6 * inch, "Aerimune  |  Student research concept. All data simulated. Not a medical device.")
    canvas.drawRightString(letter[0] - inch, 0.6 * inch, str(doc.page))
    canvas.restoreState()


def cover(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(BLUE)
    canvas.rect(0, letter[1] - 3.2 * inch, letter[0], 3.2 * inch, stroke=0, fill=1)
    canvas.restoreState()


def build(path):
    doc = SimpleDocTemplate(path, pagesize=letter, leftMargin=inch, rightMargin=inch,
                            topMargin=0.9 * inch, bottomMargin=0.9 * inch,
                            title="Aerimune project report", author="Michael")
    s = []
    title = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=40, leading=44, textColor=colors.white)
    sub = ParagraphStyle("st", fontName="Helvetica", fontSize=14, leading=19, textColor=colors.white)
    s += [Spacer(1, 0.4 * inch), P("Aerimune", title), Spacer(1, 10), P("An immune system for a room: a research concept for early detection and cleanup of airborne viruses", sub),
          Spacer(1, 1.3 * inch), Image(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'brand', 'logo.png'), width=1.3 * inch, height=1.3 * inch, hAlign='LEFT'), Spacer(1, 16),
          P("<b>Project report for faculty review</b>", BODY),
          P("Prepared by Michael, December 2026", SMALL),
          P("This report presents a design concept, a working software simulation and a safety plan. It involves no laboratory work, no live viruses and no engineered organisms.", BODY),
          PageBreak()]

    s += [P("Summary", H1),
          P("Aerimune is a proposed room-sized protection system for schools, clinics and offices. A sealed biosensor cartridge samples the air, software confirms when a reading is real, and the room responds with proven air cleaning: more fresh air, HEPA filtration and UV-C light inside the duct. A dashboard watches trends across rooms, and a security layer keeps the devices and their data trustworthy."),
          P("The project so far has produced a working Python simulation of the full system with 26 passing tests, biosensor science models, a building hub server, firmware for a safe CO<sub>2</sub> and fan prototype, an interactive web demo, a computer architecture, a concept-level sensor design and a safety and ethics plan. The ask is for a faculty mentor to review the design and advise on a path to a lab-built prototype."),
          P("The problem", H2),
          P("Respiratory viruses such as flu, COVID-19 and RSV spread mostly through shared indoor air, often before anyone feels sick. A room that notices rising viral material early can increase ventilation and filtration before an outbreak grows."),
          P("How it works", H2), loop_diagram(), Spacer(1, 6),
          P("The system behaves like an organism: it senses, decides, responds and learns. Version 1 contains no living cells; \"living\" describes its behaviour, not its parts.", SMALL),
          PageBreak()]

    s += [P("Computer architecture", H1),
          P("Aerimune has three tiers. Each room unit takes and signs readings and drives its equipment. A building hub on the local network confirms readings and coordinates the response. A dashboard shows staff what is happening."),
          tier_diagram(), P("Signed readings flow right; commands flow back to the room unit.", SMALL), Spacer(1, 6),
          table([["Tier", "Proposed hardware", "Code module"],
                 ["Room unit", "Sensor cartridge, microcontroller with potentiostat front end, secure element, relays", "sensor.py, response.py"],
                 ["Building hub", "Small single-board computer", "decision.py, learning.py, system.py"],
                 ["Dashboard", "Web page served by the hub", "demo/index.html"],
                 ["Protect", "Secure element, signed firmware, network allowlist", "security.py"]],
                [1.1 * inch, 3.3 * inch, 2.1 * inch]),
          P("Key design rules", H2)]
    s += bullets([
        "<b>Confirmation:</b> two readings in a row must cross the alert line, so a one-off dust spike is ignored.",
        "<b>Hysteresis:</b> cleaning stays on until the signal falls below half the line, so equipment does not flicker.",
        "<b>UV-C interlock:</b> UV-C runs only when its enclosure is closed, because direct UV-C harms skin and eyes.",
        "<b>Early warning:</b> two or more rooms rising at once triggers a building-wide alert.",
        "<b>Defensive security:</b> signed firmware, a device allowlist and signed readings. The system protects only devices its owner controls.",
    ])
    s.append(PageBreak())

    b = run_scenario()
    rows = [["Time", "Type", "Room", "Event"]] + [[f"t={e.tick}", e.level, e.room, e.message] for e in b.log]
    s += [P("Software and test results", H1),
          P("The simulation in the <font face='Courier'>aerimune</font> package models each part of the system. The scripted scenario below tests the four situations a professor is most likely to ask about: a false alarm, a real rise in viral signal, an unknown device on the network and tampered sensor software. This log was produced by running the code while building this report."),
          table(rows, [0.6 * inch, 0.8 * inch, 1.1 * inch, 4.0 * inch]), Spacer(1, 8),
          P("What the run shows", H2)]
    s += bullets([
        "The Library dust spike produced one high reading and was correctly ignored.",
        "Classroom 101's rise was confirmed on the second reading and cleaning switched on, then off once the air recovered.",
        "An unknown device was blocked, and the tampered Nurse office sensor was isolated until verified software was restored.",
    ])
    s += [P("All 26 unit tests pass (<font face='Courier'>python -m unittest -v</font>). They cover the sensor calibration, decision rules, UV-C interlock, trend warnings, all three security checks, the biosensor models and the hub server.", BODY),
          P("Real components", H2)]
    s += bullets([
        "<b>Building hub server</b> (<font face='Courier'>python -m aerimune.hub</font>): accepts only registered, signed readings and rejects tampered or replayed data.",
        "<b>Room-unit firmware</b>: an ESP32 with a CO<sub>2</sub> sensor and a USB fan runs the same loop on USB power only, as a safe stand-in for the full unit.",
        "<b>Biosensor models</b>: binding kinetics, calibration fitting from standards, limit of detection, drift correction and cartridge health.",
        "<b>Classroom bench demo</b>: glucose test strips and food-grade glucose show the same electrochemical sensing principle, with no blood or pathogens.",
    ])
    s += [
          PageBreak()]

    s += [P("Biosensor design (concept level)", H1),
          P("The sensor is a sealed, disposable cartridge. This section is a design concept only and contains no laboratory procedures; building or testing a cartridge would be done by a licensed partner lab under its own biosafety approvals."),
          table([["Part", "Job", "Proposed approach"],
                 ["Air intake", "Pull air through and concentrate particles", "Quiet fan and particle collector, like published air samplers"],
                 ["Recognition surface", "Bind one virus marker and nothing else", "Ready-made antibody fragments (nanobodies) or aptamers from licensed suppliers"],
                 ["Transducer", "Turn binding into an electrical signal", "Electrochemical electrode read as a current in nanoamps"],
                 ["Electronics", "Read, calibrate and sign each measurement", "Microcontroller and secure element"],
                 ["Housing", "Keep everything sealed", "Disposable cartridge swapped on a schedule"]],
                [1.3 * inch, 2.2 * inch, 3.0 * inch]),
          Spacer(1, 6),
          P("A similar pattern (air collector, nanobody recognition, electrochemical readout) was shown in a Washington University prototype that reported SARS-CoV-2 in room air in about 5 minutes, with 77 to 83% accuracy in lab tests."),
          P("How performance would be judged", H2),
          table([["Measure", "Target to propose"],
                 ["Time to result", "Under 10 minutes"],
                 ["False alarm rate", "Fewer than 1 a month per room"],
                 ["Missed detection rate", "Set with the partner lab"],
                 ["Cartridge life and cost", "Set after supplier quotes"]],
                [2.5 * inch, 4.0 * inch]),
          P("Future directions include multi-target cartridges and cell-free biosensors, which use biological parts without living cells. Any such work would need university biosafety committee review.", BODY),
          PageBreak()]

    s += [P("Safety and ethics", H1),
          P("The project is design, writing and simulation only. The table shows which reviews would apply if the idea ever moved into a lab or toward a product."),
          table([["Area", "Rule", "Who reviews"],
                 ["Lab biosafety", "NIH Guidelines and university biosafety policy", "Institutional Biosafety Committee"],
                 ["Medical claims", "A product meant to diagnose disease is a medical device", "FDA"],
                 ["Air cleaning claims", "UV lights that claim to kill viruses are pesticide devices", "EPA"],
                 ["UV-C exposure", "Keep UV-C shielded in ducts or enclosures", "Facility safety officer"],
                 ["Computer security", "Computer Fraud and Abuse Act", "School IT or security office"],
                 ["People and data", "Human subjects rules", "Institutional Review Board"]],
                [1.4 * inch, 3.1 * inch, 2.0 * inch]),
          P("Ethical commitments", H2)]
    s += bullets([
        "<b>Privacy:</b> room air only. No cameras, microphones or health records; alerts name a room, never a person.",
        "<b>False alarms:</b> alerts say \"increase ventilation\", not \"someone is sick\".",
        "<b>Fairness:</b> a low-cost single-room unit for schools and clinics that cannot afford building-wide systems.",
        "<b>Misuse:</b> detection and air cleaning only, with no biological agents and defensive security only.",
        "<b>Honesty:</b> presented as a concept, crediting existing work, with no claims of tested performance.",
    ])

    s += [P("Existing work", H2),
          P("ARPA-H's BRAVE project, led by Virginia Tech and Washington University, is building a whole-building system that detects about 25 airborne threats and signals the HVAC to respond. Aerimune differs by targeting a small, affordable single-room unit with built-in security, and would aim to learn from or partner with such teams."),
          P("Next steps and the ask", H2)]
    s += bullets([
        "Review of the design by a faculty mentor in bioengineering, environmental engineering or computer science.",
        "Advice on whether an independent study or senior project could cover the software and electronics.",
        "An introduction to a lab that could evaluate a prototype cartridge with non-infectious control materials.",
    ])
    s += [P("Sources", H2)]
    for src in [
        "Disrupting infectious diseases (BRAVE project), WashU Source, Oct 2025: source.washu.edu/2025/10/disrupting-infectious-diseasesas/",
        "Real-time COVID-19 air detector, TIME: time.com/6294198/covid-19-air-detector/",
        "NIH Guidelines for Research Involving Recombinant or Synthetic Nucleic Acid Molecules: osp.od.nih.gov",
        "How to Determine if Your Product is a Medical Device, FDA: fda.gov",
        "Compliance Advisory on UV lights that claim to kill viruses, EPA: epa.gov",
    ]:
        s.append(P(src, SMALL))
    s.append(P("Code and documents: github.com/XxPacificxX/aerimune (private)", SMALL))

    doc.build(s, onFirstPage=cover, onLaterPages=footer)


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Aerimune-report.pdf")
    build(out)
    print(out)
