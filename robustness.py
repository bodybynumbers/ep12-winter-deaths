"""Checks on winter.py. The first block tests the rules under other definitions. The second is EXPLORATORY: thought of after seeing the results."""
import json
from winter import D, E, H, CAUSES, days, rate, excess
out = {}
def ex(w, s, c):
    a, b = rate(D, w, c), rate(D, s, c); return a, b, (a - b) * sum(days(*k) for k in w)
defs = {"Dec-Mar vs Jun-Sep": (lambda y: [(y-1,12),(y,1),(y,2),(y,3)], lambda y: [(y,6),(y,7),(y,8),(y,9)]),
        "Nov-Apr vs May-Oct": (lambda y: [(y-1,11),(y-1,12),(y,1),(y,2),(y,3),(y,4)], lambda y: [(y,m) for m in range(5,11)]),
        "Jan-Feb vs Jul-Aug": (lambda y: [(y,1),(y,2)], lambda y: [(y,7),(y,8)])}
for n, (w, s) in defs.items():
    t = {c: sum(sum(ex(w(y), S(y), c)[2] for S in (s, lambda z: s(z-1))) / 2 for y in range(2015, 2020)) / 5 for c in CAUSES}
    pc = {c: 100 * (sum(rate(D, w(y), c) for y in range(2015, 2020)) / sum((rate(D, s(y), c) + rate(D, s(y-1), c)) / 2 for y in range(2015, 2020)) - 1) for c in ("all_cause", "diseases_of_heart", "malignant_neoplasms")}
    out[n] = dict(extra_all=round(t["all_cause"]), heart_share=round(100*t["diseases_of_heart"]/t["all_cause"],1), flu_share=round(100*t["influenza_and_pneumonia"]/t["all_cause"],1), pct={k: round(v,1) for k, v in pc.items()})
    print(n, out[n])
W = range(2015, 2020)
h = [excess(D, y, "diseases_of_heart")["extra"] for y in W]; f = [excess(D, y, "influenza_and_pneumonia")["extra"] for y in W]
print("rule 3 every winter:", all(a > b for a, b in zip(h, f)), "ratio", [round(a / b, 1) for a, b in zip(h, f)])
ca = [excess(D, y, "malignant_neoplasms")["pct"] / excess(D, y, "diseases_of_heart")["pct"] for y in W]; print("rule 4 cancer/heart rise by winter", [round(x, 2) for x in ca])
print("coldest-to-hottest month", max((sum(D[y,m]["all_cause"] for y in range(2014,2020))/sum(days(y,m) for y in range(2014,2020)), m) for m in range(1,13)), min((sum(D[y,m]["all_cause"] for y in range(2014,2020))/sum(days(y,m) for y in range(2014,2020)), m) for m in range(1,13)))
print("deadliest month each year", {y: max(range(1,13), key=lambda m: D[y,m]["all_cause"]/days(y,m)) for y in range(2014, 2020)})
# exploratory
n = len(h); mh, mf = sum(h)/n, sum(f)/n
b = sum((a-mf)*(c-mh) for a, c in zip(f, h))/sum((a-mf)**2 for a in f); r = b*(sum((a-mf)**2 for a in f)/sum((c-mh)**2 for c in h))**.5
out["exploratory_flu_vs_heart"] = dict(flu=f, heart=h, r=round(r, 2), slope=round(b, 2), heart_if_no_flu=round(mh-b*mf))
print("EXPLORATORY", out["exploratory_flu_vs_heart"])
print("2020-21 (flu nearly absent, COVID peak): flu deaths/day any mention", rate(E, [(2020,12),(2021,1),(2021,2)], "flu"), "vs 2025", rate(E, [(2024,12),(2025,1),(2025,2)], "flu"), "heart", excess(D, 2021, "diseases_of_heart"))
json.dump(out, open(H / "out/robustness.json", "w"), indent=1)
