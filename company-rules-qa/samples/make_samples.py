"""Create the fictional sample handbook used by the tests (needs reportlab)."""
from pathlib import Path

import docx
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate

PAGES = [
    [("1. Introduction", ["This handbook describes the rules of Northwind Components, a "
                          "fictional company used for testing. It applies to all employees."]),
     ("2. Code of Conduct", ["Employees must treat colleagues with respect and protect "
                             "confidential information."])],
    [("3. Office Working Hours", [
        "Office staff work from 9:15 AM to 6:15 PM, Monday to Friday.",
        "A lunch break of 45 minutes is taken between 1:00 PM and 2:00 PM."]),
     ("4. Attendance", ["Employees must record attendance using the biometric system. A grace "
                        "period of 10 minutes is allowed for late arrival."])],
    [("5. Factory Shift Timings", [
        "Factory workers work in two shifts: the first shift runs from 6:00 AM to 2:00 PM and "
        "the second shift runs from 2:00 PM to 10:00 PM, Monday to Saturday."]),
     ("6. Leave Policy", ["Each employee receives 18 days of paid annual leave per calendar "
                          "year."])],
    [("7. Local Travel", ["Local travel for client visits within the city is reimbursed "
                          "against original bills, subject to manager approval."])],
]


def make_pdf(path):
    styles = getSampleStyleSheet()
    story = []
    for page in PAGES:
        for heading, paragraphs in page:
            story.append(Paragraph(heading, styles["Heading2"]))
            story += [Paragraph(p, styles["BodyText"]) for p in paragraphs]
        story.append(PageBreak())
    SimpleDocTemplate(str(path)).build(story[:-1])


def make_docx(path):
    document = docx.Document()
    for page in PAGES:
        for heading, paragraphs in page:
            document.add_heading(heading, level=1)
            for p in paragraphs:
                document.add_paragraph(p)
    document.save(str(path))


if __name__ == "__main__":
    here = Path(__file__).parent
    make_pdf(here / "sample_handbook.pdf")
    make_docx(here / "sample_handbook.docx")
