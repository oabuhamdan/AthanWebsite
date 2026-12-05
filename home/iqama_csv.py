"""Parsing of the Iqama date-range CSV.

Columns: prayer (1=Fajr, 2=Dhuhr, 3=Asr, 4=Maghrib, 5=Isha), from (DD-MM-YYYY),
to (DD-MM-YYYY), time (HH:MM).
"""
import csv
import io
from datetime import datetime

PRAYER_CODES = {1: "fajr", 2: "dhuhr", 3: "asr", 4: "maghrib", 5: "isha"}
MAX_CHARS = 1_000_000
COLUMNS = ("prayer", "from", "to", "time")
TEMPLATE_CSV = (
    "prayer,from,to,time\r\n"
    "1,01-01-2026,31-01-2026,06:15\r\n"
    "5,01-01-2026,31-01-2026,19:30\r\n"
)


def _date(value):
    return datetime.strptime(value.strip().replace("/", "-"), "%d-%m-%Y").date()


def parse_iqama_csv(raw):
    """Return (rows, errors).

    rows: list of (prayer_key, start_date, end_date, time); errors: list of
    human-readable strings, one per bad row (valid rows are still returned).
    """
    if isinstance(raw, bytes):
        try:
            raw = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            return [], ["The file is not a UTF-8 text/CSV file."]
    if len(raw) > MAX_CHARS:
        return [], ["The file is too large (a few hundred lines at most are expected)."]
    # Excel in many locales saves with ";" instead of ","
    first_line = next((ln for ln in raw.splitlines() if ln.strip()), "")
    delimiter = ";" if first_line.count(";") > first_line.count(",") else ","
    reader = csv.reader(io.StringIO(raw), delimiter=delimiter)
    rows, errors = [], []
    header = None
    try:
        return _parse_rows(reader, rows, errors, header)
    except csv.Error:
        return [], ["The file could not be read as a CSV file."]


def _parse_rows(reader, rows, errors, header):
    for number, cells in enumerate(reader, start=1):
        if not any(c.strip() for c in cells):
            continue
        if header is None:
            header = [c.strip().lower() for c in cells]
            missing = [c for c in COLUMNS if c not in header]
            if missing:
                return [], ["The first line must be: prayer,from,to,time (missing: %s)." % ", ".join(missing)]
            continue
        row = dict(zip(header, (c.strip() for c in cells)))
        try:
            code = int(row.get("prayer", ""))
            if code not in PRAYER_CODES:
                raise ValueError
        except ValueError:
            errors.append("Line %d: prayer must be a number from 1 (Fajr) to 5 (Isha)." % number)
            continue
        try:
            start, end = _date(row.get("from", "")), _date(row.get("to", ""))
        except ValueError:
            errors.append("Line %d: dates must look like DD-MM-YYYY (for example 25-12-2026)." % number)
            continue
        if end < start:
            errors.append("Line %d: the 'to' date is before the 'from' date." % number)
            continue
        try:
            value = row.get("time", "")
            time = datetime.strptime(value, "%H:%M:%S" if value.count(":") == 2 else "%H:%M").time().replace(second=0)
        except ValueError:
            errors.append("Line %d: time must look like HH:MM (for example 06:15)." % number)
            continue
        rows.append((PRAYER_CODES[code], start, end, time))
    if header is None:
        errors.append("The file is empty.")
    elif not rows and not errors:
        errors.append("The file has a header but no data lines.")
    return rows, errors
