"""Part 2. Share of US workers in the jobs most exposed to AI in 2022, from O*NET 27.3, the Current Population Survey
and the national employment file of the Bureau of Labor Statistics. The lists of activities come from the report's PDF."""
import gzip, io, math, re, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
import pymupdf

GROUPS = ("low", "medium", "high")
SIZES = {"high": 16, "medium": 16, "low": 9}            # stated in the text of page 27
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
CPS_COLUMNS = ["HRMONTH", "HRYEAR4", "PRTAGE", "PESEX", "PEEDUCA", "PTDTRACE", "PEHSPNON", "PRCITSHP", "PEMLR", "PWSSWGT",
               "PWCMPWGT", "PTIO1OCD"]


def need(path):
    if not Path(path).exists():
        raise SystemExit(f"missing input: {path}")
    return Path(path)


def pdf_text(path):
    with pymupdf.open(need(path)) as d:
        return [p.get_text() for p in d]


def activity_groups(pages):
    """Activity ID -> low, medium or high, from the lists of the report."""
    text, out = "\n".join(pages), {}
    for g in GROUPS:
        a = text.index(f"Work activities with {g} exposure to AI \nActivity ID")
        ids = re.findall(r"\b4\.A\.\d\.[a-c]\.\d\b", text[a:text.index("Note:", a)])
        if len(ids) != SIZES[g] or len(set(ids)) != SIZES[g] or set(ids) & set(out):
            raise SystemExit(f"the list of {g} activities was not read well: {len(ids)}")
        out.update(dict.fromkeys(ids, g))
    return out


def onet_ratings(path):
    """Importance ratings: eight-digit occupations by 41 activities."""
    with zipfile.ZipFile(need(path)) as z:
        name = [n for n in z.namelist() if n.endswith("/Work Activities.txt")]
        d = pd.read_csv(z.open(name[0]), sep="\t", dtype=str)
    d = d[d["Scale ID"] == "IM"]
    r = d.assign(v=d["Data Value"].astype(float)).pivot(index="O*NET-SOC Code", columns="Element ID", values="v")
    if r.isna().any().any():
        raise SystemExit("an occupation lacks a rating")
    return r


def layout_text(path):
    return need(path).read_text(encoding="latin-1").replace("\r", "")


def occupation_patterns(layout):
    """CPS occupation code -> title and the SOC patterns that it owns, from the list at the end of the record layout."""
    start = layout.index("Public Use  Occupation Code")
    title, patterns, now = {}, {}, None
    for line in layout[start:].split("\n")[1:]:
        c = [x.strip() for x in line.split("\t")]
        if re.fullmatch(r"\d{4}-\d{4}", c[0]):
            now = None                                   # a heading for a range of codes
        elif re.fullmatch(r"\d{4}", c[0]):
            now = c[0]
            title[now], patterns[now] = c[2], []
        if now and len(c) > 1 and re.fullmatch(r"\d\d-[\dXY]{4}", c[1]):
            patterns[now].append(c[1])
    return title, {k: v for k, v in patterns.items() if v and not v[0].startswith("55-")}


def assign_soc(socs, patterns):
    """Each six-digit SOC goes to the CPS code whose pattern fits with the most literal digits."""
    table = []
    for code, pats in patterns.items():
        for p in pats:
            stem = re.sub(r"0+$", "", re.sub(r"[XY]", "0", p))
            table.append((len(stem), re.compile(stem + r"\d*"), code))
    out, ties = {}, []
    for s in socs:
        fit = [(n, code) for n, rx, code in table if rx.fullmatch(s)]
        if fit:
            best = max(n for n, _ in fit)
            codes = sorted({c for n, c in fit if n == best})
            if len(codes) > 1:
                ties.append((s, codes))
            out[s] = codes[0]
    if ties:
        raise SystemExit(f"SOC codes that fit two CPS occupations equally well: {ties}")
    return out


def soc_employment(path):
    d = pd.read_excel(need(path), dtype=str)
    d = d[d["O_GROUP"] == "detailed"]
    return pd.to_numeric(d.set_index("OCC_CODE")["TOT_EMP"], errors="coerce").dropna()


def to_cps(six, code_of, emp, weighted=True):
    """Ratings of six-digit occupations -> CPS occupations. Employment weights, or simple means when a member has none."""
    six = six[six.index.isin(code_of)]
    rows, simple = {}, []
    for code, g in six.groupby(six.index.map(code_of)):
        w = emp.reindex(g.index)
        if not weighted or w.isna().any() or w.sum() == 0:
            if len(g) > 1:
                simple.append(code)
            rows[code] = g.mean()
        else:
            rows[code] = g.mul(w, axis=0).sum() / w.sum()
    return pd.DataFrame(rows).T, simple


