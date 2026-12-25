"""Rule 5 by cause, from CDC WONDER (provisional), using winter.py's definitions.
Also a test of the exploratory flu/heart pattern on later winters. 2022-23 had already been seen by cause in winter.py, so only three of the four are new.
Prediction fixed before running: across the four winters 2022-23 to 2025-26,
extra flu/pneumonia deaths and extra heart deaths rise and fall together (positive correlation)."""
import html, json, re
from winter import D, H, days, excess
M = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
N = {"Diseases of heart": "heart", "Malignant neoplasms": "cancer", "Influenza and pneumonia": "flu_pneu", "Chronic lower respiratory": "lung", "Cerebrovascular": "stroke",
     "Alzheimer": "alzheimer", "Diabetes": "diabetes", "Nephritis": "kidney", "Septicemia": "sepsis", "Accidents": "accidents", "Intentional self-harm": "suicide", "COVID-19": "covid"}
W = {}
def rows(f):
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", (H / f"data/wonder/{f}.html").read_text(encoding="utf-8"), flags=re.S):
        yield [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", x))).strip() for x in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, flags=re.S)]
def put(lab, n, c):
    m = re.match(r"([A-Z][a-z]{2})\.?,? (20\d\d)", lab)
    if m and re.fullmatch(r"[\d,]+", n): W.setdefault((int(m[2]), M[m[1]]), {})[c] = int(n.replace(",", ""))
for r in rows("wonder_month_all"):
    if len(r) == 4: put(r[0], r[1], "all")
for r in rows("wonder_month_cause"):
    if len(r) == 5:
        c = next((v for k, v in N.items() if k in r[0]), None)
        if c: put(r[1], r[2], c)
for k in W:
    for c in ["all"] + list(N.values()): W[k].setdefault(c, 0)
m = {"all": "all_cause", "heart": "diseases_of_heart", "cancer": "malignant_neoplasms", "flu_pneu": "influenza_and_pneumonia", "stroke": "cerebrovascular_diseases", "lung": "chronic_lower_respiratory"}
print("months", len(W), min(W), max(W))
print("max |diff| vs data.cdc.gov, 2018-19:", {a: max(abs(W[y, mo][a] - D[y, mo][b]) for y in (2018, 2019) for mo in range(1, 13)) for a, b in m.items()})
out = {y: {c: excess(W, y, c) for c in ["all"] + list(N.values())} for y in range(2019, 2027)}
for y, v in out.items(): print(f"{y-1}-{y%100}", {c: (x["pct"], x["extra"]) for c, x in v.items() if x and c in ("all", "heart", "flu_pneu", "cancer", "lung", "stroke", "covid")})
Y = range(2023, 2027); T = {c: sum(out[y][c]["extra"] for y in Y) for c in out[2023]}
share = {c: (round(T[c] / 4), round(100 * T[c] / T["all"], 1)) for c in T}; print("MEAN of 4 recent winters (extra, share%)", share)
h, f = [out[y]["heart"]["extra"] for y in Y], [out[y]["flu_pneu"]["extra"] for y in Y]
def corr(a, b):
    p, q = sum(a) / len(a), sum(b) / len(b)
    return sum((i - p) * (j - q) for i, j in zip(a, b)) / (sum((i - p) ** 2 for i in a) * sum((j - q) ** 2 for j in b)) ** .5
P = range(2015, 2020); h0, f0 = [excess(D, y, "diseases_of_heart")["extra"] for y in P], [excess(D, y, "influenza_and_pneumonia")["extra"] for y in P]
res = dict(recent_r=round(corr(f, h), 2), all9_r=round(corr(f0 + f, h0 + h), 2), heart=h, flu=f, cancer_ratio=[round(out[y]["cancer"]["pct"] / out[y]["heart"]["pct"], 2) for y in Y], deaths_2014_2025=sum(D[y, mo]["all_cause"] for y in range(2014, 2018) for mo in range(1, 13)) + sum(W[y, mo]["all"] for y in range(2018, 2026) for mo in range(1, 13)))
print("LATER WINTERS", res)
json.dump(dict(winters=out, mean_recent=share, flu_heart=res), open(H / "out/wonder.json", "w"), indent=1)
