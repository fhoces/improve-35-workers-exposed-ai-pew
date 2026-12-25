"""Part 1. What US workers expect from AI at work, by industry, from the American Trends Panel Wave 119 file.

Reads the survey zip (or the .sav file) and writes weighted shares only. No answer of a respondent and no wording of a
question is written to any output.
"""
import tempfile, zipfile
from pathlib import Path
import pandas as pd
import pyreadstat

WAVE = "_W119"
ANSWERS = {"help": 1, "equal": 2, "hurt": 3, "not_sure": 9}


def load(path):
    path = Path(path)
    if not path.exists():
        raise SystemExit(f"missing input: {path}")
    cols = [c + WAVE for c in ("EMPLSIT", "INDUSTRYCOMBO", "AIWRK3_a", "AIWRK3_b", "AIWRK3_c", "WEIGHT")]
    with tempfile.TemporaryDirectory() as box:
        if path.suffix.lower() == ".zip":
            with zipfile.ZipFile(path) as z:
                sav = [n for n in z.namelist() if n.lower().endswith(".sav") and "__MACOSX" not in n]
                if len(sav) != 1:
                    raise SystemExit(f"the zip holds {len(sav)} .sav files, expected 1")
                path = Path(box) / "w.sav"
                path.write_bytes(z.read(sav[0]))
        d, m = pyreadstat.read_sav(str(path), usecols=cols, user_missing=True)
    # The file's own labels must agree with the codes used here, or the run stops. No label is written out.
    said = {k: m.variable_value_labels["AIWRK3_b" + WAVE][float(code)].lower() for k, code in ANSWERS.items()}
    order = {k: said[k].find("help") - said[k].find("hurt") for k in ("help", "hurt")}
    if not (order["help"] < 0 < order["hurt"] and "equal" in said["equal"] and "sure" in said["not_sure"]):
        raise SystemExit("the answer codes do not mean what this script expects")
    if "personally" not in m.column_names_to_labels["AIWRK3_b" + WAVE].lower():
        raise SystemExit("item b is not the item about the respondent")
    if "technology" not in m.variable_value_labels["INDUSTRYCOMBO" + WAVE][9.0].lower():
        raise SystemExit("industry 9 is not information and technology")
    d.columns = [c.replace(WAVE, "") for c in d.columns]
    if d.WEIGHT.isna().any() or (d.WEIGHT <= 0).any():
        raise SystemExit("weights are missing or not positive")
    return d


def shares(d, item="AIWRK3_b", weight="WEIGHT"):
    """Percent of all people in d by answer. People with no answer stay in the base."""
    w = d[weight] if weight else pd.Series(1.0, index=d.index)
    return {k: 100 * w[d[item] == code].sum() / w.sum() for k, code in ANSWERS.items()}


def table(d, item="AIWRK3_b", weight="WEIGHT"):
    """One row per industry among employed adults, then all employed adults and all adults."""
    work = d[d.EMPLSIT.isin([1, 2])]
    rows = {str(int(i)): (len(g), shares(g, item, weight)) for i, g in work.groupby("INDUSTRYCOMBO")}
    rows["employed"] = (len(work), shares(work, item, weight))
    rows["adults"] = (len(d), shares(d, item, weight))
    return pd.DataFrame([{"group": k, "people": n, **s} for k, (n, s) in rows.items()]).set_index("group")