def relative_importance(ratings, group_of):
    m = pd.DataFrame({g: ratings[[a for a, x in group_of.items() if x == g]].mean(axis=1) for g in GROUPS})
    return m, m.div(m.sum(axis=1), axis=0)


def cps_workers(folder, layout):
    """Employed people of the twelve monthly files, needed columns only."""
    spec = {}
    for c in CPS_COLUMNS:
        m = re.search(rf"(?m)^{c}\t.*?(\d+)\s*[^\w\s]\s*(\d+)\s*$", layout)
        if not m:
            raise SystemExit(f"column {c} is not in the record layout")
        spec[c] = (int(m[1]) - 1, int(m[2]))
    parts = []
    for month in MONTHS:
        with gzip.open(need(Path(folder) / f"{month}22pub.dat.gz"), "rt", encoding="latin-1") as f:
            d = pd.read_fwf(f, colspecs=list(spec.values()), names=list(spec), header=None, dtype=str)
        d = d[d.PEMLR.isin(["1", "2"])].copy()
        if set(d.HRYEAR4) != {"2022"} or set(d.HRMONTH.astype(int)) != {MONTHS.index(month) + 1}:
            raise SystemExit(f"{month}: the file is of another month")
        parts.append(d)
    d = pd.concat(parts, ignore_index=True)
    for c in CPS_COLUMNS:
        if c != "PTIO1OCD":
            d[c] = pd.to_numeric(d[c])
    d["occ"] = d.PTIO1OCD.str.zfill(4)
    for w in ("PWSSWGT", "PWCMPWGT"):
        d[w] = d[w] / 10_000 / 12                       # four implied decimals; average of twelve months
    return d[d.PRTAGE >= 16]


def top(series, n):
    """The n highest, with every tie at the cut."""
    cut = series.sort_values(ascending=False).iloc[n - 1]
    return set(series.index[series >= cut])


def share(workers, occs, weight="PWSSWGT"):
    return 100 * workers.loc[workers.occ.isin(occs), weight].sum() / workers[weight].sum()


def by_group(w):
    """The rows of the chart on page 13, in its order, as masks."""
    nh = w.PEHSPNON != 1
    r = w.PTDTRACE
    native = w.PRCITSHP.isin([1, 2, 3])
    return {"All workers": pd.Series(True, index=w.index), "Men": w.PESEX == 1, "Women": w.PESEX == 2,
            "White": nh & (r == 1), "Black": nh & (r == 2), "Hispanic": ~nh, "Asian": nh & (r == 4),
            "American Indian or Pacific Islander": nh & r.isin([3, 5]), "Other": nh & (r >= 6),
            "US born": native, "Foreign born": ~native}


def by_education(w):
    e, old = w.PEEDUCA, w.PRTAGE >= 25
    return {"Less than HS": old & (e < 39), "HS grad": old & (e == 39), "Some college": old & e.between(40, 42),
            "Bachelor's+": old & (e >= 43)}


def build(inputs):
    """All pieces that the shares need."""
    inputs = Path(inputs)
    pages = pdf_text(inputs / "report" / "report.pdf")
    layouts = sorted((inputs / "cps").glob("2022_Basic*.txt"))
    if len(layouts) != 1:
        raise SystemExit("missing input: the 2022 CPS record layout")
    layout = layout_text(layouts[0])
    groups = activity_groups(pages)
    eight = onet_ratings(inputs / "onet" / "db_27_3_text.zip")
    six = eight.groupby(eight.index.str[:7]).mean()
    title, patterns = occupation_patterns(layout)
    code_of = assign_soc(six.index, patterns)
    emp = soc_employment(inputs / "bls" / "national_M2022_dl.xlsx")
    ratings, simple = to_cps(six, code_of, emp)
    return dict(pages=pages, groups=groups, eight=eight, six=six, title=title, patterns=patterns, code_of=code_of, emp=emp,
                ratings=ratings, simple=simple, workers=cps_workers(inputs / "cps", layout))


def rank(b, ratings=None, groups=None, n_high=None):
    ratings = b["ratings"] if ratings is None else ratings
    seen = set(b["workers"].occ)
    mean, rel = relative_importance(ratings[ratings.index.isin(seen)], groups or b["groups"])
    n = len(rel)
    return dict(mean=mean, rel=rel, high=top(rel.high, n_high or math.ceil(n / 4)), low=top(rel.low, n // 4),
                matched=b["workers"][b["workers"].occ.isin(rel.index)])
