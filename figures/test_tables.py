"""every row that tables.py makes stands in its table of the paper, and the paper's table has no other rows
the result tables hold four digits, so the last digit of a printed number may be off by one
usage: test_tables.py RESULTS MANUSCRIPT.tex SUPPLEMENTARY.tex"""
import re, sys
from tables import rows

paper = "\n".join(open(path).read() for path in sys.argv[2:])
bad = []
NUMBER = r"\d+(?:\.\d+)?"


def same(a, b):
    # equal text, and numbers equal but for one unit of their last digit
    if re.sub(NUMBER, "", a) != re.sub(NUMBER, "", b):
        return False
    pairs = zip(re.findall(NUMBER, a), re.findall(NUMBER, b), strict=True)
    return all(x == y or "." in x and len(x) == len(y) and abs(float(x) - float(y)) < 1.01 * 10 ** -len(x.partition(".")[2]) for x, y in pairs)


assert same("a 0.462 & 0.654", "a 0.462 & 0.653") and not same("a 0.654", "a 0.652") and not same("a 0.654 pass", "a 0.654 fail") and not same("29", "28")
for label, lines in rows(sys.argv[1]).items():
    start = r"\\endhead" if label == "tab:recordings" else r"\\midrule"
    body = re.search(re.escape(rf"\label{{{label}}}") + r".*?" + start + r"(.*?)\\bottomrule", paper, re.S)[1]
    body = re.sub(r"\\multicolumn[^\n]*", "", body).replace(r"\midrule","")
    want = [re.sub(r"\s+", " ", l).strip() for l in body.split(r"\\") if l.replace(r"\midrule", "").strip()]
    want = [l.replace(r"\midrule ", "") for l in want]
    have = [re.sub(r"\s+", " ", " & ".join(map(str, l))).strip() for l in lines]
    bad += [f"{label}\n  paper {a}\n  table {b}" for a, b in zip(want, have, strict=True) if not same(a, b)]
    print(f"{label}: {len(have)} rows")
sys.exit("\n".join(bad) or 0)
