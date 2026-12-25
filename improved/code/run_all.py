"""python3 code/run_all.py <inputs folder> [<output folder>]

Computes the two numbers and every side check, and writes them beside the printed ones."""
import re, sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import survey, headline as H

if len(sys.argv) not in (2, 3):
    raise SystemExit(__doc__)
INP = Path(sys.argv[1])
OUT = Path(sys.argv[2]) if len(sys.argv) == 3 else Path(__file__).resolve().parent.parent / "out"
OUT.mkdir(parents=True, exist_ok=True)
lines = []
say = lambda s="": (lines.append(s), print(s))
whole = lambda x: int(np.floor(x + 0.5))
flat = lambda s: re.sub(r"\s+", " ", s)


def check(name, ours, printed, ok):
    say(f"{'PASS' if ok else 'MISS'}  {name}: {ours} against {printed}")
    return ok


pages = [flat(p) for p in H.pdf_text(INP / "report" / "report.pdf")]


def printed(page, rx):
    m = re.search(rx, pages[page - 1])
    if not m:
        raise SystemExit(f"a printed number was not found on page {page}")
    return m


# ---- Part 1
say("PART 1. Workers in information and technology, AI at work will ... them personally")
d = survey.load(INP / "survey" / "W119_Dec22.zip")
t = survey.table(d)
p_help = int(printed(18, r"\((\d+)%\) of workers in the information and technology sector")[1])
p_hurt = int(printed(19, r"only (\d+)% said it will hurt")[1])
main1 = [check("MAIN help more than hurt, percent", f"{t.help['9']:.2f}", p_help, whole(t.help["9"]) == p_help),
         check("MAIN hurt more than help, percent", f"{t.hurt['9']:.2f}", p_hurt, whole(t.hurt["9"]) == p_hurt)]
# The numbers of the chart on page 19 are drawn, not text, and are not ours to pass on. This check runs only when the reader has typed
# them in inputs/printed/page19.tsv: columns industry_code (the code in the survey file, or all), help, equal, hurt, not_sure.
typed = INP / "printed" / "page19.tsv"
if typed.exists():
    chart = pd.read_csv(typed, sep="\t", dtype=str).set_index("industry_code").astype(int)
    rows = []
    for g in chart.index:
        for base in (["employed", "adults"] if g == "all" else [g]):
            for a in chart.columns:
                rows.append(("all, base " + base if g == "all" else "industry " + g, a, chart.loc[g, a], t.loc[base, a]))
    r = pd.DataFrame(rows, columns=["group", "answer", "printed", "ours"])
    r["same"] = r.ours.map(whole) == r.printed
    ind = r[r.group.str.startswith("industry")]
    check("chart of page 19, ten industries, shares that round to the printed number", int(ind.same.sum()), len(ind), ind.same.all())
    for base in ("employed", "adults"):
        x = r[r.group == "all, base " + base]
        say(f"INFO  row 'All workers' of the chart, computed on {base}: {', '.join(f'{v:.1f}' for v in x.ours)}; "
            f"{int(x.same.sum())} of {len(x)} round to the printed number")
    r.assign(ours=r.ours.round(2), rounds_to_printed=r.same.map({True: "passed", False: "failed"})).drop(columns=["printed", "same"]).to_csv(
        OUT / "survey_shares.tsv", sep="\t", index=False)
else:
    say("SKIP  chart of page 19: its numbers are not typed in inputs/printed/page19.tsv, see section 7 of the report")
n_emp = int(printed(41, r"EMPLSIT=1-2\) \[N=([\d,]+)\]")[1].replace(",", ""))
check("employed adults in the file", t.people["employed"], n_emp, t.people["employed"] == n_emp)
say(f"INFO  people in information and technology: {t.people['9']}")
for name, tt, g in (("item a in place of b", survey.table(d, "AIWRK3_a"), "9"), ("item c in place of b", survey.table(d, "AIWRK3_c"), "9"),
                    ("industry 1 in place of 9", t, "1")):
    bad = whole(tt.help[g]) == p_help and whole(tt.hurt[g]) == p_hurt
    say(f"{'MISS' if bad else 'PASS'}  must fail, {name}: {tt.help[g]:.2f} and {tt.hurt[g]:.2f}")
u = survey.table(d, weight=None)
say(f"INFO  without weights: {u.help['9']:.2f} and {u.hurt['9']:.2f}")

# ---- Part 2
say()
say("PART 2. Share of US workers in the jobs most exposed to AI, 2022")
b = H.build(INP)
k = H.rank(b)
w = k["matched"]
main2 = H.share(w, k["high"])
p_main = int(printed(6, r"In 2022, (\d+)% of American workers")[1])
ok2 = check("MAIN share in the most exposed jobs, percent", f"{main2:.2f}", p_main, whole(main2) == p_main)
low = H.share(w, k["low"])
p_low = int(printed(6, r"(\d+)% of workers have jobs that are the least")[1])
check("share in the least exposed jobs, percent", f"{low:.2f}", p_low, whole(low) == p_low)
check("O*NET occupations", len(b["eight"]), 873, len(b["eight"]) == int(printed(32 - 1, r"After the (\d+) O\*NET")[1]))
say(f"INFO  six-digit occupations: {len(b['six'])} against 'about 750'; not placed in a CPS occupation: "
    f"{', '.join(sorted(set(b['six'].index) - set(b['code_of']))) or 'none'}")
