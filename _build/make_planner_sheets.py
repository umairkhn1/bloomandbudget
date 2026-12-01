#!/usr/bin/env python3
"""Build the five printable planner sheets plus the bundle zip.

Run: python3 _build/make_planner_sheets.py
Out: assets/*.pdf, assets/bloom-and-budget-planner-bundle.zip

Each sheet is two pages: the worksheet, then how to use it.
"""

import zipfile
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

INK = HexColor("#22392b")
INK_SOFT = HexColor("#4c5f52")
MUTED = HexColor("#667568")
ROSE = HexColor("#a85a3c")
CREAM = HexColor("#faf6f0")
LINE = HexColor("#d6cdbe")
SAGE = HexColor("#e7efe8")

F = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("Serif", F + "DejaVuSerif.ttf"))
pdfmetrics.registerFont(TTFont("SerifBold", F + "DejaVuSerif-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Sans", F + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("SansBold", F + "DejaVuSans-Bold.ttf"))

W, H = LETTER
M = 0.72 * inch
CONTENT = W - M * 2
ROW_H = 19


def header(c, page, title, subtitle, pages=2):
    c.setFillColor(ROSE)
    c.rect(0, H - 0.13 * inch, W, 0.13 * inch, stroke=0, fill=1)
    c.setFont("SansBold", 9)
    c.setFillColor(ROSE)
    c.drawString(M, H - 0.62 * inch, "BLOOM & BUDGET")
    c.setFont("SerifBold", 24)
    c.setFillColor(INK)
    c.drawString(M, H - 1.02 * inch, title)
    if subtitle:
        c.setFont("Sans", 9.5)
        c.setFillColor(MUTED)
        c.drawString(M, H - 1.25 * inch, subtitle)
    c.setStrokeColor(LINE)
    c.setLineWidth(0.6)
    c.line(M, 0.78 * inch, W - M, 0.78 * inch)
    c.setFont("Sans", 7.5)
    c.setFillColor(MUTED)
    c.drawString(M, 0.58 * inch, "Bloom & Budget  |  www.bloomandbudget.blog  |  Free for personal use")
    c.drawRightString(W - M, 0.58 * inch, f"Page {page} of {pages}")


def fields(c, y, items):
    """A row of short labelled blanks, e.g. Month / Year."""
    c.setFont("Sans", 9.5)
    x = M
    for label, width in items:
        c.setFillColor(INK_SOFT)
        c.drawString(x, y, label)
        lw = pdfmetrics.stringWidth(label, "Sans", 9.5) + 8
        c.setStrokeColor(LINE)
        c.setLineWidth(0.7)
        c.line(x + lw, y - 2, x + lw + width, y - 2)
        x += lw + width + 26
    return y - 30


def line_row(c, y, label, bold=False, shade=False, note=None, col=150):
    if shade:
        c.setFillColor(CREAM)
        c.rect(M, y - 6, CONTENT, ROW_H, stroke=0, fill=1)
    c.setFillColor(INK if bold else INK_SOFT)
    c.setFont("SansBold" if bold else "Sans", 9.5)
    c.drawString(M + 6, y, label)
    c.setStrokeColor(LINE)
    c.setLineWidth(0.7)
    c.line(W - M - col, y - 2, W - M, y - 2)
    return y - ROW_H


def section(c, y, heading, rows, total=None):
    y -= 12
    c.setStrokeColor(LINE)
    c.setLineWidth(1)
    c.line(M, y + 12, W - M, y + 12)
    c.setFont("SansBold", 9)
    c.setFillColor(ROSE)
    c.drawString(M, y, heading)
    y -= 15
    for i, label in enumerate(rows):
        y = line_row(c, y, label, shade=(i % 2 == 1))
    if total:
        y = line_row(c, y, total, bold=True)
    return y - 4


def table(c, y, columns, rows=6):
    """Column header plus blank rows. columns = [(label, width)]"""
    widths = [w for _, w in columns]
    total = sum(widths)
    scale = CONTENT / total
    widths = [w * scale for w in widths]
    c.setFillColor(INK)
    c.setFont("SansBold", 8)
    x = M
    for (label, _), w in zip(columns, widths):
        c.drawString(x + 4, y, label.upper())
        x += w
    y -= 6
    c.setStrokeColor(LINE)
    c.setLineWidth(1)
    c.line(M, y, W - M, y)
    for _ in range(rows):
        y -= ROW_H
        c.setLineWidth(0.6)
        c.line(M, y + 5, W - M, y + 5)
    x = M
    for w in widths[:-1]:
        x += w
        c.line(x, y + 5, x, y + 5 + ROW_H * rows)
    return y - 8


def notes_block(c, y, floor=1.02 * inch):
    """Fill the leftover space at the bottom of page one with ruled lines."""
    if y - floor < 0.9 * inch:
        return y
    c.setStrokeColor(LINE)
    c.setLineWidth(1)
    c.line(M, y + 10, W - M, y + 10)
    c.setFillColor(ROSE)
    c.setFont("SansBold", 9)
    c.drawString(M, y - 6, "NOTES")
    ly = y - 30
    c.setLineWidth(0.6)
    while ly > floor:
        c.line(M, ly, W - M, ly)
        ly -= 22
    return floor


def box(c, y, height, title, lines, fill=CREAM):
    c.setFillColor(fill)
    c.roundRect(M, y - height, CONTENT, height, 8, stroke=0, fill=1)
    c.setFillColor(ROSE)
    c.setFont("SansBold", 9)
    c.drawString(M + 18, y - 22, title)
    ly = y - 44
    for text, style in lines:
        c.setFillColor(INK if style == "bold" else INK_SOFT)
        c.setFont("SerifBold" if style == "bold" else "Sans", 9.5 if style == "bold" else 9)
        c.drawString(M + 18, ly, text)
        ly -= 18
    return y - height - 12


def question(c, y, prompt):
    c.setFillColor(INK)
    c.setFont("SansBold", 9)
    c.drawString(M, y, "ONE QUESTION BEFORE YOU SPEND")
    c.setFont("SerifBold", 14)
    c.drawString(M, y - 26, prompt)
    return y - 46


def how_to(c, title, steps, box_spec, prompt, closing):
    header(c, 2, title, "Do these once and the sheet runs itself.")
    y = H - 1.62 * inch
    for i, (head, detail) in enumerate(steps, start=1):
        c.setStrokeColor(ROSE)
        c.setLineWidth(1.2)
        c.rect(M, y - 3, 11, 11, stroke=1, fill=0)
        c.setFillColor(INK)
        c.setFont("SansBold", 10.5)
        c.drawString(M + 22, y, f"{i}. {head}")
        c.setFillColor(INK_SOFT)
        c.setFont("Sans", 9)
        c.drawString(M + 22, y - 14, detail)
        y -= 40
    y -= 4
    y = box(c, y, 30 + 18 * len(box_spec[1]), box_spec[0], box_spec[1])
    y -= 6
    y = question(c, y, prompt)
    y -= 10
    c.setStrokeColor(LINE)
    c.setLineWidth(0.8)
    c.line(M, y, W - M, y)
    c.setFillColor(ROSE)
    c.setFont("SansBold", 9)
    c.drawString(M, y - 20, "KEEP GOING")
    c.setFillColor(INK_SOFT)
    c.setFont("Sans", 9)
    ly = y - 40
    for line in closing:
        c.drawString(M, ly, line)
        ly -= 15
    c.setFillColor(MUTED)
    c.setFont("Sans", 8)
    c.drawString(M, 1.15 * inch, "Educational content only, not financial advice. Read the full disclaimer at")
    c.drawString(M, 1.03 * inch, "www.bloomandbudget.blog/disclaimer. Free for personal use; please do not resell or republish.")


# ---------------------------------------------------------------- the sheets

SHEETS = [
    {
        "file": "paycheck-budget.pdf",
        "title": "Paycheck budget",
        "subtitle": "For weekly or fortnightly pay. Print one per paycheck.",
        "pdf_title": "Bloom & Budget - Paycheck Budget Worksheet",
        "fields": [("Pay date:", 90), ("Amount:", 80), ("Next payday:", 90)],
        "sections": [
            ("BILLS DUE BEFORE THE NEXT PAYDAY", [
                "Rent (or this period's share)",
                "Utilities",
                "Phone and internet",
                "Minimum debt payments",
                "Insurance",
                "Groceries (this period)",
                "Transport and fuel",
            ], "Total bills"),
            ("SPENDING FOR THIS PERIOD", [
                "Fun money",
                "Eating out and coffee",
                "Anything already planned",
                "Buffer for the unexpected",
            ], "Total spending"),
            ("CHECK", [
                "Income this period",
                "Minus bills",
                "Minus spending",
            ], "Left until next payday"),
        ],
        "steps": [
            ("List every bill with its due date.", "All of them, once. The list does not change much month to month."),
            ("Mark which ones fall before your next payday.", "That is the only set that matters this period."),
            ("Put aside the big ones weekly.", "If rent lands before payday two, move a quarter of it each week instead of all at once."),
            ("Keep a $100 floor in checking.", "One bounced payment costs more than the buffer does."),
            ("Check the balance the day before payday.", "Thirty seconds, and no surprises on the morning money lands."),
        ],
        "box": ("THE BILLS THAT BREAK PEOPLE", [
            ("Annual and quarterly bills: divide by your pay periods and set that aside every check.", "text"),
            ("Insurance, car tax, subscriptions billed yearly. They are predictable, so they are preventable.", "text"),
        ]),
        "prompt": "\u201cDoes this bill fall before my next payday?\u201d",
        "closing": [
            "Print a fresh sheet each payday, or laminate one and use a dry-erase marker.",
            "If two paychecks a month keep disappearing, the problem is usually the annual bills, not the weekly ones.",
        ],
    },
    {
        "file": "irregular-income-budget.pdf",
        "title": "Irregular income budget",
        "subtitle": "For freelance, shift work and commission. Budget the base, split the surplus.",
        "pdf_title": "Bloom & Budget - Irregular Income Budget Worksheet",
        "fields": [("Month:", 80), ("Lowest month:", 80), ("This month:", 80)],
        "sections": [
            ("YOUR BASE NUMBER", [
                "Lowest month in the last year",
                "Average month",
                "Base you will budget on (use the lowest)",
            ], "Monthly base"),
            ("FIXED COSTS THE BASE MUST COVER", [
                "Rent and utilities",
                "Groceries",
                "Transport",
                "Minimum debt payments",
                "Phone and internet",
            ], "Total fixed"),
            ("SURPLUS SPLIT (anything above the base)", [
                "Tax set-aside (25-30% for 1099 income)",
                "Buffer to smooth slow months",
                "Debt overpayment",
                "Savings and sinking funds",
                "Guilt-free spending",
            ], "Total split"),
        ],
        "steps": [
            ("Find your lowest month.", "That number, not the average, is what your fixed costs have to survive."),
            ("Build the base budget on it.", "If the lowest month cannot cover the four walls, the base is too high or the costs are."),
            ("Open a separate tax account.", "Move 25 to 30 percent of every payment the day it arrives, before anything else."),
            ("Pay yourself a fixed amount.", "A set transfer on the first and fifteenth turns lumpy income into a paycheck."),
            ("Split the surplus by percentage, not feeling.", "Decide the split once, then apply it without renegotiating every time."),
        ],
        "box": ("THE TAX SET-ASIDE IS NOT YOURS", [
            ("If you are paid as a contractor, nothing is withheld. The bill arrives in April and it is bigger than people expect.", "text"),
            ("Move the percentage the day the money lands, not at the end of the quarter.", "text"),
        ]),
        "prompt": "\u201cIs this money base or surplus?\u201d",
        "closing": [
            "Slow months are not failures, they are the reason the base exists. The buffer covers them.",
            "Review the base number every six months, or whenever your regular work changes.",
        ],
    },
    {
        "file": "student-budget.pdf",
        "title": "Student budget",
        "subtitle": "Built around a term, not a month. Print one per term.",
        "pdf_title": "Bloom & Budget - Student Term Budget Worksheet",
        "fields": [("Term:", 90), ("Weeks in term:", 70), ("Disbursement date:", 100)],
        "sections": [
            ("MONEY FOR THE WHOLE TERM", [
                "Loan or grant disbursement",
                "Part-time or campus job",
                "Family contribution",
                "Savings you are bringing in",
            ], "Total for the term"),
            ("ONE-TIME TERM COSTS (pay these first)", [
                "Tuition or fees not covered",
                "Books and course materials",
                "Laptop or equipment",
                "Deposit or moving costs",
            ], "Total one-time"),
            ("MONTHLY COSTS", [
                "Rent (or your share)",
                "Food and groceries",
                "Transport",
                "Phone and internet",
                "Subscriptions",
                "Fun money",
            ], "Total per month"),
        ],
        "steps": [
            ("Spread the disbursement across the weeks.", "Total for the term divided by weeks is your real weekly number."),
            ("Pay the one-time costs first.", "Books and fees are the expenses that turn into credit card debt when they are ignored."),
            ("Set a weekly spending number.", "One number for the week is easier to keep than six categories for the month."),
            ("Hold back a $200 term buffer.", "The printer, the lab fee, the emergency train ticket. It is always something."),
            ("Check in at midterm.", "Halfway through, compare what is left to the weeks remaining. Adjust once, early."),
        ],
        "box": ("THE REFUND TRAP", [
            ("A big refund feels like income. It is borrowed money arriving in a lump, and the term is longer than it looks.", "text"),
            ("Divide it by the weeks left before you spend a single part of it.", "text"),
        ]),
        "prompt": "\u201cDoes this come out of the term total or this week's money?\u201d",
        "closing": [
            "A term sheet beats a monthly budget for students, because the money arrives in lumps and leaves in weeks.",
            "Keep the sheet visible. A budget in a drawer is a wish.",
        ],
    },
    {
        "file": "debt-payoff-tracker.pdf",
        "title": "Debt payoff tracker",
        "subtitle": "Snowball or avalanche. Pick one method and stop switching.",
        "pdf_title": "Bloom & Budget - Debt Payoff Tracker",
        "fields": [("Start date:", 90), ("Extra per month:", 90)],
        "columns": [("Debt", 150), ("Balance", 90), ("APR %", 55), ("Minimum", 70), ("Due date", 65), ("Order", 45)],
        "sections": [
            ("METHOD", [
                "Snowball: smallest balance first (fastest wins)",
                "Avalanche: highest interest first (cheapest overall)",
                "Your choice (write it down and keep it)",
            ], None),
            ("THIS MONTH", [
                "Total minimum payments",
                "Extra payment available",
                "Total going to debt",
            ], "Total"),
        ],
        "steps": [
            ("List every debt with its APR.", "Including the ones you would rather not look at. The list is the whole job."),
            ("Pick snowball or avalanche, once.", "Snowball for motivation, avalanche for maths. Both work. Switching does not."),
            ("Pay the minimum on everything.", "Never borrow from one minimum to pay another."),
            ("Throw every extra at the target.", "One debt at a time, until it is at zero."),
            ("Roll the payment forward.", "When one closes, its payment becomes the extra on the next one."),
        ],
        "box": ("THE MINIMUM PAYMENT TRAP", [
            ("Minimums are designed to keep the account current, not to clear it. A balance at 24 percent can outlive the thing you bought.", "text"),
            ("Even $30 extra a month changes the end date by years.", "text"),
        ]),
        "prompt": "\u201cWhich debt gets the extra this month?\u201d",
        "closing": [
            "Update the tracker once a month, on the same day you pay.",
            "Write the payoff date somewhere you will see it. A date is more motivating than a balance.",
        ],
    },
]


def build_lines_sheet(spec):
    out = ASSETS / spec["file"]
    c = canvas.Canvas(str(out), pagesize=LETTER)
    c.setTitle(spec["pdf_title"])
    c.setAuthor("Emma Jane")
    c.setSubject("Free printable planner sheet")
    c.setCreator("Bloom & Budget")
    header(c, 1, spec["title"], spec["subtitle"])
    y = fields(c, H - 1.5 * inch, spec["fields"])
    if spec.get("columns"):
        y = table(c, y, spec["columns"], rows=6)
        y -= 4
    for heading, rows, total in spec["sections"]:
        y = section(c, y, heading, rows, total)
    y = notes_block(c, y - 10)
    c.setFont("Serif", 10)
    c.setFillColor(INK_SOFT)
    c.drawString(M, 0.92 * inch, "\u201cA plan you can see beats a spreadsheet you avoid.\u201d")
    c.showPage()
    how_to(c, spec["title"], spec["steps"], spec["box"], spec["prompt"], spec["closing"])
    c.showPage()
    c.save()
    return out


def build_bundle(files):
    out = ASSETS / "bloom-and-budget-planner-bundle.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, arcname=f.name)
        readme = ASSETS / "_bundle-readme.txt"
        readme.write_text(
            "Bloom & Budget planner sheets\n\n"
            "Five printable sheets, each two pages: the worksheet, then how to use it.\n\n"
            "  first-salary-budget.pdf      a monthly budget for a first salary\n"
            "  paycheck-budget.pdf          for weekly or fortnightly pay\n"
            "  irregular-income-budget.pdf  freelance, shift work, commission\n"
            "  student-budget.pdf           built around a term, not a month\n"
            "  debt-payoff-tracker.pdf      snowball or avalanche\n\n"
            "Print at 100% scale on US Letter or A4. Free for personal use.\n"
            "www.bloomandbudget.blog/free-budget-template\n"
        )
        z.write(readme, arcname="READ-ME.txt")
    readme.unlink()
    return out


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    built = []
    # the original monthly sheet is produced by make_pdf.py; keep it in the set
    legacy = ASSETS / "bloom-and-budget-monthly-budget.pdf"
    for spec in SHEETS:
        p = build_lines_sheet(spec)
        print("wrote", p.name, p.stat().st_size, "bytes")
        built.append(p)
    if legacy.exists():
        built.insert(0, legacy)
    bundle = build_bundle(built)
    print("wrote", bundle.name, bundle.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
