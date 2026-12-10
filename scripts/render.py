#!/usr/bin/env python3
"""Renders every SVG on the profile.

Static artwork is always drawn. The ledger (live GitHub numbers) is drawn from the
GitHub GraphQL API when GH_TOKEN is set, or from made-up numbers with --demo (preview only).
Standard library only, so the GitHub Action needs no installs.
"""
import datetime as dt
import html
import json
import os
import random
import sys
import textwrap
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
USER = os.environ.get("PROFILE_USER", "namratapathak0410-pixel")

# ── palette: aubergine night, lilac silk, one drop of garnet ──────────────────
BG = "#140A19"
LILAC = "#C9B3E6"
PALE = "#EFE7F8"
SOFT = "#B9A9CC"
MUTED = "#8F7FA3"
AMETHYST = "#9D6BD8"
GARNET = "#B3264A"
DOTS = ["#26152F", "#4B2A63", "#7041A0", "#9D6BD8", "#DCC8F7"]
LANG_COLORS = ["#DCC8F7", "#9D6BD8", "#6E3FA6", "#B3264A", "#E9A6BF", "#4B2A63"]
SERIF = "'Cormorant Garamond','Playfair Display','Bodoni 72','Didot',Georgia,'Times New Roman',serif"


def esc(s):
    return html.escape(str(s), quote=True)


def svg(w, h, body, defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f"<defs>{defs}<style>text{{font-family:{SERIF};}}"
        ".tw{animation:tw 3.2s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
        ".d1{animation-delay:1.1s}.d2{animation-delay:2.2s}"
        "@keyframes tw{0%,100%{opacity:.15;transform:scale(.6)}50%{opacity:.9;transform:scale(1)}}"
        f"</style></defs>{body}</svg>\n"
    )


def text(x, y, s, size, fill, *, anchor="start", italic=False, spacing=0, opacity=1, weight=400, extra=""):
    style = f"font-size:{size}px;font-weight:{weight};letter-spacing:{spacing}px"
    if italic:
        style += ";font-style:italic"
    op = f' opacity="{opacity}"' if opacity != 1 else ""
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{fill}" style="{style}"{op}{extra}>{esc(s)}</text>'


def caps(x, y, s, size=11, fill=MUTED, anchor="start", spacing=4):
    # letter-spacing adds a trailing gap; nudge centred caps back into true centre
    if anchor == "middle":
        x += spacing / 2
    return text(x, y, s.upper(), size, fill, anchor=anchor, spacing=spacing)


def diamond(x, y, s, fill, opacity=1):
    op = f' opacity="{opacity}"' if opacity != 1 else ""
    return f'<path d="M{x},{y - s} L{x + s},{y} L{x},{y + s} L{x - s},{y} Z" fill="{fill}"{op}/>'


def line(x1, y1, x2, y2, stroke=LILAC, opacity=0.3):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-opacity="{opacity}" stroke-width="1"/>'


def frame(w, h, r=18, ornate=True):
    corners = ""
    for cx, cy, dx, dy in ((30, 30, 1, 1), (w - 30, 30, -1, 1), (30, h - 30, 1, -1), (w - 30, h - 30, -1, -1)) if ornate else ():
        corners += line(cx, cy, cx + 34 * dx, cy, opacity=0.45) + line(cx, cy, cx, cy + 34 * dy, opacity=0.45)
        corners += diamond(cx, cy, 3, LILAC, 0.7)
    return (
        f'<rect width="{w}" height="{h}" rx="{r}" fill="{BG}"/>'
        f'<rect x="10.5" y="10.5" width="{w - 21}" height="{h - 21}" rx="{r - 6}" fill="none" stroke="{LILAC}" stroke-opacity=".22"/>'
        + corners
    )


def ornament_rule(cx, y, half, gap=14):
    return (
        line(cx - half, y, cx - gap, y, opacity=0.4)
        + line(cx + gap, y, cx + half, y, opacity=0.4)
        + diamond(cx, y, 5, AMETHYST)
        + diamond(cx - half, y, 2.5, LILAC, 0.6)
        + diamond(cx + half, y, 2.5, LILAC, 0.6)
    )


