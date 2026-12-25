"""US winter deaths by cause. The rules were set on 23 Dec 2026, before the first run.

Run: python3 -I winter.py     Reads data/*.json (CDC, data.cdc.gov). Writes out/results.json.
Winter = Dec-Feb, summer = Jun-Aug. Deaths PER DAY. Each winter is compared with the mean of the summers before and after it.
"""
import calendar, json
from pathlib import Path
H = Path(__file__).resolve().parent
A, B = (json.load(open(H / f"data/{f}.json")) for f in ("bxq8-mugm", "9dzk-mvmi"))
R = json.load(open(H / "data/r8kw-7aab_month.json"))
CAUSES = ["all_cause", "natural_cause", "diseases_of_heart", "malignant_neoplasms", "cerebrovascular_diseases", "chronic_lower_respiratory",
          "alzheimer_disease", "influenza_and_pneumonia", "other_diseases_of_respiratory", "diabetes_mellitus", "nephritis", "septicemia",
          "accidents_unintentional", "intentional_self_harm_suicide", "symptoms_signs_and_abnormal", "covid_19_underlying_cause"]
D = {}
for r in A + B:
    r = {("nephritis" if k.startswith("nephritis") else k): v for k, v in r.items()}
    D[int(r["year"]), int(r["month"])] = {c: int(float(r.get(c) or 0)) for c in CAUSES}
E = {}
for r in R:
    y, m = int(r["start_date"][:4]), int(r["start_date"][5:7])
    g = lambda k: int(float(r.get(k) or 0))
    E[y, m] = {"all_cause": g("total_deaths"), "flu": g("influenza_deaths"), "pneumonia": g("pneumonia_deaths"), "covid": g("covid_19_deaths")}
days = lambda y, m: calendar.monthrange(y, m)[1]
def rate(T, months, c):
    return sum(T[k][c] for k in months) / sum(days(*k) for k in months) if all(k in T for k in months) else None
win = lambda y: [(y - 1, 12), (y, 1), (y, 2)]           # winter named by its January
smr = lambda y: [(y, 6), (y, 7), (y, 8)]
def excess(T, y, c, one_sided=False):
    w, s0, s1 = rate(T, win(y), c), rate(T, smr(y - 1), c), rate(T, smr(y), c)
    if w is None or s0 is None or (s1 is None and not one_sided): return None
    s = s0 if s1 is None else (s0 + s1) / 2
    n = sum(days(*k) for k in win(y))
    return dict(winter=round(w, 1), summer=round(s, 1), pct=round(100 * (w / s - 1), 1) if s else None, extra=round((w - s) * n), beats_both=w > s0 and (s1 is None or w > s1))
out = {"year_totals": {y: {c: sum(D[y, m][c] for m in range(1, 13)) for c in ("all_cause", "diseases_of_heart", "malignant_neoplasms", "influenza_and_pneumonia")} for y in range(2014, 2020)}}
out["winters"] = {y: {c: excess(D, y, c) for c in CAUSES} for y in range(2015, 2024)}
pre = range(2015, 2020)
tot = {c: sum(out["winters"][y][c]["extra"] for y in pre) for c in CAUSES}
out["pre_covid"] = {c: dict(extra_per_winter=round(tot[c] / 5), share=round(100 * tot[c] / tot["all_cause"], 1),
    pct_mean=round(sum(out["winters"][y][c]["pct"] or 0 for y in pre) / 5, 1)) for c in CAUSES}
out["month_per_day_2014_19"] = {c: [round(sum(D[y, m][c] for y in range(2014, 2020)) / sum(days(y, m) for y in range(2014, 2020)), 1) for m in range(1, 13)]
                                for c in ("all_cause", "diseases_of_heart", "malignant_neoplasms", "influenza_and_pneumonia")}
out["recent"] = {y: {c: excess(E, y, c) for c in ("all_cause", "flu", "pneumonia", "covid")} for y in range(2021, 2027)}
(H / "out").mkdir(exist_ok=True)
json.dump(out, open(H / "out/results.json", "w"), indent=1)
if __name__ == "__main__":
    print("YEAR TOTALS"); [print(y, v) for y, v in out["year_totals"].items()]
    print("\nWINTERS (pct, extra deaths)")
    for y, v in out["winters"].items(): print(y, {c[:14]: (x["pct"], x["extra"], x["beats_both"]) if x else None for c, x in v.items() if c in CAUSES[:8]})
    print("\nPRE-COVID, mean of 5 winters"); [print(f"{c:32}", v) for c, v in out["pre_covid"].items()]
    print("\nPER DAY BY MONTH 2014-19"); [print(c, v) for c, v in out["month_per_day_2014_19"].items()]
    print("\nRECENT"); [print(y, v) for y, v in out["recent"].items()]
