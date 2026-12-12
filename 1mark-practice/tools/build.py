#!/usr/bin/env python3
"""Validate bank, compute est seconds, build app/index.html, md/*.md, STATUS.md (and PDFs with --pdf).
Run from anywhere:  python3 tools/build.py [--pdf]"""
import json, glob, os, sys, html, subprocess, collections

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {
 "M": ["", "Real Numbers", "Polynomials", "Pair of Linear Equations", "Quadratic Equations", "Arithmetic Progressions", "Coordinate Geometry", "Triangles", "Circles", "Introduction to Trigonometry", "Applications of Trigonometry", "Areas Related to Circles", "Surface Areas and Volumes", "Statistics", "Probability"],
 "S": ["", "Chemical Reactions", "Acids, Bases, Salts", "Metals and Non-metals", "Carbon Compounds", "Life Processes", "Control and Coordination", "How Organisms Reproduce", "Heredity", "Light", "Human Eye", "Electricity", "Magnetic Effects", "Our Environment"]}
SUBN = {"M": ("maths", "Mathematics (Standard)"), "S": ("science", "Science")}
AR = ["Both A and R are true, and R is the correct explanation of A", "Both A and R are true, but R is not the correct explanation of A",
      "A is true, but R is false", "A is false, but R is true"]
SRC = {"PYQ", "Sample paper", "NCERT", "CBSE-style"}

def est(q):
    base = {"mcq": 60, "num": 90, "word": 90, "ar": 120}[q["type"]]
    t = base * {"e": .8, "m": 1.0, "h": 1.3}[q["diff"]] + (20 if q.get("fig") else 0) + (30 if q.get("calc") else 0)
    return int(round(t / 5.0) * 5)

def load():
    bank, errs = [], []
    for sub in "MS":
        for f in sorted(glob.glob(f"{R}/bank/{SUBN[sub][0]}/ch*.json")):
            items = json.load(open(f, encoding="utf-8"))
            for q in items:
                e = lambda m: errs.append(f"{q.get('id')}: {m}")
                for k in ("id", "sub", "ch", "type", "ans", "diff", "hint", "exp", "src", "ref"):
                    if k not in q: e("missing " + k)
                if q.get("src") not in SRC: e("bad src")
                if q.get("src") == "PYQ" and not q.get("conf"): e("PYQ needs conf")
                if q.get("diff") not in ("e", "m", "h"): e("bad diff")
                t = q.get("type")
                if t == "mcq":
                    if not q.get("q") or len(q.get("opts", [])) != 4 or q.get("opts") and not 0 <= q["ans"] < 4: e("bad mcq")
                    if len(set(q.get("opts", []))) != len(q.get("opts", [])): e("duplicate options")
                elif t == "ar":
                    if not (q.get("a") and q.get("r")) or q["ans"] not in range(4): e("bad ar")
                elif t == "num":
                    if not isinstance(q["ans"], (int, float)): e("num ans must be number")
                elif t == "word":
                    if not q.get("acc"): e("word needs acc")
                else: e("bad type")
                if q.get("sub") != sub: e("sub/folder mismatch")
                if not 1 <= q.get("ch", 0) < len(NAMES[sub]): e("bad chapter")
                q["est"] = est(q) if not errs else q.get("est", 0)
                bank.append(q)
    ids = [q["id"] for q in bank]
    for d in [i for i, c in collections.Counter(ids).items() if c > 1]: errs.append(f"duplicate id {d}")
    seen = {}
    for q in bank:
        key = (q.get("q") or q.get("a", "") + "|" + q.get("r", "")).strip().lower()
        if key in seen: errs.append(f"{q['id']}: duplicate of {seen[key]}")
        seen[key] = q["id"]
    return bank, errs

