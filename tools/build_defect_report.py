"""Build docs/5-defects-and-regression/defect-register.xlsx from docs/5-defects-and-regression/defects.csv (needs openpyxl)."""
import csv

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

COLOURS = {
    "Severity": {"Critical": "8B0000", "High": "FF4444", "Medium": "FFA500", "Low": "28A745"},
    "Priority": {"High": "FF4444", "Medium": "FFA500", "Low": "28A745"},
    "Status": {"Open": "FF4444", "In Progress": "FFA500", "Fixed": "28A745", "Closed": "6C757D"},
}
WIDTHS = [30, 24, 18, 40, 55, 40, 28, 28, 30, 12, 10, 13, 18, 36, 50, 10, 40, 24]

with open("docs/5-defects-and-regression/defects.csv", newline="", encoding="utf-8") as f:
    header, *rows = list(csv.reader(f))

book = Workbook()
sheet = book.active
sheet.title = "Bug Reports"
sheet.sheet_properties.tabColor = "E74C3C"
for number, (text, fill, size) in enumerate(
        [("Bug Report Log: UniEvent", "1A252F", 14), ("Status after fixes, 2026-12-13", "2C3E50", 10)], 1):
    sheet.merge_cells(f"A{number}:R{number}")
    cell = sheet.cell(number, 1, text)
    cell.font = Font(bold=number == 1, italic=number == 2, size=size, color="FFFFFF")
    cell.fill = PatternFill("solid", start_color=fill)
    cell.alignment = Alignment(horizontal="center", vertical="center")

for column, name in enumerate(header, 1):
    cell = sheet.cell(3, column, name)
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", start_color="2C3E50")
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    sheet.column_dimensions[cell.column_letter].width = WIDTHS[column - 1]

for r, row in enumerate(rows, 4):
    for column, (name, value) in enumerate(zip(header, row), 1):
        cell = sheet.cell(r, column, value)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        colour = COLOURS.get(name, {}).get(value)
        if colour:
            cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", start_color=colour or ("F2F2F2" if r % 2 == 0 else "FFFFFF"))
    sheet.row_dimensions[r].height = 110

sheet.freeze_panes = "B4"
sheet.auto_filter.ref = f"A3:R{len(rows) + 3}"
book.save("docs/5-defects-and-regression/defect-register.xlsx")
print(len(rows), "rows written")