def sparkle(x, y, s, cls):
    k = s * 0.18
    d = f"M{x},{y - s} C{x + k},{y - k} {x + k},{y - k} {x + s},{y} C{x + k},{y + k} {x + k},{y + k} {x},{y + s} C{x - k},{y + k} {x - k},{y + k} {x - s},{y} C{x - k},{y - k} {x - k},{y - k} {x},{y - s} Z"
    return f'<path class="tw {cls}" d="{d}" fill="{LILAC}"/>'


# ── pieces ────────────────────────────────────────────────────────────────────
def hero():
    W, H = 1000, 380
    defs = (
        f'<linearGradient id="shine" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="1000" y2="0">'
        f'<stop offset="0" stop-color="{LILAC}"/><stop offset=".44" stop-color="{LILAC}"/>'
        f'<stop offset=".5" stop-color="#FFFFFF"/><stop offset=".56" stop-color="{LILAC}"/>'
        f'<stop offset="1" stop-color="{LILAC}"/>'
        '<animateTransform attributeName="gradientTransform" type="translate" values="-1100 0;1100 0" dur="8s" repeatCount="indefinite"/>'
        "</linearGradient>"
        f'<radialGradient id="aura" cx="50%" cy="38%" r="55%"><stop offset="0" stop-color="{AMETHYST}" stop-opacity=".30"/>'
        f'<stop offset="1" stop-color="{AMETHYST}" stop-opacity="0"/></radialGradient>'
    )
    b = frame(W, H) + f'<rect x="11" y="11" width="{W - 22}" height="{H - 22}" rx="12" fill="url(#aura)"/>'
    # monogram
    b += f'<circle cx="500" cy="92" r="33" fill="none" stroke="{LILAC}" stroke-opacity=".6"/>'
    b += f'<circle cx="500" cy="92" r="27" fill="none" stroke="{LILAC}" stroke-opacity=".18"/>'
    b += text(500, 101, "NP", 25, PALE, anchor="middle", italic=True, spacing=1)
    b += line(400, 92, 458, 92, opacity=0.4) + line(542, 92, 600, 92, opacity=0.4)
    b += diamond(400, 92, 2.5, LILAC, 0.7) + diamond(600, 92, 2.5, LILAC, 0.7)
    # name
    b += text(506, 198, "NAMRATA PATHAK", 52, "url(#shine)", anchor="middle", spacing=12)
    b += ornament_rule(500, 230, 170)
    b += text(500, 272, "Machine learning engineer · end-to-end pipelines · practical impact", 21, PALE, anchor="middle", italic=True, opacity=0.92)
    b += caps(500, 324, "India  ·  M.Tech  ·  Computer Vision  ·  Language Models", 12, MUTED, "middle", 5)
    for x, y, s, c in ((120, 120, 7, ""), (190, 270, 5, "d1"), (860, 110, 6, "d2"), (900, 250, 8, ""), (300, 70, 4, "d2"), (780, 60, 4, "d1")):
        b += sparkle(x, y, s, c)
    b += diamond(500, 352, 2, GARNET)
    return svg(W, H, b, defs)


def header(numeral, title):
    # transparent, mid-tone purple: legible on GitHub light *and* dark themes
    W, H = 1000, 90
    c = "#9D6BD8"
    tw = len(title) * (15 * 0.72 + 6)
    b = text(500, 34, numeral, 24, c, anchor="middle", italic=True)
    b += caps(500, 66, title, 15, c, "middle", 6)
    b += line(500 - tw / 2 - 160, 61, 500 - tw / 2 - 22, 61, c, 0.5)
    b += line(500 + tw / 2 + 22, 61, 500 + tw / 2 + 160, 61, c, 0.5)
    b += diamond(500 - tw / 2 - 160, 61, 2.5, c) + diamond(500 + tw / 2 + 160, 61, 2.5, c)
    return svg(W, H, b)


