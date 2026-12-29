"""python cells.py SCRIPTS FILE...: every cell's stored value as officexml reads it (no number format) against openpyxl's, and
the seconds each took. Run it from a folder that holds no file of a stranger."""
import datetime
import sys
import time

sys.path.insert(0, sys.argv[1])
import docreaders as dr
import officexml as ox
import openpyxl
from openpyxl.utils.datetime import CALENDAR_MAC_1904, CALENDAR_WINDOWS_1900, to_excel


def ours(path):
    """{(sheet, row, column): text} before the cells are joined"""
    out, name = {}, [None]
    row0, sheet0 = ox.Rows.row, ox.Book.sheet

    def row(self):
        for c, t in (self.cells or {}).items():
            out[name[0], self.at, c] = t
        row0(self)

    def sheet(self, nm, part, state):
        name[0] = nm
        sheet0(self, nm, part, state)
    ox.Rows.row, ox.Book.sheet, keep = row, sheet, ox.number_format
    ox.number_format = lambda *_a: None
    ox.Book.links, ox.Book.comments, was = lambda *_a: {}, lambda *_a: ({}, []), (ox.Book.links, ox.Book.comments)
    try:
        ox.read(path, "xlsx")
    finally:
        ox.Rows.row, ox.Book.sheet, ox.number_format = row0, sheet0, keep
        ox.Book.links, ox.Book.comments = was
    return out


def theirs(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    epoch, out = CALENDAR_MAC_1904 if wb.epoch.year == 1904 else CALENDAR_WINDOWS_1900, {}
    for ws in wb.worksheets:
        ws.reset_dimensions()
        for row in ws.iter_rows():
            for c in row:
                v = getattr(c, "value", None)
                if v is None or v == "":
                    continue
                if isinstance(v, (datetime.datetime, datetime.date, datetime.time, datetime.timedelta)):
                    v = to_excel(v, epoch)
                out[ws.title, c.row, c.column] = v
    return out


def same(a, b):
    if isinstance(b, bool):
        return a == str(b).upper()
    if isinstance(b, (int, float)):
        try:
            return abs(float(a) - b) <= 1e-9 * max(1, abs(b)) or abs(float(a) - b) < 1.2e-5       # (a time's microseconds)
        except ValueError:
            return False
    return a.split() == str(b).replace("|", "\\|").split()


for path in sys.argv[2:]:
    t = time.time()
    try:
        ox.read(path, "xlsx")
    except Exception as e:                                    # noqa: BLE001
        print("OURS FAILED", path, type(e).__name__, e)
        continue
    a = time.time() - t
    t = time.time()
    try:
        b = theirs(path)
    except Exception as e:                                    # noqa: BLE001
        print("openpyxl failed", path.replace("\\", "/").rpartition("/")[2], type(e).__name__, str(e)[:80], "ours %.1f s" % a)
        continue
    d, mine = time.time() - t, ours(path)
    bad = [(k, mine.get(k), v) for k, v in b.items() if not same(mine.get(k) or "", v) and str(v).strip()] + \
        [(k, v, None) for k, v in mine.items() if k not in b and v.strip()]
    print("%-40s cells %8d  differ %6d  ours %6.2f s  openpyxl %6.2f s%s" % (
        path.replace("\\", "/").rpartition("/")[2][:40], len(b), len(bad), a, d, "  " + ascii(bad[:2])[:300] if bad else ""))
    sys.stdout.flush()
