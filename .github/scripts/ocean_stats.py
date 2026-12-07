"""Build an ocean-themed GitHub stats card from the GitHub REST API.

Runs inside GitHub Actions: python3 ocean_stats.py <user> <out.svg>
Needs GITHUB_TOKEN in the environment (the Actions token is enough).
"""
import json
import os
import sys
import urllib.request
from xml.sax.saxutils import escape

API = "https://api.github.com"
COLORS = ["#ffd166", "#ff8a65", "#b79cff", "#7ee8c4", "#7fd4f2", "#ffb3c7"]


def get(path):
    req = urllib.request.Request(API + path, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
        "User-Agent": "ocean-stats",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main(user, out):
    profile = get(f"/users/{user}")
    repos = [r for r in get(f"/users/{user}/repos?per_page=100&type=owner") if not r["fork"]]
    stars = sum(r["stargazers_count"] for r in repos)
    langs = {}
    for r in repos:
        for name, size in get(f"/repos/{user}/{r['name']}/languages").items():
            langs[name] = langs.get(name, 0) + size
    total = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:6]

    rows = [("Public repositories", len(repos)), ("Stars earned", stars),
            ("Followers", profile["followers"]), ("Languages used", len(langs))]
    parts = []
    for i, (label, value) in enumerate(rows):
        y = 112 + i * 40
        parts.append(f'<circle cx="52" cy="{y - 6}" r="7" fill="none" stroke="#7fd4f2" stroke-width="2.5"/>')
        parts.append(f'<text x="70" y="{y}" font-size="17" fill="#e6fbff">{label}</text>')
        parts.append(f'<text x="400" y="{y}" font-size="19" font-weight="700" fill="#ffd166" text-anchor="end">{value}</text>')

    x = 470
    bar_y, bar_w = 84, 480
    cursor = x
    for i, (name, size) in enumerate(top):
        w = bar_w * size / total
        parts.append(f'<rect x="{cursor:.1f}" y="{bar_y}" width="{w:.1f}" height="16" fill="{COLORS[i]}"/>')
        cursor += w
    parts.append(f'<rect x="{x}" y="{bar_y}" width="{bar_w}" height="16" rx="8" fill="none" stroke="#0d3b5c" stroke-width="2"/>')
    for i, (name, size) in enumerate(top):
        cx = x + (i % 2) * 245
        cy = 140 + (i // 2) * 40
        parts.append(f'<circle cx="{cx + 8}" cy="{cy - 6}" r="8" fill="{COLORS[i]}"/>')
        parts.append(f'<text x="{cx + 24}" y="{cy}" font-size="16" fill="#e6fbff">{escape(name)} '
                     f'<tspan fill="#9fe3ee">{100 * size / total:.1f}%</tspan></text>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 290" width="1000" height="290" role="img" aria-label="GitHub stats for {escape(user)}">
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#145c8f"/><stop offset="1" stop-color="#0a2f50"/></linearGradient></defs>
<style>text{{font-family:'Trebuchet MS','Verdana',sans-serif}}
.b{{fill:none;stroke:#fff;stroke-width:2;opacity:0;animation:rise 7s linear infinite}}
@keyframes rise{{0%{{transform:translateY(0);opacity:0}}15%{{opacity:.7}}100%{{transform:translateY(-260px);opacity:0}}}}</style>
<rect width="1000" height="290" rx="24" fill="url(#g)"/>
<circle class="b" cx="440" cy="300" r="6"/><circle class="b" cx="960" cy="300" r="5" style="animation-delay:-3s"/>
<text x="40" y="58" font-size="26" font-weight="700" fill="#fff">GitHub activity</text>
<text x="470" y="58" font-size="26" font-weight="700" fill="#fff">Most used languages</text>
{''.join(parts)}
</svg>
"""
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w") as f:
        f.write(svg)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
