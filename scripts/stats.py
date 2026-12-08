"""Genera assets/stats.svg (tarjetas otoñales con esquinas redondeadas) usando la API pública de GitHub."""
import json, os, sys, urllib.request
from datetime import datetime, timezone
from xml.sax.saxutils import escape
from i18n import lang, badge

USER = os.environ.get("GH_USER") or (sys.argv[1] if len(sys.argv) > 1 else "Vegalh26")
TOKEN = os.environ.get("GITHUB_TOKEN")
OUT = os.environ.get("OUT", "assets/stats.svg")
PALETTE = ["#C1440E", "#D98324", "#E8B04F", "#7C8F4A", "#A68A64", "#8B5E3C"]

def api(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={"User-Agent": "profile-stats", "Accept": "application/vnd.github+json"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

if os.environ.get("SAMPLE") == "1":  # solo para una vista previa inicial; el workflow NO lo usa
    user = {"public_repos": 12, "followers": 8, "created_at": "2023-09-25T00:00:00Z"}
    stars = 5
    langs = {"Python": 40, "JavaScript": 25, "Kotlin": 15, "C#": 12, "Dart": 8}
    years = 3
else:
    user = api(f"/users/{USER}")
    repos, page = [], 1
    while True:
        batch = api(f"/users/{USER}/repos?per_page=100&type=owner&page={page}")
        repos += batch
        if len(batch) < 100: break
        page += 1
    own = [r for r in repos if not r["fork"]]
    stars = sum(r["stargazers_count"] for r in own)
    langs = {}
    for r in own[:60]:
        try:
            for k, v in api(f"/repos/{USER}/{r['name']}/languages").items():
                langs[k] = langs.get(k, 0) + v
        except Exception:
            if r.get("language"): langs[r["language"]] = langs.get(r["language"], 0) + 1
    years = max(1, round((datetime.now(timezone.utc) - datetime.fromisoformat(user["created_at"].replace("Z", "+00:00"))).days / 365.25))
rows = [(("Repositorios", "Repositories"), user["public_repos"], "#C1440E"), (("Estrellas", "Stars"), stars, "#D98324"),
        (("Seguidores", "Followers"), user["followers"], "#E8B04F"), (("Años en GitHub", "Years on GitHub"), years, "#7C8F4A")]
total = sum(langs.values()) or 1
top = sorted(langs.items(), key=lambda kv: -kv[1])[:5]

F = "font-family=\"Georgia, 'Times New Roman', serif\""
s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 270" width="860" height="270" role="img" aria-label="Estadísticas de GitHub / GitHub stats">',
     '<defs><linearGradient id="c" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4A2D24"/><stop offset="1" stop-color="#33201A"/></linearGradient></defs>',
     '<rect x="0" y="0" width="410" height="270" rx="28" fill="url(#c)"/>',
     '<rect x="430" y="0" width="430" height="270" rx="28" fill="url(#c)"/>']
def both(attrs, es, en):
    return lang("es", f'<text {attrs}>{escape(es)}</text>') + lang("en", f'<text {attrs}>{escape(en)}</text>')
s.append(both(f'x="34" y="52" {F} font-size="22" font-weight="bold" fill="#D98324"', "En números", "In numbers"))
s.append(both(f'x="464" y="52" {F} font-size="22" font-weight="bold" fill="#D98324"', "Lenguajes favoritos", "Top languages"))
s.append(badge(722, 30))
for i, (label, val, col) in enumerate(rows):
    y = 98 + i * 40
    s.append(f'<circle cx="42" cy="{y-6}" r="7" fill="{col}"/>')
    s.append(both(f'x="62" y="{y}" {F} font-size="17" fill="#F2E3C6"', *label))
    s.append(f'<text x="376" y="{y}" {F} font-size="22" font-weight="bold" text-anchor="end" fill="#FFF4E0">{val}</text>')
for i, (name, b) in enumerate(top):
    y = 92 + i * 34
    pct = b / total * 100
    s.append(f'<text x="464" y="{y}" {F} font-size="15" fill="#F2E3C6">{escape(name)}</text>')
    s.append(f'<text x="826" y="{y}" {F} font-size="15" text-anchor="end" fill="#A68A64">{pct:.1f}%</text>')
    s.append(f'<rect x="464" y="{y+8}" width="362" height="9" rx="4.5" fill="#5C3D31"/>')
    s.append(f'<rect x="464" y="{y+8}" width="{max(9, 362*pct/100):.1f}" height="9" rx="4.5" fill="{PALETTE[i]}"/>')
s.append("</svg>")
os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
open(OUT, "w", encoding="utf-8").write("\n".join(s))
print(USER, rows, top)
