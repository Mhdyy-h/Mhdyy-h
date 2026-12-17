"""Beat my model: real World Cup matches, played live in one picture on my GitHub profile.

`python build.py` draws every picture and writes README.md. Each hour the profile shows
another of the 24 broadcasts. Standard library only.
"""
import json
import os
import random
import re
import shutil
import time
import urllib.request
from pathlib import Path

USER = "Mhdyy-h"
ARCADE = "https://humain-vs-ia.vercel.app/"
LINKEDIN = "https://www.linkedin.com/in/hajjouni-mehdi-6ab75a366"

# All 72 group matches, real scores, and the pick my 7 June 2026 model makes for each.
# (home, away, score, outcome, model's pick, model's confidence)   outcome: 0 home, 1 draw, 2 away
MATCHES = [
    ("MEXICO", "SOUTH AFRICA", "2-0", 0, 0, 67),
    ("SOUTH KOREA", "CZECHIA", "2-1", 0, 0, 42),
    ("CANADA", "BOSNIA", "1-1", 1, 0, 63),
    ("USA", "PARAGUAY", "4-1", 0, 2, 57),
    ("QATAR", "SWITZERLAND", "1-1", 1, 2, 54),
    ("BRAZIL", "MOROCCO", "1-1", 1, 0, 60),
    ("HAITI", "SCOTLAND", "0-1", 2, 2, 58),
    ("AUSTRALIA", "TURKEY", "2-0", 0, 2, 60),
    ("GERMANY", "CURACAO", "7-1", 0, 0, 80),
    ("NETHERLANDS", "JAPAN", "2-2", 1, 0, 58),
    ("IVORY COAST", "ECUADOR", "1-0", 0, 2, 41),
    ("SWEDEN", "TUNISIA", "5-1", 0, 0, 41),
    ("SPAIN", "CAPE VERDE", "0-0", 1, 0, 88),
    ("BELGIUM", "EGYPT", "1-1", 1, 0, 68),
    ("SAUDI ARABIA", "URUGUAY", "1-1", 1, 2, 73),
    ("IRAN", "NEW ZEALAND", "2-2", 1, 0, 78),
    ("FRANCE", "SENEGAL", "3-1", 0, 0, 69),
    ("IRAQ", "NORWAY", "1-4", 2, 2, 52),
    ("ARGENTINA", "ALGERIA", "3-0", 0, 0, 79),
    ("AUSTRIA", "JORDAN", "3-1", 0, 0, 56),
    ("PORTUGAL", "DR CONGO", "1-1", 1, 0, 71),
    ("ENGLAND", "CROATIA", "4-2", 0, 0, 61),
    ("GHANA", "PANAMA", "1-0", 0, 0, 46),
    ("UZBEKISTAN", "COLOMBIA", "1-3", 2, 2, 69),
    ("CZECHIA", "SOUTH AFRICA", "1-1", 1, 0, 40),
    ("SWITZERLAND", "BOSNIA", "4-1", 0, 0, 65),
    ("CANADA", "QATAR", "6-0", 0, 0, 65),
    ("MEXICO", "SOUTH KOREA", "1-0", 0, 0, 45),
    ("USA", "AUSTRALIA", "2-0", 0, 2, 41),
    ("SCOTLAND", "MOROCCO", "0-1", 2, 2, 61),
    ("BRAZIL", "HAITI", "3-0", 0, 0, 80),
    ("TURKEY", "PARAGUAY", "0-1", 2, 0, 47),
    ("NETHERLANDS", "SWEDEN", "5-1", 0, 0, 73),
    ("GERMANY", "IVORY COAST", "2-1", 0, 0, 68),
    ("ECUADOR", "CURACAO", "0-0", 1, 0, 67),
    ("TUNISIA", "JAPAN", "0-4", 2, 2, 63),
    ("SPAIN", "SAUDI ARABIA", "4-0", 0, 0, 81),
    ("BELGIUM", "IRAN", "0-0", 1, 0, 65),
    ("URUGUAY", "CAPE VERDE", "2-2", 1, 0, 76),
    ("NEW ZEALAND", "EGYPT", "1-3", 2, 2, 66),
    ("ARGENTINA", "AUSTRIA", "2-0", 0, 0, 81),
    ("FRANCE", "IRAQ", "3-0", 0, 0, 78),
    ("NORWAY", "SENEGAL", "3-2", 0, 0, 51),
    ("JORDAN", "ALGERIA", "1-2", 2, 2, 55),
    ("PORTUGAL", "UZBEKISTAN", "5-0", 0, 0, 79),
    ("ENGLAND", "GHANA", "0-0", 1, 0, 74),
    ("PANAMA", "CROATIA", "0-1", 2, 2, 65),
    ("COLOMBIA", "DR CONGO", "1-0", 0, 0, 71),
    ("BOSNIA", "QATAR", "3-1", 0, 0, 54),
    ("SWITZERLAND", "CANADA", "2-1", 0, 0, 63),
    ("MOROCCO", "HAITI", "4-2", 0, 0, 74),
    ("SCOTLAND", "BRAZIL", "0-3", 2, 2, 75),
    ("SOUTH AFRICA", "SOUTH KOREA", "1-0", 0, 2, 49),
    ("CZECHIA", "MEXICO", "0-3", 2, 2, 56),
    ("CURACAO", "IVORY COAST", "0-2", 2, 2, 71),
    ("ECUADOR", "GERMANY", "2-1", 0, 2, 45),
    ("TUNISIA", "NETHERLANDS", "1-3", 2, 2, 68),
    ("JAPAN", "SWEDEN", "1-1", 1, 0, 63),
    ("TURKEY", "USA", "3-2", 0, 0, 56),
    ("PARAGUAY", "AUSTRALIA", "0-0", 1, 0, 48),
    ("SENEGAL", "IRAQ", "5-0", 0, 0, 72),
    ("NORWAY", "FRANCE", "1-4", 2, 2, 68),
    ("URUGUAY", "SPAIN", "0-1", 2, 2, 83),
    ("CAPE VERDE", "SAUDI ARABIA", "0-0", 1, 2, 45),
    ("NEW ZEALAND", "BELGIUM", "1-5", 2, 2, 82),
    ("EGYPT", "IRAN", "1-1", 1, 2, 48),
    ("PANAMA", "ENGLAND", "0-2", 2, 2, 73),
    ("CROATIA", "GHANA", "2-1", 0, 0, 80),
    ("DR CONGO", "UZBEKISTAN", "3-1", 0, 1, 37),
    ("COLOMBIA", "PORTUGAL", "0-0", 1, 2, 41),
    ("JORDAN", "ARGENTINA", "1-3", 2, 2, 86),
    ("ALGERIA", "AUSTRIA", "3-3", 1, 2, 48),
]
COLOURS = {  # board, lettering
    "ALGERIA": ("#f4f4f4", "#0a7d3f"), "ARGENTINA": ("#74b6ea", "#10254f"), "AUSTRALIA": ("#ffcd1c", "#0b5c3b"),
    "AUSTRIA": ("#d81e2c", "#ffffff"), "BELGIUM": ("#c8102e", "#ffd23f"), "BOSNIA": ("#1d3f94", "#ffd23f"),
    "BRAZIL": ("#ffdf1b", "#0b7a3b"), "CANADA": ("#e0202d", "#ffffff"), "CAPE VERDE": ("#1746a2", "#ffffff"),
    "COLOMBIA": ("#ffd400", "#1b3a8a"), "CROATIA": ("#f4f4f4", "#d0142c"), "CURACAO": ("#12379b", "#ffe14d"),
    "CZECHIA": ("#c8202f", "#ffffff"), "DR CONGO": ("#1583d8", "#ffffff"), "ECUADOR": ("#ffd23f", "#1b3a8a"),
    "EGYPT": ("#c4162a", "#ffffff"), "ENGLAND": ("#f4f4f4", "#c8102e"), "FRANCE": ("#1c3a94", "#ffffff"),
    "GERMANY": ("#f4f4f4", "#16161d"), "GHANA": ("#f4f4f4", "#16161d"), "HAITI": ("#14399b", "#ffffff"),
    "IRAN": ("#f4f4f4", "#0c8a43"), "IRAQ": ("#0d7c40", "#ffffff"), "IVORY COAST": ("#f58220", "#ffffff"),
    "JAPAN": ("#14246e", "#ffffff"), "JORDAN": ("#0c7a43", "#ffffff"), "MEXICO": ("#0a6b45", "#ffffff"),
    "MOROCCO": ("#b8172c", "#ffffff"), "NETHERLANDS": ("#f36c21", "#ffffff"), "NEW ZEALAND": ("#16161d", "#ffffff"),
    "NORWAY": ("#ba0c2f", "#ffffff"), "PANAMA": ("#cf1f2e", "#ffffff"), "PARAGUAY": ("#d2202f", "#ffffff"),
    "PORTUGAL": ("#9c1428", "#ffffff"), "QATAR": ("#7d1538", "#ffffff"), "SAUDI ARABIA": ("#0b7a40", "#ffffff"),
    "SCOTLAND": ("#14244f", "#ffffff"), "SENEGAL": ("#0b8a45", "#ffe14d"), "SOUTH AFRICA": ("#ffb81c", "#0b5c3b"),
    "SOUTH KOREA": ("#d51f35", "#ffffff"), "SPAIN": ("#c8102e", "#ffd23f"), "SWEDEN": ("#ffd400", "#1553a0"),
    "SWITZERLAND": ("#d8202c", "#ffffff"), "TUNISIA": ("#d3122a", "#ffffff"), "TURKEY": ("#e11d2e", "#ffffff"),
    "URUGUAY": ("#63aee0", "#10254f"), "USA": ("#23386e", "#ffffff"), "UZBEKISTAN": ("#1c8fd0", "#ffffff"),
}

