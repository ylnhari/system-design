#!/usr/bin/env python3
"""Check the site before committing.

    python scripts/check.py              # static checks on designs.json and every page
    python scripts/check.py --browser    # also open each page in Chromium (pip install playwright && playwright install chromium)

Exit code 1 if anything fails. Fix every FAIL before committing; WARN is advisory.
"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIRED_FIELDS = ["slug", "title", "question", "company", "date", "category", "tags", "difficulty", "desc", "status"]
REQUIRED_SECTIONS = ["problem", "requirements", "estimates", "api", "data", "architecture", "deep-dive", "scaling", "failures", "tradeoffs", "interview", "sources"]
fails, warns = [], []

def fail(m): fails.append(m)
def warn(m): warns.append(m)

def static():
    try:
        designs = json.load(open(os.path.join(ROOT, "designs.json"), encoding="utf-8"))
    except Exception as e:
        fail(f"designs.json does not parse: {e}"); return []
    if not isinstance(designs, list): fail("designs.json must be a JSON array"); return []
    slugs = set()
    for d in designs:
        name = d.get("slug", "?")
        for f in REQUIRED_FIELDS:
            if f not in d or d[f] in ("", None): fail(f"{name}: designs.json entry missing '{f}'")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", str(d.get("slug", ""))): fail(f"{name}: slug must be lowercase-hyphenated")
        if name in slugs: fail(f"{name}: duplicate slug")
        slugs.add(name)
        if d.get("difficulty") not in ("easy", "medium", "hard"): fail(f"{name}: difficulty must be easy, medium or hard")
        if d.get("status") not in ("draft", "done"): fail(f"{name}: status must be draft or done")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(d.get("date", ""))): fail(f"{name}: date must be YYYY-MM-DD")
        page = os.path.join(ROOT, "designs", name, "index.html")
        if not os.path.exists(page): fail(f"{name}: designs/{name}/index.html does not exist"); continue
        html = open(page, encoding="utf-8").read()
        for sec in REQUIRED_SECTIONS:
            if f'id="{sec}"' not in html: fail(f"{name}: missing <section id=\"{sec}\">")
        if "REPLACE" in html: fail(f"{name}: template placeholder REPLACE still present")
        if "../../assets/ds.css" not in html or "../../assets/kit.js" not in html: fail(f"{name}: must load ../../assets/ds.css and ../../assets/kit.js")
        if "SD.finish()" not in html: fail(f"{name}: page script must end with SD.finish()")
        for src in re.findall(r'<script[^>]+src="([^"]+)"', html):
            if src != "../../assets/kit.js": fail(f"{name}: external script {src} is not allowed")
        if "\ufffd" in html: fail(f"{name}: contains a U+FFFD replacement character; write it as &#xFFFD;")
        if not re.search(r'<a href="https?://', html.split('id="sources"')[-1]): warn(f"{name}: sources section has no external links")
    for folder in os.listdir(os.path.join(ROOT, "designs")):
        if not folder.startswith("_") and folder not in slugs: fail(f"designs/{folder}/ is not listed in designs.json")
    return [d["slug"] for d in designs if "slug" in d]

AUDIT = """(root)=>{const out=[];const R=e=>e.getBoundingClientRect();
 root.querySelectorAll('svg').forEach(svg=>{const sr=R(svg);const ts=[...svg.querySelectorAll('text')].filter(t=>t.textContent.trim()&&getComputedStyle(t).opacity!=='0');
  const rs=ts.map(t=>[t,R(t)]);
  rs.forEach(([t,r])=>{if(r.width&&(r.left<sr.left-1||r.right>sr.right+1||r.top<sr.top-1||r.bottom>sr.bottom+1))out.push('CLIP '+t.textContent.slice(0,40));});
  for(let i=0;i<rs.length;i++)for(let j=i+1;j<rs.length;j++){const a=rs[i][1],b=rs[j][1];const w=Math.min(a.right,b.right)-Math.max(a.left,b.left),h=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
   if(w>3&&h>3&&w*h>0.25*Math.min(a.width*a.height,b.width*b.height))out.push('OVERLAP '+rs[i][0].textContent.slice(0,30)+' | '+rs[j][0].textContent.slice(0,30));}
  const rects=[...svg.querySelectorAll('rect')].map(R);
  svg.querySelectorAll('text').forEach(t=>{if(!(t.getAttribute('style')||'').includes('on-fill'))return;const r=R(t);if(!r.width)return;
   const box=rects.filter(b=>b.left<=r.left+2&&b.top<=r.top+r.height/2&&b.bottom>=r.top+r.height/2&&b.right>r.left);
   if(box.length&&!box.some(b=>b.right>=r.right-1))out.push('SPILL '+t.textContent.slice(0,40));});});
 root.querySelectorAll('*').forEach(e=>{if(e.closest('svg'))return;const cs=getComputedStyle(e);if(cs.display==='none')return;
  if(e.scrollWidth>e.clientWidth+2&&cs.overflowX!=='visible'&&e.clientWidth>0)out.push('HTML-OVERFLOW '+e.className+' '+e.textContent.slice(0,40));});
 return out;}"""

def browser(slugs):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        warn("playwright not installed; skipped browser checks"); return
    targets = ["index.html"] + [f"designs/{s}/index.html" for s in slugs] + ["designs/_template/index.html"]
    with sync_playwright() as p:
        b = p.chromium.launch()
        for scheme in ("light", "dark"):
            for t in targets:
                pg = b.new_page(viewport={"width": 1440, "height": 900}, color_scheme=scheme)
                errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.goto("file://" + os.path.join(ROOT, t)); pg.wait_for_timeout(1200)
                found = set()
                def check():
                    for fig in pg.locator(".fig").all():
                        for i in fig.evaluate(AUDIT):
                            if not i.startswith("HTML-OVERFLOW"): found.add(i)
                check()
                for btn in pg.locator(".fig button").all():
                    try: btn.click(timeout=800); pg.wait_for_timeout(150); check()
                    except Exception: pass
                for e in errs: fail(f"{t} [{scheme}]: JS error: {e}")
                for i in sorted(found): fail(f"{t} [{scheme}]: {i}")
                pg.close()
        b.close()

if __name__ == "__main__":
    slugs = static()
    if "--browser" in sys.argv: browser(slugs)
    for w in warns: print("WARN", w)
    for f in fails: print("FAIL", f)
    print("OK" if not fails else f"{len(fails)} failure(s)")
    sys.exit(1 if fails else 0)
