"""python3 test/run_test.py : made-up data only, no download needed. Each case has a known answer."""
import sys, tempfile
from pathlib import Path
import pandas as pd
import pyreadstat
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "code"))
import survey, headline as H

bad = 0
def case(name, got, want):
    global bad
    ok = got == want
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else f"got {got}, expected {want}")

# survey: weights count, people without an answer stay in the base, people without a job stay out
lab = {1.0: "help, not hurt", 2.0: "equal", 3.0: "hurt, not help", 9.0: "sure of nothing", 99.0: "none"}
d = pd.DataFrame({"EMPLSIT_W119": [1., 2, 1, 1, 5], "INDUSTRYCOMBO_W119": [9., 9, 9, 1, None], "AIWRK3_a_W119": [1.] * 5,
                  "AIWRK3_b_W119": [1., 3, 99, 2, 1], "AIWRK3_c_W119": [1.] * 5, "WEIGHT_W119": [2., 1, 1, 1, 9]})
def write(path, labels):
    pyreadstat.write_sav(d, str(path), column_labels=["", "", "", "made-up, personally", "", ""],
                         variable_value_labels={"AIWRK3_b_W119": labels, "INDUSTRYCOMBO_W119": {9.0: "made-up technology"}})
with tempfile.TemporaryDirectory() as box:
    f = Path(box) / "a.sav"
    write(f, lab)
    t = survey.table(survey.load(f))
    case("weighted shares", (t.help["9"], t.hurt["9"], t.people["9"], t.people["employed"]), (50.0, 25.0, 3, 4))
    write(f, {**lab, 1.0: lab[3.0], 3.0: lab[1.0]})
    try:
        survey.load(f); case("a file with exchanged codes stops the run", "ran", "stopped")
    except SystemExit:
        case("a file with exchanged codes stops the run", "stopped", "stopped")

# crosswalk: the most literal pattern wins; residual patterns take the rest; a real tie stops the run
pats = {"0010": ["11-10XX"], "0020": ["11-1021"], "0440": ["11-XXXX", "11-1031"], "0060": ["11-2030"]}
case("crosswalk", H.assign_soc(["11-1011", "11-1021", "11-1031", "11-2032", "11-9199", "13-1011"], pats),
     {"11-1011": "0010", "11-1021": "0020", "11-1031": "0440", "11-2032": "0060", "11-9199": "0440"})
try:
    H.assign_soc(["11-1011"], {"1": ["11-10XX"], "2": ["11-1010"], "3": ["11-101X"]}); case("tie in the crosswalk", "ran", "stopped")
except SystemExit:
    case("tie in the crosswalk", "stopped", "stopped")

six = pd.DataFrame({"a": [1., 4., 2., 4.]}, index=["11-0001", "11-0002", "12-0001", "12-0002"])
r, simple = H.to_cps(six, {"11-0001": "A", "11-0002": "A", "12-0001": "B", "12-0002": "B"}, pd.Series({"11-0001": 100., "11-0002": 200., "12-0001": 5.}))
case("employment weights, and simple means when a figure is missing", (r.a["A"], r.a["B"], simple), (3.0, 3.0, ["B"]))
_, rel = H.relative_importance(pd.DataFrame({"x": [1.], "y": [2.], "z": [5.]}), {"x": "low", "y": "medium", "z": "high"})
case("relative importance", rel.iloc[0].tolist(), [0.125, 0.25, 0.625])
case("ties at the cut all in", H.top(pd.Series({"a": 3, "b": 2, "c": 2, "d": 1}), 2), {"a", "b", "c"})
print("all passed" if not bad else f"{bad} failed")
sys.exit(bool(bad))