W = 840
SKY, PANEL, STEEL = "#142a5e", "#0a1530", "#a9bde8"
AMBER, WHITE, GREEN, RED = "#ffb62e", "#eef3ff", "#5df08a", "#ff6b5e"

# ---------------------------------------------------------------- 5x7 lettering
FONT = dict(zip(
    "!%'+,-./0123456789:?ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    """00005F0000 2313086462 0000070000 08083E0808 0080603000 0808080808 0000606000 2010080402
    3E5149453E 00427F4000 7249494946 2141494D33 1814127F10 2745454539 3C4A494931 4121110907
    3649494936 464949291E 0000140000 0201590906 7C1211127C 7F49494936 3E41414122 7F4141413E
    7F49494941 7F09090901 3E41415173 7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040
    7F021C027F 7F0408107F 3E4141413E 7F09090906 3E4151215E 7F09192946 2649494932 03017F0103
    3F4040403F 1F2040201F 3F4038403F 6314081463 0304780403 6159494D43""".split()))


def columns(text):
    cols = []
    for ch in text:
        if ch == " ":
            cols += [0, 0, 0]
            continue
        glyph = [c for c in bytes.fromhex(FONT[ch]) if c]
        cols += glyph + [0]
    return cols[:-1]


def letters(text, x, y, px, fill, anchor="middle", extra=""):
    cols = columns(text)
    width = len(cols) * px
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    x = round(x / 3) * 3 if px % 3 == 0 else round(x)
    path = []
    for row in range(8):
        start = None
        for i, c in enumerate(cols + [0]):
            on = c >> row & 1
            if on and start is None:
                start = i
            elif not on and start is not None:
                path.append(f"M{x + start * px:g} {y + row * px:g}h{(i - start) * px:g}v{px}h-{(i - start) * px:g}z")
                start = None
    return f'<path fill="{fill}" d="{"".join(path)}" {extra}/>'


def sprite(rows, palette, x, y, px):
    out = []
    for j, row in enumerate(rows):
        for m in re.finditer(r"([^.])\1*", row):
            out.append(f'<rect x="{x + m.start() * px}" y="{y + j * px}" width="{len(m[0]) * px}" '
                       f'height="{px}" fill="{palette[m[1]]}"/>')
    return "".join(out)


def svg(width, height, title, body, css=""):
    style = f"<style>@media (prefers-reduced-motion:no-preference){{{css}}}</style>" if css else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" '
            f'shape-rendering="crispEdges" style="background:#0d1d45"><title>{title}</title>{style}{body}</svg>')


# ---------------------------------------------------------------- the stadium, top to bottom
def crowd():
    """Two rows of fans doing the wave, 60 high. Returns the drawing and its animation."""
    rnd, step = random.Random(3), 15
    shirts = ["#e8483f", "#ffd23f", "#f4f4f4", "#3d8bfd", "#37b26c", "#ff8a3d"]
    skins = ["#f1c9a5", "#d9a066", "#a66a3f", "#6e4326"]
    out = [f'<rect width="{W}" height="60" fill="#0d1d45"/>']
    for c in range(W // step):
        people = ""
        for r in range(2):
            x, y = c * step + (7 if r % 2 else 0), 18 + r * 22
            people += (f'<rect x="{x}" y="{y + 9}" width="12" height="18" fill="{rnd.choice(shirts)}"/>'
                       f'<rect x="{x + 3}" y="{y}" width="6" height="8" fill="{rnd.choice(skins)}"/>')
        out.append(f'<g class="w" style="animation-delay:{c * .045 - 5:.2f}s">{people}</g>')
    return "".join(out), ".w{animation:w 5s steps(12) infinite}@keyframes w{0%,14%,100%{transform:none}7%{transform:translateY(-12px)}}"


PLAYER = ["..hhh...", "..hss...", "..sss...", ".yyyyy..", "syyyyys.", "s.yyy.s.", "..yyy...", "..bbb...", "..b.b...", ".ss.ss..", ".s...s..", "kk...kk."]
ROBOT = ["...r....", "...g....", ".ggggg..", ".gcgcg..", ".ggggg..", "..ddd...", "ggggggg.", "g.ggg.g.", "g.ggg.g.", "..g.g...", "..g.g...", ".dd.dd.."]
SKIN = {"h": "#3a2412", "s": "#d9a066", "y": AMBER, "b": "#1b3a8a", "k": "#16161d",
        "r": "#ff5147", "g": "#c9d4ea", "c": "#17c3ff", "d": "#6f80a6"}


def forecast():
    rows = [("SPAIN", "32%", "SPAIN", "1"), ("ARGENTINA", "21%", "ARGENTINA", "2"),
            ("FRANCE", "13%", "ENGLAND", "3"), ("ENGLAND", "6%", "FRANCE", "4")]
    h = 300
    ys = [126 + i * 39 for i in range(4)]
    body = [f'<rect width="{W}" height="{h}" fill="{STEEL}"/><rect x="6" y="6" width="{W - 12}" height="{h - 12}" fill="{PANEL}"/>',
            letters("MY MODEL SAID", 45, 27, 3, AMBER, "start"), letters("5 JUNE 2026", 45, 57, 3, STEEL, "start"),
            letters("THE WORLD CUP SAID", 795, 27, 3, AMBER, "end"), letters("19 JULY 2026", 795, 57, 3, STEEL, "end")]
    for y, (a, p, b, r) in zip(ys, rows):
        body += [letters(a, 45, y, 3, WHITE, "start"), letters(p, 279, y, 3, AMBER, "end"),
                 letters(r, 540, y, 3, AMBER, "start"), letters(b, 579, y, 3, WHITE, "start")]
    names = [r[2] for r in rows]
    for i, (a, *_rest) in enumerate(rows):
        j = names.index(a)
        colour = GREEN if i == j else RED
        # stepped line, like a chunky game cable
        d = f"M300 {ys[i] + 9}h111" + (f"V{ys[j] + 9}" if i != j else "") + "h108"
        if i == 3:
            d = f"M300 {ys[i] + 9}h87V{ys[j] + 9}h132"
        body.append(f'<path class="s" pathLength="1" style="animation-delay:{.4 + i * .6:.1f}s" d="{d}" fill="none" stroke="{colour}" stroke-width="6"/>')
    body.append('<defs><pattern id="g" width="3" height="3" patternUnits="userSpaceOnUse">'
                f'<path d="M0 0h3v.6h-2.4v2.4h-.6z" fill="{PANEL}"/></pattern></defs>'
                f'<rect x="6" y="6" width="{W - 12}" height="{h - 12}" fill="url(#g)" shape-rendering="auto"/>')
    return svg(W, h, "Forecast against result", "".join(body),
               ".s{stroke-dasharray:1;animation:s .6s steps(16) both}@keyframes s{from{stroke-dashoffset:1}}")


# ---------------------------------------------------------------- the swarm
GREENS = ["#14264f", "#1d6b3a", "#279b4c", "#3fd068", "#8bf59a"]
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]


def calendar(store):
    """My last year of contributions as [week, weekday, level]. Falls back to the last saved copy."""
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        query = ("query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{"
                 "weeks{contributionDays{weekday contributionLevel}}}}}}")
        request = urllib.request.Request(
            "https://api.github.com/graphql", json.dumps({"query": query, "variables": {"u": USER}}).encode(),
            {"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=30) as reply:
                weeks = json.load(reply)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
            days = [[w, d["weekday"], LEVELS.index(d["contributionLevel"])]
                    for w, week in enumerate(weeks) for d in week["contributionDays"]]
            store.write_text(json.dumps(days) + "\n", encoding="utf-8")
        except (OSError, KeyError, TypeError, ValueError) as error:
            print("Calendar not refreshed:", error)
    return json.loads(store.read_text(encoding="utf-8")) if store.exists() else []


def swarm(days):
    """Robots run in, share out the green squares, eat them all, and leave. Then it grows back."""
    cell, step, h = 11, 15, 177
    left = (W - (max(d[0] for d in days) + 1) * step + 4) / 2
    spot = lambda w, d: (left + w * step, 45 + d * step)
    food = [(*spot(w, d), level) for w, d, level in days if level]
    robots = min(10, max(6, len(food) // 20))
    speed, bite = 190, .25
    free = []
    for i in range(robots):
        side = -30 if i % 2 else W + 30
        free.append([i * .13, i, [(0, side, 45 + (i * 37) % 90)]])
    todo, eaten = list(food), []
    while todo:
        robot = min(free)
        now, _, path = robot
        _, x, y = path[-1]
        target = min(todo, key=lambda f: (f[0] - x) ** 2 + (f[1] - y) ** 2)
        todo.remove(target)
        if len(path) == 1:
            path.append((now, x, y))
        there = now + max(.12, ((target[0] - x) ** 2 + (target[1] - y) ** 2) ** .5 / speed)
        path += [(there, *target[:2]), (there + bite, *target[:2])]
        eaten.append((there + bite / 2, target))
        robot[0] = there + bite
    for robot in free:
        now, _, path = robot
        _, x, y = path[-1]
        out = -30 if x < W / 2 else W + 30
        path.append((now + abs(out - x) / speed, out, y))
    total = max(p[-1][0] for _, _, p in free) + 2.2
    pc = lambda t: f"{min(100, 100 * t / total):.2f}%"
    body = [f'<rect width="{W}" height="{h}" fill="{PANEL}"/>']
    css = [f".e,.r{{animation-duration:{total:.1f}s;animation-iteration-count:infinite;animation-timing-function:linear}}"
           ".j{animation:j .3s steps(1) infinite}@keyframes j{50%{transform:translateY(-2px)}}"]
    body += [f'<rect x="{x:g}" y="{y:g}" width="{cell}" height="{cell}" fill="{GREENS[0]}"/>' for x, y in (spot(w, d) for w, d, _ in days)]
    for i, (when, (x, y, level)) in enumerate(eaten):
        body.append(f'<rect class="e" style="animation-name:e{i}" x="{x:g}" y="{y:g}" width="{cell}" height="{cell}" fill="{GREENS[level]}"/>')
        css.append(f"@keyframes e{i}{{0%,{pc(when)}{{opacity:1}}{pc(when + .02)},{pc(total - .9)}{{opacity:0}}{pc(total - .5)},100%{{opacity:1}}}}")
    for _, i, path in sorted(free):
        frames = "".join(f"{pc(t)}{{transform:translate({x - 2:.0f}px,{y - 10:.0f}px)}}" for t, x, y in path)
        _, x, y = path[-1]
        frames += f"100%{{transform:translate({x - 2:.0f}px,{y - 10:.0f}px)}}"
        css.append(f"@keyframes r{i}{{{frames}}}")
        rest = path[len(path) // 2]
        body.append(f'<g class="r" style="animation-name:r{i};transform:translate({rest[1] - 2:.0f}px,{rest[2] - 10:.0f}px)">'
                    f'<g class="j" style="animation-delay:-{i * .07:.2f}s">{sprite(ROBOT, SKIN, 0, 0, 2)}</g></g>')
    body.append(f'<path d="M3 3h{W - 6}v{h - 6}H3z" fill="none" stroke="{STEEL}" stroke-width="6"/>')
    return svg(W, h, "A swarm of small robots eating a year of my contributions", "".join(body), "".join(css))


# ---------------------------------------------------------------- the arcade: github.com/Mhdyy-h/Humain-VS-AI
# game: (what its AI has to lose, cabinet colour, screen colour, attract mode drawn around 0,0, animation)
CABINETS = {
    "ORBITA": ("632", "#3df5ff", "#0b0e2a",
               '<g fill="none" stroke="#7b5cff" stroke-width="3"><circle r="24"/><circle r="39"/></g>'
               '<path d="M-9-12H9v3h3V9H9v3H-9V9h-3V-9h3z" fill="#ff8a3d"/><path d="M33-6h12v12H33zM-30 21h9v9h-9z" fill="#ff3d9a"/>'
               '<g class="a"><rect x="-4" y="-44" width="9" height="9" fill="#fff"/></g>',
               ".a{animation:a 2.4s linear infinite}@keyframes a{to{transform:rotate(360deg)}}"),
    "PRISMA": ("1643", "#ff8fb1", "#21103a",
               '<g class="a" fill="none" stroke-width="8"><path d="M-15-27h30M-15 27h30" stroke="#ff4f64"/>'
               '<path d="M18-24L31 0M-18 24L-31 0" stroke="#ffd23f"/><path d="M31 0L18 24M-31 0L-18-24" stroke="#35bdff"/></g>'
               '<g class="b"><rect x="-4" y="-48" width="9" height="15" fill="#ff4f64"/></g>',
               ".a{animation:a 3.6s steps(1) infinite}@keyframes a{33%{transform:rotate(60deg)}66%{transform:rotate(120deg)}}"
               ".b{animation:b 1.2s linear infinite}@keyframes b{from{transform:translateY(-9px);opacity:1}80%{transform:translateY(12px);opacity:1}81%,to{opacity:0}}"),
    "LIANA": ("351", "#7cffb2", "#062a2c",
              '<path d="M-78 39H78v9H-78z" fill="#1c8f80"/><path d="M36-48h3v21h-3zM30-30h15v12H30z" fill="#7cffb2"/>'
              '<g transform="translate(-12 -45)"><g class="a"><path d="M-1 0h3v54h-3z" fill="#7cffb2"/><path d="M-9 51H9v15H-9z" fill="#fff"/>'
              '<path d="M-3 55h3v6h-3zM3 55h3v6H3z" fill="#062a2c"/></g></g>',
              ".a{animation:a 1.5s ease-in-out infinite alternate}@keyframes a{from{transform:rotate(42deg)}to{transform:rotate(-42deg)}}"),
    "ABYSSA": ("1871", "#ffb37a", "#07305f",
               '<path d="M-78-39H78v3H-78z" fill="#bfe6ff"/><path d="M-33 24h18v18h-18zM9 24h18v18H9z" fill="#b48cff"/>'
               '<path d="M-12 24H6v18H-12z" fill="#ffd23f"/><path d="M-33 3h18v18h-18z" fill="#ff6ea8"/><path d="M9 3h18v18H9z" fill="#5fd0ff"/>'
               '<path d="M-6 30h3v3h-3zM0 30h3v3H0zM-27 9h3v3h-3zM-21 9h3v3h-3zM15 9h3v3h-3zM21 9h3v3h-3z" fill="#07305f"/>'
               '<g class="a"><path d="M-12 3H6v18H-12z" fill="#ffd23f"/><path d="M-6 9h3v3h-3zM0 9h3v3H0z" fill="#07305f"/></g>',
               ".a{animation:a 2s cubic-bezier(.5,0,.9,.6) infinite}@keyframes a{from{transform:translateY(-36px)}55%,85%{transform:none;opacity:1}86%,to{opacity:0}}"),
    "DERIVA": ("2614", "#e6ff4a", "#140e2e",
               '<path d="M-39-48h78v96h-78z" fill="#2a2140"/><path d="M-42-48h4v96h-4z" fill="#3df5ff"/><path d="M38-48h4v96h-4z" fill="#ff3d9a"/>'
               '<g class="a" fill="#8a80ad"><path d="M-2-72h4v15h-4zM-2-42h4v15h-4zM-2-12h4V3h-4zM-2 18h4v15h-4zM-2 48h4v15h-4z"/></g>'
               '<g class="b"><path d="M-9 3H9v33H-9z" fill="#e6ff4a"/><path d="M-6 9H6v6H-6zM-6 24H6v6H-6z" fill="#140e2e"/></g>',
               ".a{animation:a .5s linear infinite}@keyframes a{to{transform:translateY(30px)}}"
               ".b{animation:b 2.4s ease-in-out infinite alternate}@keyframes b{from{transform:translateX(-21px) rotate(9deg)}to{transform:translateX(21px) rotate(-9deg)}}"),
    "KORONA": ("", "#ffc94a", "#3a1a3c",
               '<path d="M-66 6h27v27h-27z" fill="#ffc94a"/><path d="M-60 12h3v6h3v-6h3v6h3v-6h3v15h-15z" fill="#3a1a3c"/>'
               '<path d="M39-33h27v27H39z" fill="#4fc3ff"/><path d="M45-27h3v6h3v-6h3v6h3v-6h3v15H45z" fill="#3a1a3c"/>'
               '<path d="M-12-36H9v18H-12zM6 18h21v18H6z" fill="#8d7a95"/>'
               '<g class="a" fill="#ffc94a"><path d="M-36 12h5v5h-5zM-30 21h5v5h-5zM-24 9h5v5h-5z"/></g>'
               '<g class="b" fill="#4fc3ff"><path d="M30-21h5v5h-5zM24-12h5v5h-5zM18-24h5v5h-5z"/></g>',
               ".a{animation:a 2s linear infinite}@keyframes a{to{transform:translate(57px,-27px)}}"
               ".b{animation:b 2s linear infinite}@keyframes b{to{transform:translate(-51px,30px)}}"),
}
ROOM = "#1b1136"


def cabinet(name):
    score, colour, night, art, css = CABINETS[name]
    h, dark = 264, "#0d0820"
    floor = "".join(f'<rect x="{i * 28}" y="{240 + j * 12}" width="28" height="12" fill="{"#3b2768" if (i + j) % 2 else "#2a1b50"}"/>'
                    for i in range(10) for j in range(2))
    label = f"BEAT {score}" if score else "5 LEVELS"
    body = (f'<rect width="280" height="{h}" fill="{ROOM}"/>{floor}'
            f'<path d="M41 12h198v240H41z" fill="{dark}"/><path d="M35 12h9v240h-9zM236 12h9v240h-9z" fill="{colour}"/>'
            f'<path d="M44 12h192v42H44z" fill="{colour}"/>{letters(name, 140, 19, 4, dark)}'
            f'<path d="M56 63h168v108H56z" fill="{night}"/><clipPath id="c"><path d="M56 63h168v108H56z"/></clipPath>'
            f'<g clip-path="url(#c)"><g transform="translate(140 117)">{art}</g></g>'
            f'{letters(label, 140, 180, 3, AMBER)}'
            f'<path d="M44 210h192v24H44z" fill="{colour}"/><path d="M71 219h24v9H71z" fill="{dark}"/><path d="M80 210h6v15h-6z" fill="#c9d4ea"/><path d="M76 204h14v10H76z" fill="#ff5147"/>'
            f'<path d="M164 218h12v9h-12zM185 218h12v9h-12z" fill="{dark}"/>')
    return svg(220, h, f"{name.title()}: {label.lower()}", f'<g transform="translate(-30 0)">{body}</g>', css)


def arcade_sign():
    bulbs = "".join(f'<rect class="{"a" if i % 2 else "b"}" x="{9 + i * 24}" y="{y}" width="6" height="6" fill="{AMBER}"/>'
                    for i in range(35) for y in (9, 66))
    css = ".a,.b{animation:a 1s steps(1) infinite}.b{animation-delay:-.5s}@keyframes a{50%{opacity:.25}}"
    return svg(W, 81, "I trained six more AIs. Beat them too", f'<rect width="{W}" height="81" fill="{ROOM}"/>{bulbs}'
               + letters("I TRAINED SIX MORE AIS. BEAT THEM TOO", W / 2, 30, 3, WHITE), css)


# ---------------------------------------------------------------- the live broadcast
SIZE = 720                    # width of everything on the profile, in pixels
ROUNDS, BROADCASTS = 12, 24   # matches in one broadcast, and how many different broadcasts
ROUND = 10.0                  # seconds per match
PICK, SHOT, RESULT = 4.5, 6.0, 7.0  # when the model answers, the striker shoots, the score appears
LOOP = ROUND * (ROUNDS + 1)   # the extra round is the full-time card


def fits(text, px, width):
    return len(columns(text)) * px <= width


def picture(image, alt, width=SIZE):
    """GitHub turns a plain image into a link to its file. Inside <picture> it stays a picture."""
    return f'<picture><img src="./img/{image}" width="{width}" align="top" alt="{alt}"></picture>'


def link(href, image, alt, width=SIZE):
    return f'<a href="{href}"><img src="./img/{image}" width="{width}" align="top" alt="{alt}"></a>'


def programme(number):
    """Twelve matches that look like the whole tournament: 7 or 8 right for the model, 3 or 4 draws."""
    rnd = random.Random(1000 + number)
    while True:
        games = rnd.sample(MATCHES, ROUNDS)
        right, draws = sum(m[3] == m[4] for m in games), sum(m[3] == 1 for m in games)
        if right in (7, 8) and draws in (3, 4) and games[0][3] != 1:
            return games


def share(seconds):
    return f"{100 * seconds / LOOP:.3f}%"


def window(name, start, end):
    """An animation that shows its element only between two moments of its round."""
    before = f"0%,{share(start - .01)}{{opacity:0}}" if start else ""
    return f"@keyframes {name}{{{before}{share(start)},{share(end - .01)}{{opacity:1}}{share(end)},100%{{opacity:0}}}}"


def timed(name, start, body, still=False):
    """Show body with one of the windows above, in the round that begins at start seconds."""
    return f'<g class="t{" s" if still else ""}" style="animation-name:{name};animation-delay:{start - LOOP:g}s">{body}</g>'


def broadcast(number):
    games = programme(number)
    right = sum(m[3] == m[4] for m in games)
    fans, wave = crowd()
    stand, boards, grass, tally = 288, 348, 441, 606
    out = [f'<rect width="{W}" height="663" fill="{SKY}"/>']
    rnd = random.Random(5)
    out += [f'<rect x="{rnd.choice([rnd.randint(2, 55), rnd.randint(785, 836)])}" y="{rnd.randint(4, 230)}" width="3" height="3" fill="#8ea4cf"/>' for _ in range(26)]
    for x in (9, W - 48):  # floodlights
        out.append(f'<path d="M{x + 16} 72h7v216h-7zM{x} 24h39v51h-39z" fill="#51679f"/><g fill="#fff6c9">'
                   + "".join(f'<rect x="{x + 4 + i * 11}" y="{29 + j * 15}" width="9" height="11"/>' for i in range(3) for j in range(3)) + "</g>")
    out.append(f'<path d="M60 12h720v264H60zM180 276h18v12h-18zM642 276h18v12h-18z" fill="{STEEL}"/><path d="M66 18h708v252H66z" fill="{PANEL}"/>')
    out.append(letters("BEAT MY MODEL", 90, 36, 6, AMBER, "start"))
    out.append(f'<g transform="translate(0 {stand})">{fans}</g>')

    # pitch, goal, players
    out.append(f'<g transform="translate(0 {grass})">'
               + "".join(f'<rect x="{i * 84}" width="84" height="165" fill="{"#2e9b4f" if i % 2 else "#278a45"}"/>' for i in range(10))
               + '<path d="M0 12h840v4H0zM600 16h4v149h-4z" fill="#e9fff0" opacity=".8"/><g fill="#d8ecff" opacity=".55">'
               + "".join(f'<path d="M{x} 39h2v96h-2z"/>' for x in range(726, 816, 12)) + "".join(f'<path d="M720 {y}h96v2h-96z"/>' for y in range(48, 135, 12))
               + '</g><path d="M714 33h108v6H714zM714 33h6v105h-6z" fill="#fff"/></g>')
    robot = sprite(ROBOT, SKIN, 0, 0, 6)
    ball = '<path d="M3-3h12v3h3v12h-3v3H3v-3H0V0h3z" fill="#fff"/><path d="M6 3h6v6H6z" fill="#16161d"/>'
    out.append(f'<defs><g id="r">{robot}</g><g id="b">{ball}</g></defs>')
    out.append(f'<g transform="translate(165 {grass + 66})"><g class="p"><rect y="69" width="48" height="6" fill="#14602e" opacity=".5"/>{sprite(PLAYER, SKIN, 0, 0, 6)}</g></g>')
    out.append(f'<use href="#r" class="k" x="654" y="{grass + 66}"/><use href="#b" class="o" x="237" y="{grass + 123}"/>')

    score = 0
    for i, (home, away, result, outcome, pick, sure) in enumerate(games):
        start, good = i * ROUND, outcome == pick
        score += good
        said = [home, "A DRAW", away][pick]
        out.append(timed("all", start, letters(f"{i + 1}/{ROUNDS}", 750, 36, 6, STEEL, "end")
                         + letters(home, 90, 105, 6, WHITE, "start") + letters(away, 90, 162, 6, WHITE, "start"), i == 0))
        out.append(timed("ask", start, letters("-", 750, 105, 6, STEEL, "end") + letters("-", 750, 162, 6, STEEL, "end")))
        out.append(timed("guess", start, letters("WHO WINS? GUESS BEFORE THE SHOT", 90, 225, 3, GREEN, "start"), i == 0))
        for side, name in enumerate([home, "DRAW", away]):
            x, (bg, fg) = side * 280, COLOURS.get(name, ("#ffffff", "#142a5e"))
            px = 4 if fits(name, 4, 262) else 3
            text = letters(name, x + 140, boards + (30 if side == 1 else 17), px, fg) + ("" if side == 1 else letters("WIN", x + 140, boards + 55, 3, fg))
            out.append(timed("all", start, f'<path d="M{x} {boards}h280v93h-280z" fill="#0d1d45"/><path d="M{x + 3} {boards + 3}h274v84h-274z" fill="{bg}"/>'
                             f'<path d="M{x + 3} {boards + 81}h274v6h-274z" opacity=".22"/>{text}', i == 0))
            if side != outcome:
                out.append(timed("end", start, f'<path d="M{x} {boards}h280v93h-280z" fill="#0d1d45" opacity=".72"/>'))
        x = pick * 280
        head = (f'<path d="M{x + 98} {boards - 48}h84v51h-84z" fill="{AMBER}"/><path d="M{x + 104} {boards - 42}h72v45h-72z" fill="{PANEL}"/>'
                + sprite(ROBOT[:6], SKIN, x + 119, boards - 36, 6))
        out.append(timed("pick", start, f'<path d="M{x + 6} {boards + 6}h268v78h-268z" fill="none" stroke="{AMBER}" stroke-width="6"/>{head}'))
        out.append(timed("said", start, letters(f"MY MODEL SAYS {said}, {sure}% SURE", 90, 225, 3, AMBER, "start")))
        x = outcome * 280
        a, b = result.split("-")
        out.append(timed("end", start, letters(a, 750, 105, 6, AMBER, "end") + letters(b, 750, 162, 6, AMBER, "end")
                         + letters("MY MODEL GOT IT. SAVED!" if good else "MY MODEL MISSED IT. GOAL!", 90, 225, 3, RED if good else GREEN, "start")
                         + f'<path d="M{x + 6} {boards + 6}h268v78h-268z" fill="none" stroke="{GREEN}" stroke-width="9"/>'))
        out.append(timed("save" if good else "goal", start, f'<use href="#b" x="237" y="{grass + 123}"/>'))
        pose = f'<g class="h"><use href="#r" x="654" y="{grass + 48}"/></g>' if good else f'<use href="#r" transform="translate(706 {grass + 96}) rotate(90)"/>'
        out.append(timed("pose", start, pose))
        out.append(timed("tally", start + RESULT, letters(f"MY MODEL: {score} OUT OF {i + 1}. AND YOU?", W / 2, tally + 20, 3, AMBER)))

    start = ROUNDS * ROUND
    out.append(timed("all", start, f'<path d="M66 90h708v174H66z" fill="{PANEL}"/>' + letters("END", 750, 36, 6, STEEL, "end")
                     + letters(f"MODEL {right}/{ROUNDS}. YOU?", W / 2, 120, 6, WHITE) + letters("ITS WEAKNESS: IT NEVER SEES A DRAW", W / 2, 195, 3, RED)
                     + letters("COME BACK LATER FOR NEW MATCHES", W / 2, 231, 3, GREEN)
                     + "".join(f'<path d="M{x * 280} {boards}h280v93h-280z" fill="#0d1d45"/><path d="M{x * 280 + 3} {boards + 3}h274v84h-274z" fill="{c}"/>'
                               + letters(t, x * 280 + 140, boards + 30, 4, "#ffffff") for x, (t, c) in enumerate([("FULL", "#c8102e"), ("TIME", "#1746a2"), ("SCORE?", "#0b7a40")]))))
    out.append(timed("pose", start, f'<g class="h"><use href="#r" x="654" y="{grass + 48}"/></g>') + timed("goal", start, f'<use href="#b" x="237" y="{grass + 123}"/>'))
    out.append(timed("tally", start + RESULT, letters("COUNT YOUR POINTS. CAN YOU BEAT IT?", W / 2, tally + 20, 3, AMBER), True))
    out.insert(1, f'<path d="M0 {tally}h{W}v57H0z" fill="{PANEL}"/>')

    # time left to guess, then the dark grid that turns lettering into LEDs
    out.append(f'<path class="c" d="M90 255h660v6H90z" fill="{GREEN}"/>')
    out.append(f'<defs><pattern id="g" width="3" height="3" patternUnits="userSpaceOnUse"><path d="M0 0h3v.6h-2.4v2.4h-.6z" fill="{PANEL}"/></pattern></defs>'
               '<path d="M66 18h708v252H66z" fill="url(#g)" shape-rendering="auto"/>')
    r = lambda t: f"{100 * t / ROUND:.1f}%"
    move = lambda x, y: f"transform:translate({x}px,{y}px)"
    css = (f".t{{animation-duration:{LOOP:g}s;animation-iteration-count:infinite;animation-timing-function:linear}}"
           + window("all", 0, ROUND) + window("ask", 0, RESULT) + window("guess", 0, PICK) + window("pick", PICK, ROUND) + window("said", PICK, RESULT)
           + window("end", RESULT, ROUND) + window("pose", SHOT + .5, ROUND) + window("tally", 0, ROUND)
           + f"@keyframes goal{{0%,{share(SHOT - .01)}{{opacity:0;transform:none}}{share(SHOT)}{{opacity:1;transform:none}}{share(SHOT + .4)}{{{move(250, -92)}}}"
             f"{share(SHOT + .8)},{share(ROUND - .01)}{{opacity:1;{move(528, -66)}}}{share(ROUND)},100%{{opacity:0;{move(528, -66)}}}}}"
           + f"@keyframes save{{0%,{share(SHOT - .01)}{{opacity:0;transform:none}}{share(SHOT)}{{opacity:1;transform:none}}{share(SHOT + .3)}{{{move(230, -80)}}}"
             f"{share(SHOT + .6)}{{{move(402, -60)}}}{share(SHOT + 1)}{{{move(330, -84)}}}{share(SHOT + 1.4)},{share(ROUND - .01)}{{opacity:1;{move(270, 0)}}}{share(ROUND)},100%{{opacity:0;{move(270, 0)}}}}}"
           + f".p,.k,.o,.c{{animation:p {ROUND:g}s steps(1) infinite}}@keyframes p{{0%,{r(SHOT - .9)}{{{move(-72, 0)}}}{r(SHOT - .7)}{{{move(-54, -6)}}}{r(SHOT - .5)}{{{move(-36, 0)}}}"
             f"{r(SHOT - .3)}{{{move(-18, -6)}}}{r(SHOT - .1)},100%{{transform:none}}}}"
           + f".o{{animation-name:o}}@keyframes o{{0%{{opacity:1}}{r(SHOT)},100%{{opacity:0}}}}.k{{animation-name:k}}@keyframes k{{0%{{opacity:1}}{r(SHOT + .5)},100%{{opacity:0}}}}"
           + f".c{{animation-name:c;animation-timing-function:linear;transform-origin:90px 0}}@keyframes c{{0%{{transform:scaleX(1)}}{r(PICK)},100%{{transform:scaleX(0)}}}}"
           + ".h{animation:h .5s steps(1) infinite}@keyframes h{50%{transform:translateY(12px)}}" + wave)
    hidden = "<style>.t{opacity:0}@media (prefers-reduced-motion:reduce){.s{opacity:1}}</style>"
    return svg(W, 663, "Beat my model: guess real World Cup matches before the shot", hidden + "".join(out), css)


def build(root, days, hour):
    for folder in ("img", "game"):
        shutil.rmtree(root / folder, ignore_errors=True)
    (root / "img").mkdir()
    save = lambda name, text: (root / "img" / name).write_text(text, encoding="utf-8")
    for number in range(BROADCASTS):
        save(f"live-{number + 1}.svg", broadcast(number))
    save("forecast.svg", forecast())
    alt = "Beat my model, live: guess the result of real World Cup matches before the striker shoots. My model answers too."
    readme = f'<p align="center">{picture(f"live-{hour % BROADCASTS + 1}.svg", alt)}</p>\n\n<br>\n\n'
    readme += f'<p align="center">{picture("forecast.svg", FORECAST)}</p>\n\n<br>\n\n'
    save("arcade.svg", arcade_sign())
    readme += f'<p align="center">{link(ARCADE, "arcade.svg", "I trained six more AIs. Beat them too.")}<br>'
    for name, (score, *_) in CABINETS.items():
        save(f"arcade-{name.lower()}.svg", cabinet(name))
        readme += link(f"{ARCADE}{name.lower()}.html", f"arcade-{name.lower()}.svg",
                       f"Play {name.title()}. " + (f"Score to beat: {score}" if score else "Five levels to beat"), SIZE // 6)
    readme += "</p>\n\n<br>\n\n"
    if any(level for *_, level in days):
        save("swarm.svg", swarm(days))
        readme += f'<p align="center">{picture("swarm.svg", "Small robots eating the green squares of my contribution calendar")}</p>\n\n<br>\n\n'
    readme += ("<div align=\"center\">\n\nI'm Mehdi. I look for patterns where others see randomness.\n\n"
               "Six days before the World Cup, my football model picked the champion, the runner-up and all four semi-finalists. "
               "But it has one weakness. Guess along with it and try to find it.\n\n"
               f"The [six arcade AIs](https://github.com/{USER}/Humain-VS-AI) each learned their game in a different way.\n\n"
               f"Got data that looks like noise? [Send it to me]({LINKEDIN}).\n\n</div>\n")
    (root / "README.md").write_text(readme, encoding="utf-8")


FORECAST = ("My model on 5 June 2026: Spain 32%, Argentina 21%, France 13%, England 6%. "
            "The World Cup on 19 July 2026: Spain, Argentina, England, France.")


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    (here / "winners.json").unlink(missing_ok=True)  # left over from the first version
    now = int(time.time() // 3600)  # the extra step per day keeps 9 o'clock from always showing the same matches
    build(here, calendar(here / "calendar.json"), now + now // 24)
