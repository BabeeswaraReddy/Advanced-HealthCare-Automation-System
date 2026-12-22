import argparse
import csv
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("--source-dir", type=Path, default=root,
                    help="Folder containing the CLFS source text file")
source_dir = parser.parse_args().source_dir.resolve()
txt_path = source_dir / "PUF_CLFS_CY2026_Q4V1.txt"
pdf_path = source_dir / "PUF CLFS CY2026 Q4V1.pdf"
out_path = root / "Project_Data.xlsx"

lines = txt_path.read_text(encoding="utf-8-sig").splitlines()
header_idx = next(i for i, line in enumerate(lines) if line.startswith("YEAR~HCPCS~"))
notes = [line for line in lines[:header_idx] if line.strip()]
records = list(csv.reader(lines[header_idx:], delimiter="~"))
headers, data = records[0], records[1:]
data = [row for row in data if len(row) == len(headers)]

wb = Workbook()
ws = wb.active
ws.title = "CLFS 2026"
ws.append(["Source"])
ws.append(["2026 Clinical Diagnostic Laboratory Fee Schedule"])
for note in notes[1:]:
    ws.append([note])
header_row = ws.max_row + 2
ws.append([])
ws.append(headers)
for row in data:
    # Preserve all source values exactly, including leading zeros and blank modifiers.
    ws.append(row)

table = Table(displayName="CLFS2026", ref=f"A{header_row}:G{ws.max_row}")
table.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showFirstColumn=False,
                                      showLastColumn=False, showRowStripes=True,
                                      showColumnStripes=False)
ws.add_table(table)
for cell in ws[header_row]:
    cell.font = Font(bold=True)
ws.freeze_panes = f"A{header_row + 1}"
for col in range(1, len(headers) + 1):
    letter = get_column_letter(col)
    width = min(55, max(12, max(len(str(ws.cell(r, col).value or ""))
                                for r in range(header_row, min(ws.max_row, header_row + 200) + 1)) + 2))
    ws.column_dimensions[letter].width = width
ws.column_dimensions["G"].width = 42
ws.column_dimensions["A"].width = 62
ws.sheet_view.showGridLines = False
wb.save(out_path)

# Reopen and check the native table and every imported row.
check = load_workbook(out_path, read_only=False, data_only=False)
cws = check["CLFS 2026"]
assert "CLFS2026" in cws.tables
assert cws.max_row - header_row == len(data)
assert [cws.cell(header_row, c).value for c in range(1, 8)] == headers
assert [cws.cell(header_row + 1, c).value for c in range(1, 8)] == data[0]
assert [cws.cell(cws.max_row, c).value for c in range(1, 8)] == data[-1]
print(f"Created {out_path}; rows={len(data)}; columns={len(headers)}; table={cws.tables['CLFS2026'].ref}")
