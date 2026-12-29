"""Number formats against LibreOffice's: every shape in T and every format of the pool's workbooks, on values that
try its sections. officexml may give the stored value instead (counted as "stored"); a "WRONG" one is neither.
python odd.py make OUT.xlsx [POOL]        then, where LibreOffice is:
soffice --headless --convert-to 'csv:Text - txt - csv (StarCalc):124,34,76,1,,0,false,true,true,false,false,1' OUT.xlsx
python odd.py compare SCRIPTS OUT.xlsx OUT.csv"""
import csv
import glob
import re
import sys
import zipfile

T = [(83.456 / 86400, 'mm:ss.00'), (83.456 / 86400, 'mm:ss.0'), (83.456 / 86400, '[mm]:ss.00'), (410 / 1440, '[m]'), (410 / 1440, '[mm]:ss'), (83.4 / 86400, '[s]'), (83.456 / 86400, '[ss].00'), (83.456 / 86400, 'h:mm:ss.000'), (1.005, '0.00E+00'), (9.996, '0.00E+00'), (9999, '0.0E+00'), (0.00012345, '0.00E+00'), (59.9996 / 86400, 'mm:ss.00'), (59.6 / 86400, 'h:mm:ss'), (0.0333, '0.0"%"'), (3.33, '0.0"%"'), (3.33, '0.0\\%'), (5, 'General" km"'), (5, 'General;-General'), (-5, 'General;[Red]-General'), (5, 'General;-General;0'), (12.5, 'General"%"'), (1234567, '#,##0, '), (1234567, '#,##0.0,,"M"'), (1234567, '0.00E+00'), (1234567, '##0.0E+0'), (0.5, '# ?/?'), (1.75, '# ??/??'),
     (0.75, '[h]:mm'), (1.5, '[h]:mm:ss'), (0.5, 'h:mm AM/PM'), (44197.5, 'dd/mm/yyyy hh:mm'), (5, ';;;'), (5, '"abc"'), (0, '0;-0;"-"'), (0, '0.0;-0.0;;@'), (-3, '0;(0)'), (-0.4, '0'), (-0.4, '#,##0;(#,##0)'), (1234.5, '[$€-407] #,##0.00'), (1234.5, '#,##0.00\\ [$€-1]'), (1234.5, '#,##0.00 "руб."'),
     (5, '[>100]0.0;0'), (150, '[>100]0.0;0'), (5, '[=1]"да";[=0]"нет";0'), (1, '[=1]"да";[=0]"нет";0'), (5551234567, '(000) 000-0000'), (5551234, '000-0000'), (123456789, '000-00-0000'), (12, '00000'), (0.123456, '0.0###'), (3, '0.0##'), (3, '0.##'), (0.5, '.00'), (0.5, '#.##'), (12345.678, '# ##0.00'), (1234.5, '#,##0.00_);[Red](#,##0.00)'),
     (2.5, '0'), (1.005, '0.00'), (0.285, '0%'), (1e20, '0'), (123456789012, 'General'), (0.1234567890123, 'General'), (1e-7, 'General'), (12345678.9, '0.0, '), (1, '"Q"0'), (7, '0"."0'), (20201231, '0000\\-00\\-00'), (5, '0 "°C"'), (-5, '0.0%;[Red]-0.0%'), (-0.05, '0.0%;[Red]0.0%'), (12, '@'), (3, '?0.0'), (3, '0.0?'), (1234.56, '$#,##0.00;($#,##0.00)'), (-1234.56, '$#,##0.00;($#,##0.00)'), (41000, 'mmm-yy'), (41000, 'yyyy'), (41000, '[$-409]d-mmm-yy;@'), (41000, '"FY"yyyy'), (0.25, 'mm:ss'), (True, 'General'), (1000, '0.0,"k"'), (12, '0"h"'), (12, '0"m"'), (12, '0.0 "days"')]
VALUES = (0, 5, -3, 0.0333, 1234.5, -1234567.891, 0.5, 44197.5, 41000)

if sys.argv[1] == "make":
    import openpyxl
    codes = set()
    for p in glob.glob(sys.argv[3] + "/*/*.xlsx") if len(sys.argv) > 3 else ():
        try:
            styles = zipfile.ZipFile(p).read("xl/styles.xml").decode("utf-8", "replace")
        except (KeyError, zipfile.BadZipFile):
            continue
        import html
        codes.update(html.unescape(x) for x in re.findall(r'formatCode="([^"]*)"', styles))
    wb = openpyxl.Workbook()
    ws = wb.active
    for v, f in T + [(v, f) for f in sorted(codes) if f and "\n" not in f for v in VALUES]:
        ws.append([v, "x", f.replace("|", "!")])
        ws.cell(ws.max_row, 1).number_format = f
    wb.save(sys.argv[2])
    print(ws.max_row, "cells,", len(codes), "formats of the pool")
else:
    sys.path.insert(0, sys.argv[2])
    import docreaders
    import officexml
    seen, wrong = {"as shown": 0, "stored": 0, "ISO date": 0}, 0
    raw = []
    keep = officexml.Rows.row

    def row(self):
        raw.append((self.stored, dict(self.cells)))
        keep(self)
    number = officexml.Book.number

    def spy(self, v, style):
        self.last = v
        return number(self, v, style)
    officexml.Book.number = spy
    cell = officexml.Rows.cell

    def with_value(self):
        if self.attrs.get("r", "").startswith("A"):
            self.stored = self.value
        cell(self)
    officexml.Rows.cell, officexml.Rows.row = with_value, row
    print(docreaders.read(sys.argv[3], "xlsx")[1])
    lo = list(csv.reader(open(sys.argv[4], encoding="utf8", newline=""), delimiter="|"))
    assert len(lo) == len(raw), (len(lo), len(raw))
    for a, (v, cells) in zip(lo, raw):
        got, want = cells.get(1, ""), a[0].strip()
        tidy = lambda s: re.sub(r"^0?0:(?=\d\d:)", "", re.sub(r"\s+", " ", s).strip())       # (ours names the hours of mm:ss too)
        if tidy(got) == tidy(want):
            seen["as shown"] += 1
        elif got == officexml.unformatted(float(v)):
            seen["stored"] += 1
            if "-v" in sys.argv:
                print("  stored", v, "|", cells.get(3), "| LO", repr(want))
        elif re.match(r"\d{4}(-\d\d){0,2}( \d\d:\d\d(:\d\d(\.\d+)?)?)?$|\d\d:\d\d(:\d\d(\.\d+)?)?$", got) and re.search(r"(?i)[ymdhsge]", cells.get(3, "")):
            seen["ISO date"] += 1
            if "-d" in sys.argv:
                print("  date", v, "|", cells.get(3), "| LO", repr(want), "| ours", got)
        else:
            wrong += 1
            print("WRONG", v, "|", cells.get(3), "| LO", repr(want), "| ours", repr(got))
    print(seen, "wrong", wrong)