def save_est(bank):
    by = collections.defaultdict(list)
    for q in bank: by[(q["sub"], q["ch"])].append(q)
    for (sub, ch), items in by.items():
        json.dump(items, open(f"{R}/bank/{SUBN[sub][0]}/ch{ch:02d}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def build_app(bank):
    tpl = open(f"{R}/app/template.html", encoding="utf-8").read()
    js = json.dumps(bank, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    assert "/*BANK*/[]" in tpl
    import datetime
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    out = tpl.replace("/*BANK*/[]", js).replace('/*BUILD*/"dev"', json.dumps(stamp))
    open(f"{R}/app/index.html", "w", encoding="utf-8").write(out)
    pub = os.path.join(os.path.dirname(R), "1marktest")  # published copy, repo-root folder 1marktest/
    os.makedirs(pub, exist_ok=True)
    open(f"{pub}/index.html", "w", encoding="utf-8").write(out)

def opt_lines(q):
    return AR if q["type"] == "ar" else q.get("opts", [])

def build_md(bank):
    os.makedirs(f"{R}/md", exist_ok=True)
    for sub in "MS":
        out = [f"# {SUBN[sub][1]} · 1-mark bank\nFormat: id [diff·source·conf] question | options | ans | hint | exp | ref. diff e/m/h are estimated.\n"]
        for ch in range(1, len(NAMES[sub])):
            items = [q for q in bank if q["sub"] == sub and q["ch"] == ch]
            if not items: continue
            out.append(f"\n## Ch{ch} {NAMES[sub][ch]} ({len(items)})")
            for q in items:
                if q["type"] == "ar": body = f"A: {q['a']} R: {q['r']}"
                else: body = q["q"]
                if q["type"] in ("mcq", "ar"):
                    o = " ".join(f"{'ABCD'[i]}) {t}" for i, t in enumerate(q.get("opts", []))) if q["type"] == "mcq" else "std-AR"
                    a = "ABCD"[q["ans"]]
                else: o, a = "typed", str(q["ans"]) + (" " + q.get("unit", "") if q.get("unit") else "")
                out.append(f"- {q['id']} [{q['diff']}·{q['src']}·{q.get('conf', '-')}{'·fig' if q.get('fig') else ''}] {body} | {o} | {a} | {q['hint']} | {q['exp']} | {q['ref']}")
        open(f"{R}/md/{SUBN[sub][0]}.md", "w", encoding="utf-8").write("\n".join(out) + "\n")

def build_status(bank):
    L = ["# STATUS", "Target: 1000 per subject. Counts per chapter (PYQ / other).", ""]
    for sub in "MS":
        tot = [q for q in bank if q["sub"] == sub]
        pyq = sum(q["src"] == "PYQ" for q in tot)
        L += [f"## {SUBN[sub][1]}: {len(tot)} / 1000 · PYQ {pyq} · other {len(tot) - pyq}", "| Ch | Name | PYQ | Other |", "|---|---|---|---|"]
        for ch in range(1, len(NAMES[sub])):
            it = [q for q in tot if q["ch"] == ch]; p = sum(q["src"] == "PYQ" for q in it)
            L.append(f"| {ch} | {NAMES[sub][ch]} | {p} | {len(it) - p} |")
        L.append("")
    L += ["Notes: PYQ wording comes from third-party copies of board papers (conf sec) or unconfirmed paper code (conf low); official CBSE PDFs were unreachable.", ""]
    open(f"{R}/STATUS.md", "w", encoding="utf-8").write("\n".join(L))

CSS = """@page{size:A4;margin:16mm 14mm 18mm;@bottom-center{content:"Page " counter(page) " of " counter(pages);font:9pt sans-serif;color:#666}}
body{font:11.5pt/1.45 "DejaVu Sans","Noto Sans",sans-serif;color:#111}h1{font-size:18pt;margin:0 0 2pt}h2{font-size:13pt;border-bottom:1.5px solid #333;margin:16pt 0 6pt;padding-bottom:2pt}
.q{break-inside:avoid;margin:9pt 0}.o{margin-left:16pt}.ar{margin:2pt 0}.fig{width:55mm;margin:4pt 0}.fig svg{width:100%;height:auto}
.a{margin:3pt 0 0 16pt;font-size:10.5pt;color:#0a5}.m{margin-left:16pt;font-size:9.5pt;color:#555}.meta{color:#555;font-size:10pt}"""

def pdf_html(bank, sub, answers):
    n = [0]; h = [f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>"]
    items = [q for q in bank if q["sub"] == sub]
    h.append(f"<h1>CBSE Class 10 · {SUBN[sub][1]} · 1-Mark Questions{' with Answers' if answers else ''}</h1><div class='meta'>{len(items)} questions · {len(items)} marks · all questions compulsory. Questions tagged Board question come from CBSE papers; wording is from secondary copies, lightly normalised.</div>")
    for ch in range(1, len(NAMES[sub])):
        it = [q for q in items if q["ch"] == ch]
        if not it: continue
        h.append(f"<h2>Chapter {ch}: {html.escape(NAMES[sub][ch])}</h2>")
        for q in it:
            n[0] += 1
            h.append("<div class='q'>")
            if q["type"] == "ar":
                h.append(f"<div><b>{n[0]}.</b> <i>Assertion (A):</i> {html.escape(q['a'])}</div><div class='ar' style='margin-left:16pt'><i>Reason (R):</i> {html.escape(q['r'])}</div>")
                for i, t in enumerate(AR): h.append(f"<div class='o'>({'ABCD'[i]}) {html.escape(t)}</div>")
            else:
                h.append(f"<div><b>{n[0]}.</b> {html.escape(q['q'])}</div>")
            if q.get("fig"): h.append(f"<div class='fig'>{q['fig'].replace('currentColor', '#111').replace('var(--bg,#fff)', '#fff')}</div>")
            if q["type"] == "mcq":
                for i, t in enumerate(q["opts"]): h.append(f"<div class='o'>({'ABCD'[i]}) {html.escape(t)}</div>")
            elif q["type"] in ("num", "word"): h.append("<div class='o'>Answer: ____________</div>")
            if answers:
                ans = "ABCD"[q["ans"]] if q["type"] in ("mcq", "ar") else str(q["ans"]) + (" " + q.get("unit", "") if q.get("unit") else "")
                tag = ("Board question · " + q["ref"]) if q["src"] == "PYQ" else q["src"] + (" · " + q["ref"] if q["ref"] != q["src"] else "")
                if q.get("conf") == "low": tag += " (paper code unconfirmed)"
                h.append(f"<div class='a'><b>Answer: {html.escape(ans)}</b> — {html.escape(q['exp'])}</div><div class='m'>{html.escape(tag)}</div>")
            h.append("</div>")
    h.append("</body></html>")
    return "".join(h)

def build_pdf(bank):
    os.makedirs(f"{R}/pdf", exist_ok=True)
    for sub in "MS":
        for ans in (False, True):
            name = f"CBSE_Class10_{SUBN[sub][0].capitalize()}_1Mark_{'Questions_with_Answers' if ans else 'Question_Paper'}"
            hp = f"/tmp/{name}.html"; open(hp, "w", encoding="utf-8").write(pdf_html(bank, sub, ans))
            subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={R}/pdf/{name}.pdf", f"file://{hp}"],
                           check=True, capture_output=True, timeout=120)

if __name__ == "__main__":
    bank, errs = load()
    if errs:
        print("VALIDATION FAILED"); [print(" ", x) for x in errs]; sys.exit(1)
    save_est(bank); build_app(bank); build_md(bank); build_status(bank)
    if "--pdf" in sys.argv: build_pdf(bank)
    c = collections.Counter((q["sub"], q["src"]) for q in bank)
    print("OK", len(bank), "questions", dict(c))
