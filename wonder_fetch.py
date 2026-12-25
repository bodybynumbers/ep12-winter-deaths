"""Fetch monthly US deaths by cause from CDC WONDER (Provisional Mortality, D176).

This accepts CDC WONDER's data-use terms for you, so read them first: statistical use only, no re-identification, never publish counts of 9 or fewer.
Usage: python3 -I wonder_fetch.py <out_dir>
"""
import html, re, subprocess, sys, tempfile, time, urllib.parse
from pathlib import Path
BASE = "https://wonder.cdc.gov"
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
jar = tempfile.mktemp()
def curl(url, params=None):
    c = ["curl", "-s", "-L", "-m", "200", "-b", jar, "-c", jar, "-e", BASE + "/controller/datarequest/D176", url]
    if params is not None: c[1:1] = ["--data-binary", "@-"]
    return subprocess.run(c, input=urllib.parse.urlencode(params or []).encode(), capture_output=True).stdout.decode("utf-8", "replace")
att = lambda tag, k: (lambda m: html.unescape(m[1]) if m else None)(re.search(rf'\b{k}="([^"]*)"', tag))
def form(s):
    m = re.search(r'<form[^>]*id="wonderform"[^>]*>', s); body = s[m.end():s.index("</form>", m.end())]
    P = []
    for t in re.findall(r"<input[^>]*>", body):
        n, ty = att(t, "name"), (att(t, "type") or "text").lower()
        if not n or ty in ("submit", "button", "image", "reset") or re.search(r"\bdisabled\b", t): continue
        if ty in ("radio", "checkbox") and not re.search(r"\bchecked\b", t): continue
        P.append((n, att(t, "value") or ""))
    for n, b in re.findall(r'<select[^>]*\bname="([^"]+)"[^>]*>(.*?)</select>', body, flags=re.S):
        P += [(n, att(o, "value") or "") for o in re.findall(r"<option[^>]*>", b) if re.search(r"\bselected\b", o)]
    P += [(n, "") for n in re.findall(r'<textarea[^>]*\bname="([^"]+)"', body)]
    return BASE + att(m[0], "action"), P
curl(BASE + "/mcd-icd10-provisional.html")
page = curl(BASE + "/controller/datarequest/D176", [("stage", "about"), ("saved_id", ""), ("action-I Agree", "I Agree")])
url, P = form(page)
print("fields", len(P), "| stage", [v for k, v in P if k == "stage"], "| B_1", [v for k, v in P if k == "B_1"])
ONLY = sys.argv[2:]
CAUSES = ["GR113-" + x for x in ("010", "019", "046", "052", "054", "070", "076", "082", "097", "112", "124", "137")]
for i, (name, b1, b2) in enumerate((("wonder_month_all", "D176.V1-level2", "*None*"), ("wonder_month_cause", "D176.V4", "D176.V1-level2"))):
    if ONLY and name not in ONLY: continue
    if i and not ONLY: time.sleep(16)      # WONDER asks for at least 15 s between queries
    over = {"B_1": b1, "B_2": b2, "B_3": "*None*", "B_4": "*None*", "B_5": "*None*", "O_timeout": "600"}
    if b1 == "D176.V4": over.update({"O_ucd": "D176.V4", "V_D176.V4": None})
    s = curl(url, [(k, v) for k, v in P if k not in over] + [(k, v) for k, v in over.items() if v is not None] + ([("V_D176.V4", x) for x in CAUSES] if b1 == "D176.V4" else []) + [("action-Send", "Send")])
    (out / f"{name}.html").write_text(s, encoding="utf-8")
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", s, flags=re.S)
    print(name, re.findall(r"<title>(.*?)</title>", s)[:1], len(rows), "rows")
    clean = lambda r: [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", c))).strip()[:50] for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, flags=re.S)]
    for r in rows[:5] + rows[-3:]: print("  ", clean(r)[:7])