n_occ = int(printed(31, r"ratings for (\d+) four-digit")[1])
check("CPS occupations ranked", len(k["rel"]), n_occ, len(k["rel"]) == n_occ)
n_hi = int(printed(46, r"among the (\d+) jobs")[1]); n_lo = int(printed(44, r"among the (\d+) jobs")[1])
check("most exposed occupations", len(k["high"]), n_hi, len(k["high"]) == n_hi)
check("least exposed occupations", len(k["low"]), n_lo, len(k["low"]) == n_lo)
tot = w.PWSSWGT.sum() / 1e6
allw = b["workers"].PWSSWGT.sum() / 1e6
check("workers in the ranked occupations, millions", f"{tot:.1f}", 148, whole(tot) == int(printed(31, r"employed (\d+) million")[1]))
check("all employed, millions", f"{allw:.1f}", 158, whole(allw) == 158)
hi = w[w.occ.isin(k["high"])]
for sex, name, rx in ((1, "men", r"nearly (\d+) million men"), (2, "women", r"([\d.]+) million women")):
    v = hi.loc[hi.PESEX == sex, "PWSSWGT"].sum() / 1e6
    p = float(printed(15, rx)[1])
    check(f"{name} in the most exposed jobs, millions (within 4 percent)", f"{v:.2f}", p, abs(v / p - 1) <= 0.04)
eight_mean, _ = H.relative_importance(b["eight"], b["groups"])
code = "17-3013.00"
p = printed(30 - 1, r"low exposure – ([\d.]+); medium exposure – ([\d.]+); and high exposure – ([\d.]+)\.")
for i, g in enumerate(H.GROUPS):
    check(f"mechanical drafters, {g}", f"{eight_mean.loc[code, g]:.2f}", p[i + 1], f"{eight_mean.loc[code, g]:.2f}" == p[i + 1])

# groups of page 13: the numbers stand in the PDF in the order of the rows, first the least and then the most exposed
raw = b["pages"][12]
nums = [int(x) for x in re.findall(r"(?m)^(\d+)%?\s*$", raw[raw.index("PEW RESEARCH CENTER", raw.index("Note:")):])]
masks = H.by_group(w)
raw6 = [int(x) for x in re.findall(r"(?m)^(\d+)%?\s*$", b["pages"][5][b["pages"][5].index("Note:"):])]   # after the note: the chart


def group_shares(kk):
    """The 26 shares by group for a ranking kk, beside the printed ones."""
    out = []
    for col, occs, vals in (("least", kk["low"], nums[:len(masks)]), ("most", kk["high"], nums[len(masks):2 * len(masks)])):
        out += [(g, col, v, H.share(w[m], occs)) for (g, m), v in zip(masks.items(), vals)]
    out += [("25 and older, " + g, "most", v, H.share(w[m], kk["high"])) for (g, m), v in zip(H.by_education(w).items(), raw6[9:13])]
    t = pd.DataFrame(out, columns=["group", "exposure", "printed", "ours"])
    t["same"] = t.ours.map(whole) == t.printed
    return t


g = group_shares(k)
g["points_apart"] = (g.ours - g.printed).abs().round(2)
check("shares by group on pages 6 and 13 that round to the printed number", int(g.same.sum()), len(g), g.same.all())
say(f"INFO  largest distance from a printed share by group, in points: {g.points_apart.max():.2f}")
g.assign(ours=g.ours.round(2), rounds_to_printed=g.same.map({True: "passed", False: "failed"})).drop(columns=["printed", "same", "points_apart"]).to_csv(OUT / "headline_groups.tsv", sep="\t", index=False)


# the 20 examples of each group, pages 44 and 46
def key(s):
    s = re.sub(r"childcare", "child care", s.lower().replace("skincare", "skin care").replace("elevator and escalator", "elevator"))
    return frozenset(x.rstrip("s") for x in re.findall(r"[a-z]+", s) if x not in {"and", "or", "the", "of", "other", "all", "related"}) | (
        {"_other"} if s.startswith("other") else set())


names = {key(b["title"][c]): c for c in b["title"] if c in k["rel"].index}
for page, name, occs in ((44, "low", k["low"]), (46, "high", k["high"])):
    raw = b["pages"][page - 1]
    a = raw.index(f"20 occupations most likely to have {name} exposure")
    ex = [x.strip() for x in raw[a:raw.index("Note:", a)].split("\n")[1:] if x.strip()]
    code = {x: names.get(key(x)) for x in ex}
    lost = [x for x, c in code.items() if c is None]
    out_of = [x for x, c in code.items() if c is not None and c not in occs]
    check(f"example occupations of page {page} in our group", len(ex) - len(lost) - len(out_of), len(ex), not lost and not out_of)
    say(f"INFO    no occupation of that name: {'; '.join(lost) or 'none'} | outside our group: {'; '.join(out_of) or 'none'}")