def about():
    W, H = 1000, 300
    b = frame(W, H)
    b += caps(70, 72, "A short note", 11, AMETHYST)
    b += line(70, 84, 130, 84, AMETHYST, 0.6)
    intro = ("I build machine learning systems end to end — from raw data and models "
             "to the quiet pipelines that carry them into the real world.")
    for i, ln in enumerate(textwrap.wrap(intro, 36)):
        b += text(70, 124 + i * 34, ln, 24, PALE, italic=True)
    b += line(520, 56, 520, 244, LILAC, 0.18)
    rows = [("Currently", "End-to-end ML pipelines & LLM apps"),
            ("Research", "Self-supervised learning for vision"),
            ("Focus", "Computer vision · NLP · MLOps"),
            ("Based in", "India")]
    for i, (k, v) in enumerate(rows):
        y = 74 + i * 50
        b += caps(560, y, k, 10, MUTED, spacing=3)
        b += text(560, y + 22, v, 18, PALE)
    return svg(W, H, b)


def craft():
    W, H = 1000, 250
    b = frame(W, H)
    cols = [("Foundations", ["Python", "NumPy", "Pandas"]),
            ("Learning", ["PyTorch", "TensorFlow", "scikit-learn"]),
            ("Vision & Language", ["OpenCV", "Hugging Face", "LLMs"]),
            ("Craft", ["Jupyter", "Docker", "Git"])]
    for i, (cat, items) in enumerate(cols):
        x = 70 + i * 225
        if i:
            b += line(x - 30, 60, x - 30, 196, LILAC, 0.15)
        b += caps(x, 72, cat, 11, AMETHYST, spacing=3)
        b += line(x, 85, x + 40, 85, AMETHYST, 0.6)
        for j, it in enumerate(items):
            b += text(x, 124 + j * 32, it, 20, PALE)
    return svg(W, H, b)


def work(no, kind, title, desc, tags):
    W, H = 490, 210
    b = frame(W, H, 16, ornate=False)
    b += text(44, 62, f"No. {no:02d}", 15, AMETHYST, italic=True)
    b += caps(W - 44, 62, kind, 10, MUTED, "end", 3)
    b += text(44, 104, title, 27, PALE)
    for i, ln in enumerate(textwrap.wrap(desc, 50)[:2]):
        b += text(44, 134 + i * 21, ln, 15, SOFT, italic=True)
    b += line(44, 165, W - 44, 165, LILAC, 0.15)
    b += caps(44, 186, "  ·  ".join(tags), 10, AMETHYST, spacing=3)
    b += caps(W - 44, 186, "View →", 10, LILAC, "end", 3)
    return svg(W, H, b)


def closing():
    W, H = 1000, 150
    b = frame(W, H)
    b += ornament_rule(500, 52, 120)
    b += text(500, 92, "Thank you for stopping by.", 24, PALE, anchor="middle", italic=True)
    b += caps(500, 120, "— N · P —", 11, MUTED, "middle", 5)
    return svg(W, H, b)