# tests that must fail, and diagnostics
swap = lambda a, z: {i: {a: z, z: a}.get(x, x) for i, x in b["groups"].items()}
for name, gg in (("low list used as the high list", swap("low", "high")), ("high and medium lists exchanged", swap("medium", "high"))):
    v = H.share(w, H.rank(b, groups=gg)["high"])
    say(f"{'MISS' if whole(v) == p_main else 'PASS'}  must fail, {name}: {v:.2f}")
# A wrong variant that the headline alone does not catch: activities summed, not averaged, in each group before step 3 (added in the second check)
z = k["mean"].mul(pd.Series(H.SIZES))
z = z.div(z.sum(axis=1), axis=0)
wrong = dict(high=H.top(z.high, len(k["high"])), low=H.top(z.low, len(k["low"])))
gw = group_shares(wrong)
say(f"INFO  wrong variant, sums of ratings in place of means: {H.share(w, wrong['high']):.2f}, which also rounds to {whole(H.share(w, wrong['high']))}; "
    f"shares by group that round to the printed number: {int(gw.same.sum())} of {len(gw)}; men and women in the most exposed jobs, millions: "
    + " and ".join(f"{w.loc[w.occ.isin(wrong['high']) & (w.PESEX == s), 'PWSSWGT'].sum() / 1e6:.2f}" for s in (1, 2)))
rng = np.random.default_rng(35)
size = w.groupby("occ").PWSSWGT.sum() / w.PWSSWGT.sum() * 100
draws = np.array([rng.choice(size.values, len(k["high"]), replace=False).sum() for _ in range(10_000)])
say(f"INFO  random draws of {len(k['high'])} occupations: middle {np.median(draws):.1f} percent, {100 * np.mean([whole(x) == p_main for x in draws]):.1f} percent of draws round to {p_main}")
say(f"DIAG  composite weight PWCMPWGT: {H.share(w, k['high'], 'PWCMPWGT'):.2f}")
s = H.rank(b, ratings=H.to_cps(b["six"], b["code_of"], b["emp"], weighted=False)[0])
say(f"DIAG  simple means in place of employment weights: {H.share(s['matched'], s['high']):.2f}")
say(f"DIAG  one occupation fewer: {H.share(w, H.top(k['rel'].high, len(k['high']) - 1)):.2f}; one more: {H.share(w, H.top(k['rel'].high, len(k['high']) + 1)):.2f}")
say(f"DIAG  all employed with the composite weight, millions: {b['workers'].PWCMPWGT.sum() / 1e6:.1f} (the official 158 is made with it)")
drops = []
for _ in range(2_000):
    keep = rng.permutation(k["rel"].index)[:n_occ]
    rel = k["rel"].loc[keep].high
    v = size.reindex(keep)
    drops.append(100 * v[list(H.top(rel, -(-n_occ // 4)))].sum() / v.sum())
drops = np.array(drops)
say(f"DIAG  {len(k['rel']) - n_occ} occupations left out at random, so that {n_occ} remain, 2,000 times: middle {np.median(drops):.2f}, "
    f"from {np.percentile(drops, 2.5):.2f} to {np.percentile(drops, 97.5):.2f}; {100 * np.mean([whole(x) == p_main for x in drops]):.0f} percent round to {p_main}")
say(f"DIAG  over all employed: {100 * hi.PWSSWGT.sum() / b['workers'].PWSSWGT.sum():.2f}")
say(f"INFO  CPS occupations with several members and simple means: {len(b['simple'])}")
miss = b["workers"][~b["workers"].occ.isin(k["rel"].index)].groupby("occ").PWSSWGT.sum().sort_values(ascending=False) / 1e6
say(f"INFO  CPS occupations with workers and no O*NET rating: {len(miss)}, {miss.sum():.1f} million; largest: " +
    "; ".join(f"{b['title'].get(c, c)} {v:.2f}" for c, v in miss.head(6).items()))
o = k["rel"].round(4).add_prefix("relative_").join(k["mean"].round(3).add_prefix("mean_"))
o.insert(0, "title", [b["title"][c] for c in o.index])
o["workers_thousand"] = (w.groupby("occ").PWSSWGT.sum() / 1e3).round(1)
o["most"], o["least"] = o.index.isin(k["high"]).astype(int), o.index.isin(k["low"]).astype(int)
o.sort_values("relative_high", ascending=False).to_csv(OUT / "occupations.tsv", sep="\t", index_label="cps_code")
say()
say(f"RESULT  part 1 {'matches' if all(main1) else 'misses'}; part 2 {'matches' if ok2 else 'misses'}")
(OUT / "checks.txt").write_text("\n".join(lines) + "\n")