# ── ledger (live numbers) ─────────────────────────────────────────────────────
QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes { stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } } }
    }
    contributionsCollection { contributionCalendar { totalContributions
      weeks { contributionDays { date contributionCount } } } }
  }
}"""


def fetch(token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-ledger"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        sys.exit(f"GraphQL error: {data['errors']}")
    u = data["data"]["user"]
    langs = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    return {
        "repos": u["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "total": cal["totalContributions"],
        "days": days,
        "langs": langs,
    }


def demo():
    rnd = random.Random(7)
    start = dt.date.today() - dt.timedelta(days=364)
    start -= dt.timedelta(days=(start.weekday() + 1) % 7)
    days = []
    d = start
    while d <= dt.date.today():
        days.append((d.isoformat(), rnd.choice([0, 0, 0, 1, 2, 3, 5, 8])))
        d += dt.timedelta(days=1)
    return {"repos": 11, "stars": 4, "total": sum(c for _, c in days), "days": days,
            "langs": {"Python": 52000, "Jupyter Notebook": 30000, "HTML": 9000, "CSS": 3000, "Shell": 800}}


def streak(days):
    i = len(days) - 1
    if i >= 0 and days[i][1] == 0:
        i -= 1  # today not counted yet
    n = 0
    while i >= 0 and days[i][1] > 0:
        n += 1
        i -= 1
    return n


def ledger(s):
    W, H = 1000, 470
    b = frame(W, H)
    figures = [(f"{s['total']:,}", "Contributions · year"), (str(s["repos"]), "Public works"),
               (str(s["stars"]), "Stars received"), (str(streak(s["days"])), "Day streak")]
    for i, (num, label) in enumerate(figures):
        cx = 155 + i * 230
        if i:
            b += line(cx - 115, 64, cx - 115, 126, LILAC, 0.15)
        b += text(cx, 102, num, 46, PALE, anchor="middle")
        b += caps(cx, 128, label, 10, MUTED, "middle", 3)
    b += ornament_rule(500, 160, 440)

    # contribution calendar, redrawn as dots
    b += caps(76, 194, "The year, day by day", 10, AMETHYST, spacing=3)
    lx = 924 - 5 * 15
    b += caps(lx - 12, 194, "less", 9, MUTED, "end", 2)
    for k, col in enumerate(DOTS):
        b += f'<circle cx="{lx + k * 15}" cy="190" r="4.6" fill="{col}"/>'
    b += caps(lx + 5 * 15 - 2, 194, "more", 9, MUTED, spacing=2)
    nz = sorted(c for _, c in s["days"] if c)
    q = [nz[int(len(nz) * p)] for p in (0.25, 0.5, 0.75)] if nz else []

    def level(c):
        return 0 if c == 0 else 1 + sum(c > t for t in q)

    first = dt.date.fromisoformat(s["days"][0][0])
    offset = (first.weekday() + 1) % 7  # GitHub weeks start on Sunday
    for n, (_, c) in enumerate(s["days"]):
        wk, dow = divmod(n + offset, 7)
        b += f'<circle cx="{82 + wk * 16}" cy="{216 + dow * 16}" r="5.2" fill="{DOTS[level(c)]}"/>'

    b += ornament_rule(500, 348, 440)
    # languages
    b += caps(76, 384, "Languages", 10, AMETHYST, spacing=3)
    b += caps(924, 384, "Updated " + dt.date.today().strftime("%d %b %Y"), 9, MUTED, "end", 2)
    total = sum(s["langs"].values()) or 1
    top = sorted(s["langs"].items(), key=lambda kv: -kv[1])
    shown = top[:5]
    rest = sum(v for _, v in top[5:])
    if rest:
        shown.append(("Other", rest))
    x = 76.0
    legend_x = 76.0
    for i, (name, size) in enumerate(shown):
        w = 848 * size / total
        col = LANG_COLORS[i % len(LANG_COLORS)]
        b += f'<rect x="{x:.1f}" y="398" width="{max(w - 2, 1):.1f}" height="5" rx="2.5" fill="{col}"/>'
        x += w
        label = f"{name} {100 * size / total:.0f}%"
        b += diamond(legend_x + 4, 428, 4, col)
        b += text(legend_x + 14, 433, label, 15, SOFT, italic=True)
        legend_x += 38 + len(label) * 8.2
    return svg(W, H, b)


WORKS = [
    (1, "Thesis", "Label-Efficient Learning",
     "Self-supervised deep learning that learns rich visual representations from very few labels.",
     ["Vision", "Self-supervised"]),
    (2, "LLM", "AI YouTube Assistant",
     "Fetches video transcripts, summarises them, and answers your questions with language models.",
     ["NLP", "LLMs"]),
    (3, "Medical AI", "AI X-Ray",
     "AI-assisted reading of X-ray images, wrapped in a clean, friendly web front-end.",
     ["Imaging", "Web"]),
    (4, "Audio", "Music Genre Classification",
     "A deep network that listens to a track and names its genre.",
     ["Audio", "Deep learning"]),
]


def main():
    OUT.mkdir(exist_ok=True)
    files = {
        "hero.svg": hero(),
        "h-1.svg": header("I", "In Brief"),
        "h-2.svg": header("II", "The Toolkit"),
        "h-3.svg": header("III", "Selected Works"),
        "h-4.svg": header("IV", "The Ledger"),
        "about.svg": about(),
        "craft.svg": craft(),
        "closing.svg": closing(),
    }
    for w in WORKS:
        files[f"work-{w[0]}.svg"] = work(*w)
    token = os.environ.get("GH_TOKEN")
    if "--demo" in sys.argv:
        files["ledger.svg"] = ledger(demo())
    elif token:
        files["ledger.svg"] = ledger(fetch(token))
    else:
        print("GH_TOKEN not set: skipping ledger.svg (use --demo for a preview)")
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8")
    print("wrote", ", ".join(sorted(files)))


if __name__ == "__main__":
    main()
