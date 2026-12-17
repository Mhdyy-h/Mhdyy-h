"""Beat my model: a World Cup guessing game that lives inside a GitHub profile.

`python build.py` draws every picture and writes README.md and the game pages.
Every run opens the profile with the next game, and refreshes the contribution calendar.
`python build.py sign` first adds the author of the triggering issue to the winners.
Standard library only.
"""
import json
import os
import random
import re
import shutil
import sys
import time
import urllib.request
from pathlib import Path
from urllib.parse import quote

USER = "Mhdyy-h"
REPO = f"https://github.com/{USER}/{USER}"
ARCADE = "https://humain-vs-ia.vercel.app/"
LINKEDIN = "https://www.linkedin.com/in/hajjouni-mehdi-6ab75a366"

# 70 real group matches, real scores, and the pick my 7 June 2026 model makes for each.
# (home, away, score, outcome, model's pick, model's confidence)   outcome: 0 home, 1 draw, 2 away
GAMES = [
    [
        ("FRANCE", "SENEGAL", "3-1", 0, 0, 69),
        ("BELGIUM", "EGYPT", "1-1", 1, 0, 68),
        ("USA", "PARAGUAY", "4-1", 0, 2, 57),
        ("QATAR", "SWITZERLAND", "1-1", 1, 2, 54),
        ("PANAMA", "CROATIA", "0-1", 2, 2, 65),
    ],
    [
        ("JORDAN", "ARGENTINA", "1-3", 2, 2, 86),
        ("ECUADOR", "CURACAO", "0-0", 1, 0, 67),
        ("CANADA", "QATAR", "6-0", 0, 0, 65),
        ("SAUDI ARABIA", "URUGUAY", "1-1", 1, 2, 73),
        ("SWEDEN", "TUNISIA", "5-1", 0, 0, 41),
    ],
    [
        ("URUGUAY", "SPAIN", "0-1", 2, 2, 83),
        ("JORDAN", "ALGERIA", "1-2", 2, 2, 55),
        ("BELGIUM", "IRAN", "0-0", 1, 0, 65),
        ("FRANCE", "IRAQ", "3-0", 0, 0, 78),
        ("TURKEY", "USA", "3-2", 0, 0, 56),
    ],
    [
        ("SENEGAL", "IRAQ", "5-0", 0, 0, 72),
        ("EGYPT", "IRAN", "1-1", 1, 2, 48),
        ("PARAGUAY", "AUSTRALIA", "0-0", 1, 0, 48),
        ("PANAMA", "ENGLAND", "0-2", 2, 2, 73),
        ("MEXICO", "SOUTH KOREA", "1-0", 0, 0, 45),
    ],
    [
        ("CZECHIA", "MEXICO", "0-3", 2, 2, 56),
        ("CROATIA", "GHANA", "2-1", 0, 0, 80),
        ("NORWAY", "SENEGAL", "3-2", 0, 0, 51),
        ("SPAIN", "CAPE VERDE", "0-0", 1, 0, 88),
        ("USA", "AUSTRALIA", "2-0", 0, 2, 41),
    ],
    [
        ("SCOTLAND", "BRAZIL", "0-3", 2, 2, 75),
        ("COLOMBIA", "PORTUGAL", "0-0", 1, 2, 41),
        ("NETHERLANDS", "SWEDEN", "5-1", 0, 0, 73),
        ("BOSNIA", "QATAR", "3-1", 0, 0, 54),
        ("NEW ZEALAND", "BELGIUM", "1-5", 2, 2, 82),
    ],
    [
        ("UZBEKISTAN", "COLOMBIA", "1-3", 2, 2, 69),
        ("SWITZERLAND", "CANADA", "2-1", 0, 0, 63),
        ("GERMANY", "IVORY COAST", "2-1", 0, 0, 68),
        ("NETHERLANDS", "JAPAN", "2-2", 1, 0, 58),
        ("URUGUAY", "CAPE VERDE", "2-2", 1, 0, 76),
    ],
    [
        ("SCOTLAND", "MOROCCO", "0-1", 2, 2, 61),
        ("GERMANY", "CURACAO", "7-1", 0, 0, 80),
        ("JAPAN", "SWEDEN", "1-1", 1, 0, 63),
        ("SWITZERLAND", "BOSNIA", "4-1", 0, 0, 65),
        ("IRAN", "NEW ZEALAND", "2-2", 1, 0, 78),
    ],
    [
        ("AUSTRIA", "JORDAN", "3-1", 0, 0, 56),
        ("IRAQ", "NORWAY", "1-4", 2, 2, 52),
        ("BRAZIL", "HAITI", "3-0", 0, 0, 80),
        ("PORTUGAL", "DR CONGO", "1-1", 1, 0, 71),
        ("ENGLAND", "CROATIA", "4-2", 0, 0, 61),
    ],
    [
        ("TUNISIA", "NETHERLANDS", "1-3", 2, 2, 68),
        ("MEXICO", "SOUTH AFRICA", "2-0", 0, 0, 67),
        ("PORTUGAL", "UZBEKISTAN", "5-0", 0, 0, 79),
        ("ALGERIA", "AUSTRIA", "3-3", 1, 2, 48),
        ("IVORY COAST", "ECUADOR", "1-0", 0, 2, 41),
    ],
    [
        ("TURKEY", "PARAGUAY", "0-1", 2, 0, 47),
        ("CURACAO", "IVORY COAST", "0-2", 2, 2, 71),
        ("CANADA", "BOSNIA", "1-1", 1, 0, 63),
        ("NORWAY", "FRANCE", "1-4", 2, 2, 68),
        ("ARGENTINA", "AUSTRIA", "2-0", 0, 0, 81),
    ],
    [
        ("ENGLAND", "GHANA", "0-0", 1, 0, 74),
        ("ARGENTINA", "ALGERIA", "3-0", 0, 0, 79),
        ("ECUADOR", "GERMANY", "2-1", 0, 2, 45),
        ("TUNISIA", "JAPAN", "0-4", 2, 2, 63),
        ("CAPE VERDE", "SAUDI ARABIA", "0-0", 1, 2, 45),
    ],
    [
        ("DR CONGO", "UZBEKISTAN", "3-1", 0, 1, 37),
        ("SPAIN", "SAUDI ARABIA", "4-0", 0, 0, 81),
        ("HAITI", "SCOTLAND", "0-1", 2, 2, 58),
        ("AUSTRALIA", "TURKEY", "2-0", 0, 2, 60),
        ("CZECHIA", "SOUTH AFRICA", "1-1", 1, 0, 40),
    ],
    [
        ("SOUTH AFRICA", "SOUTH KOREA", "1-0", 0, 2, 49),
        ("BRAZIL", "MOROCCO", "1-1", 1, 0, 60),
        ("NEW ZEALAND", "EGYPT", "1-3", 2, 2, 66),
        ("COLOMBIA", "DR CONGO", "1-0", 0, 0, 71),
        ("GHANA", "PANAMA", "1-0", 0, 0, 46),
    ],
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
def screen(lines, title, confetti=False):
    """The big LED screen. lines: (text, size 1-3, colour, blink?)"""
    gap, pad = 18, 27
    inner = sum(7 * 3 * size for _, size, *_ in lines) + gap * (len(lines) - 1)
    h = inner + pad * 2 + 42
    rnd = random.Random(5)
    body = [f'<rect width="{W}" height="{h}" fill="{SKY}"/>']
    for _ in range(26):
        x = rnd.choice([rnd.randint(2, 58), rnd.randint(782, 836)])
        body.append(f'<rect x="{x}" y="{rnd.randint(4, h - 60)}" width="3" height="3" fill="#5d76b5"/>')
    for x in (9, W - 48):  # floodlights
        body.append(f'<rect x="{x + 16}" y="72" width="7" height="{h}" fill="#51679f"/>'
                    f'<rect x="{x}" y="24" width="39" height="51" fill="#51679f"/><g class="f">'
                    + "".join(f'<rect x="{x + 4 + i * 11}" y="{29 + j * 15}" width="9" height="11" fill="#fff6c9"/>'
                              for i in range(3) for j in range(3)) + "</g>")
    body.append(f'<rect x="60" y="18" width="720" height="{h - 30}" fill="{STEEL}"/>'
                f'<rect x="66" y="24" width="708" height="{h - 42}" fill="{PANEL}"/>'
                f'<rect x="180" y="{h - 12}" width="18" height="12" fill="{STEEL}"/>'
                f'<rect x="642" y="{h - 12}" width="18" height="12" fill="{STEEL}"/>')
    y = 24 + pad
    for text, size, colour, *blink in lines:
        wide = len(columns(text)) * 3 * size
        assert wide <= 696, (text, wide)
        body.append(letters(text, W / 2, y, 3 * size, colour, extra='class="b"' if blink else ""))
        y += 21 * size + gap
    # dark grid over the lettering turns solid strokes into single LEDs
    body.append('<defs><pattern id="g" width="3" height="3" patternUnits="userSpaceOnUse">'
                f'<path d="M0 0h3v.6h-2.4v2.4h-.6z" fill="{PANEL}"/></pattern></defs>'
                f'<rect x="66" y="24" width="708" height="{h - 42}" fill="url(#g)" shape-rendering="auto"/>')
    css = (".b{animation:b 1.4s steps(1) infinite}@keyframes b{60%{opacity:.15}}"
           ".f{animation:f 5s steps(1) infinite}@keyframes f{92%{opacity:.6}94%{opacity:1}96%{opacity:.7}98%{opacity:1}}")
    if confetti:
        for i in range(70):
            body.append(f'<rect class="c" x="{rnd.randint(0, W)}" y="{rnd.randint(0, h)}" width="6" height="9" '
                        f'fill="{rnd.choice([AMBER, GREEN, RED, WHITE, "#6fb7ff"])}" '
                        f'style="animation-delay:-{rnd.random() * 4:.1f}s"/>')
        css += f".c{{animation:c 4s linear infinite}}@keyframes c{{from{{transform:translateY(-{h}px)}}to{{transform:translateY({h}px)}}}}"
    return svg(W, h, title, "".join(body), css)


def crowd():
    rnd, step, h = random.Random(3), 15, 102
    shirts = ["#e8483f", "#ffd23f", "#f4f4f4", "#3d8bfd", "#37b26c", "#ff8a3d"]
    skins = ["#f1c9a5", "#d9a066", "#a66a3f", "#6e4326"]
    out = [f'<rect width="{W}" height="{h}" fill="{SKY}"/><rect y="12" width="{W}" height="{h}" fill="#0d1d45"/>']
    for c in range(W // step):
        people = ""
        for r in range(4):
            x, y = c * step + (7 if r % 2 else 0), 18 + r * 22
            people += (f'<rect x="{x}" y="{y + 9}" width="12" height="18" fill="{rnd.choice(shirts)}"/>'
                       f'<rect x="{x + 3}" y="{y}" width="6" height="8" fill="{rnd.choice(skins)}"/>')
        out.append(f'<g class="w" style="animation-delay:{c * .045 - 5:.2f}s">{people}</g>')
    return svg(W, h, "A crowd doing the wave", "".join(out),
               ".w{animation:w 5s steps(12) infinite}@keyframes w{0%,14%,100%{transform:none}7%{transform:translateY(-12px)}}")


def board(width, lines, colours, title, h=93):
    """A pitchside advertising board. The ones with a choice on them are links."""
    bg, fg = colours
    body = [f'<rect width="{width}" height="{h}" fill="#0d1d45"/>',
            f'<rect x="3" y="3" width="{width - 6}" height="{h - 9}" fill="{bg}"/>',
            f'<rect x="3" y="{h - 12}" width="{width - 6}" height="6" fill="#000" opacity=".22"/>']
    total = sum(7 * px for _, px in lines) + 9 * (len(lines) - 1)
    y = (h - 9 - total) / 2 + 1
    for text, px in lines:
        assert len(columns(text)) * px <= width - 18, text
        body.append(letters(text, width / 2, y, px, fg))
        y += 7 * px + 9
    return svg(width, h, title, "".join(body))


PLAYER = ["..hhh...", "..hss...", "..sss...", ".yyyyy..", "syyyyys.", "s.yyy.s.", "..yyy...", "..bbb...", "..b.b...", ".ss.ss..", ".s...s..", "kk...kk."]
ROBOT = ["...r....", "...g....", ".ggggg..", ".gcgcg..", ".ggggg..", "..ddd...", "ggggggg.", "g.ggg.g.", "g.ggg.g.", "..g.g...", "..g.g...", ".dd.dd.."]
SKIN = {"h": "#3a2412", "s": "#d9a066", "y": AMBER, "b": "#1b3a8a", "k": "#16161d",
        "r": "#ff5147", "g": "#c9d4ea", "c": "#17c3ff", "d": "#6f80a6"}


def pitch():
    h = 165
    body = ["".join(f'<rect x="{i * 84}" width="84" height="{h}" fill="{"#2e9b4f" if i % 2 else "#278a45"}"/>' for i in range(10)),
            f'<path d="M0 12h{W}v4H0zM600 16h4v{h}h-4z" fill="#e9fff0" opacity=".8"/>']
    # goal, with net
    net = "".join(f'<path d="M{x} 39h2v96h-2z"/>' for x in range(726, 816, 12)) + \
          "".join(f'<path d="M720 {y}h96v2h-96z"/>' for y in range(48, 135, 12))
    body.append(f'<g fill="#d8ecff" opacity=".55">{net}</g><path d="M714 33h108v6H714zM714 33h6v105h-6z" fill="#fff"/>')
    body.append(f'<g class="p"><rect x="165" y="135" width="48" height="6" fill="#14602e" opacity=".5"/>{sprite(PLAYER, SKIN, 165, 66, 6)}</g>')
    body.append(f'<g class="k">{sprite(ROBOT, SKIN, 654, 66, 6)}</g>')
    body.append('<g class="o"><path d="M240 120h12v3h3v12h-3v3h-12v-3h-3v-12h3z" fill="#fff"/><path d="M243 126h6v6h-6z" fill="#16161d"/></g>')
    css = (".p{animation:p 4s steps(1) infinite}@keyframes p{0%,100%{transform:translateX(-72px)}4%{transform:translate(-54px,-6px)}"
           "8%{transform:translateX(-36px)}12%{transform:translate(-18px,-6px)}16%,60%{transform:none}}"
           ".o{animation:o 4s linear infinite}@keyframes o{0%,17%{transform:none}25%{transform:translate(250px,-92px)}"
           "33%,80%{transform:translate(528px,-66px)}82%,100%{transform:none;opacity:1}81%{opacity:0}}"
           ".k{animation:k 4s steps(1) infinite}@keyframes k{0%,100%{transform:none}6%{transform:translateY(-6px)}12%{transform:none}"
           "24%{transform:translateY(-12px)}28%{transform:translateY(-24px)}36%{transform:translateY(-6px)}40%{transform:none}}")
    return svg(W, h, "A striker in orange shoots past a robot goalkeeper", "".join(body), css)


def forecast():
    rows = [("SPAIN", "32%", "SPAIN", "1"), ("ARGENTINA", "21%", "ARGENTINA", "2"),
            ("FRANCE", "13%", "ENGLAND", "3"), ("ENGLAND", "6%", "FRANCE", "4")]
    h = 354
    ys = [141 + i * 48 for i in range(4)]
    body = [f'<rect width="{W}" height="{h}" fill="{STEEL}"/><rect x="6" y="6" width="{W - 12}" height="{h - 12}" fill="{PANEL}"/>',
            letters("MY MODEL SAID", 45, 33, 3, AMBER, "start"), letters("5 JUNE 2026", 45, 66, 3, STEEL, "start"),
            letters("THE WORLD CUP SAID", 795, 33, 3, AMBER, "end"), letters("19 JULY 2026", 795, 66, 3, STEEL, "end")]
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
    return svg(280, h, f"{name.title()}: {label.lower()}", body, css)


def arcade_sign():
    bulbs = "".join(f'<rect class="{"a" if i % 2 else "b"}" x="{9 + i * 24}" y="{y}" width="6" height="6" fill="{AMBER}"/>'
                    for i in range(35) for y in (9, 66))
    css = ".a,.b{animation:a 1s steps(1) infinite}.b{animation-delay:-.5s}@keyframes a{50%{opacity:.25}}"
    return svg(W, 81, "I trained six more AIs. Beat them too", f'<rect width="{W}" height="81" fill="{ROOM}"/>{bulbs}'
               + letters("I TRAINED SIX MORE AIS. BEAT THEM TOO", W / 2, 30, 3, WHITE), css)


# ---------------------------------------------------------------- pages
def fits(text, px, width):
    return len(columns(text)) * px <= width


def link(href, image, width, alt, here):
    img = f'<img src="{here}img/{image}" width="{width}" align="top" alt="{alt}">'
    return f'<a href="{href}">{img}</a>' if href else img


def slug(name):
    return "pick-" + name.lower().replace(" ", "-") + ".svg"


def nice(name):
    return {"USA": "USA", "DR CONGO": "DR Congo"}.get(name, name.title())


def answers(game, n, score, here, pages):
    home, away, _, outcome, *_ = game[n]
    out = []
    for pick, name in enumerate([home, "DRAW", away]):
        right = pick == outcome
        out.append(link(f"{pages}{n + 1}-{score + right}-{'right' if right else 'wrong'}.md", slug(name), "33.33%",
                        "Draw" if pick == 1 else f"{nice(name)} win", here))
    return "".join(out)


def scene(top, top_alt, row, here):
    return (f'<p align="center">{link("", top, "100%", top_alt, here)}{link("", "crowd.svg", "100%", "", here)}'
            f'{row}{link("", "pitch.svg", "100%", "", here)}')


def opening(game):
    home, away = game[0][:2]
    title = f"{home} V {away}"
    names = [(title, 2, WHITE)] if fits(title, 6, 696) else [(home, 2, WHITE), (f"V {away}", 2, WHITE)]
    return screen([("BEAT MY MODEL", 3, AMBER), *names, ("WHO WINS? CLICK A BOARD", 1, GREEN, True)], "Beat my model")


def write_game(root, g, game):
    """One game is five matches: a start page, then one page for every possible score."""
    pages, art = root / "game" / str(g), root / "img" / str(g)
    pages.mkdir(parents=True)
    art.mkdir(parents=True)
    home_link = f"[Back to my profile](https://github.com/{USER})"
    question = f"First match: {nice(game[0][0])} v {nice(game[0][1])}. Who wins?"
    (art / "start.svg").write_text(opening(game), encoding="utf-8")
    (pages / "start.md").write_text(scene(f"{g}/start.svg", f"Beat my model. {question}", answers(game, 0, 0, "../../", ""), "../../")
                                    + f"</p>\n\nRound 1 of {len(game)}. {home_link}\n", encoding="utf-8")
    for n, (home, away, result, outcome, pick, sure) in enumerate(game, 1):
        model = sum(m[3] == m[4] for m in game[:n])
        said = [home, "A DRAW", away][pick]
        got = pick == outcome
        reply = next(t for t in (f"MY MODEL SAID {said}, {sure}% SURE, AND {'GOT IT' if got else 'MISSED'}",
                                 f"MY MODEL SAID {said}, {sure}%. {'RIGHT' if got else 'WRONG'}") if fits(t, 3, 690))
        for right in (True, False):
            for score in range(n + 1):
                if (right and score == 0) or (not right and score == n):
                    continue
                name, last = f"{n}-{score}-{'right' if right else 'wrong'}", n == len(game)
                lines = [("YOU GOT IT" if right else "NOT THIS TIME", 2, GREEN if right else RED),
                         (f"{home} {result} {away}", 1, WHITE), (reply, 1, STEEL),
                         (f"YOU {score}-{model} MODEL", 3 if last else 2, AMBER)]
                if not last:
                    lines.append((f"NEXT: {game[n][0]} V {game[n][1]}", 1, GREEN, True))
                    row, text = answers(game, n, score, "../../", ""), f"Round {n + 1} of {len(game)}. {home_link}"
                else:
                    won = score > model
                    lines.append(("YOU BEAT MY MODEL!" if won else "LEVEL. NOT BAD AT ALL" if score == model else "MY MODEL WINS. REMATCH?", 1,
                                  GREEN if won else AMBER if score == model else RED, True))
                    sign_up = f"{REPO}/issues/new?title={quote(f'I beat the model {score}-{model}')}&body={quote('Press the green button and your name goes up on the board.')}"
                    row = link(f"../{g % len(GAMES) + 1}/start.md", "again.svg", "50%", "Play five new matches", "../../") + \
                        link(sign_up if won else f"https://github.com/{USER}/FIFA-World-cup-prediction-2026",
                             "sign.svg" if won else "look.svg", "50%", "Sign the winners' board" if won else "Look inside the model", "../../")
                    text = ("**Its blind spot:** over all 72 group matches the model got 44 right. It found the winner in 44 of the 52 "
                            f"matches that had one, and it missed every one of the 20 draws.\n\n{home_link}")
                (art / f"{name}.svg").write_text(screen(lines, f"You {score}, model {model}", confetti=last and score > model), encoding="utf-8")
                (pages / f"{name}.md").write_text(
                    scene(f"{g}/{name}.svg", f"{nice(home)} {result} {nice(away)}. You {score}, model {model}.", row, "../../")
                    + f"</p>\n\n{text}\n", encoding="utf-8")


def build(root, winners, days, today):
    for folder in ("img", "game"):
        shutil.rmtree(root / folder, ignore_errors=True)
        (root / folder).mkdir()
    save = lambda name, text: (root / "img" / name).write_text(text, encoding="utf-8")
    save("crowd.svg", crowd())
    save("pitch.svg", pitch())
    save("forecast.svg", forecast())
    save(slug("DRAW"), board(280, [("DRAW", 4)], ("#ffffff", "#142a5e"), "Draw"))
    for name, colours in COLOURS.items():
        save(slug(name), board(280, [(name, 4 if fits(name, 4, 262) else 3), ("WIN", 3)], colours, f"{nice(name)} win"))
    save("again.svg", board(420, [("NEW MATCHES", 4)], ("#ffffff", "#142a5e"), "Play five new matches"))
    save("sign.svg", board(420, [("SIGN THE BOARD", 4)], ("#1fa35b", "#ffffff"), "Sign the winners' board"))
    save("look.svg", board(420, [("LOOK INSIDE IT", 4)], ("#3d8bfd", "#ffffff"), "Look inside the model"))
    if winners:
        user, score = winners[-1]["user"].upper(), winners[-1]["score"]
        wall = next(t for t in (f"LAST TO BEAT IT: {user} {score}", f"{user} {score}", user) if fits(t, 3, 800))
    else:
        wall = "NOBODY HAS SIGNED THE WINNERS' BOARD YET"
    save("wall.svg", board(W, [(wall, 3)], ("#0a1530", AMBER), wall.capitalize(), 57))
    for g, game in enumerate(GAMES, 1):
        write_game(root, g, game)

    game = GAMES[today]
    readme = scene(f"{today + 1}/start.svg", f"Beat my model. First match: {nice(game[0][0])} v {nice(game[0][1])}. Who wins? Click a board.",
                   answers(game, 0, 0, "./", f"{REPO}/blob/HEAD/game/{today + 1}/"), "./")
    readme += link("", "wall.svg", "100%", wall.capitalize(), "./") + "</p>\n\n"
    forecast_alt = ("My model on 5 June 2026: Spain 32%, Argentina 21%, France 13%, England 6%. "
                    "The World Cup on 19 July 2026: Spain, Argentina, England, France.")
    readme += f'<p align="center">{link(f"https://github.com/{USER}/FIFA-World-cup-prediction-2026", "forecast.svg", "100%", forecast_alt, "./")}</p>\n\n'
    save("arcade.svg", arcade_sign())
    readme += f'<p align="center">{link(ARCADE, "arcade.svg", "100%", "I trained six more AIs. Beat them too.", "./")}'
    for name, (score, *_) in CABINETS.items():
        save(f"arcade-{name.lower()}.svg", cabinet(name))
        readme += link(f"{ARCADE}{name.lower()}.html", f"arcade-{name.lower()}.svg", "33.33%",
                       f"Play {name.title()}. " + (f"Score to beat: {score}" if score else "Five levels to beat"), "./")
    readme += "</p>\n\n"
    if any(level for *_, level in days):
        save("swarm.svg", swarm(days))
        readme += f'<p align="center">{link("", "swarm.svg", "100%", "A swarm of small robots eating the green squares of my contribution calendar", "./")}</p>\n\n'
    readme += ("I'm Mehdi. I look for patterns where others see randomness.\n\n"
               "Six days before the World Cup, my football model picked the champion, the runner-up and all four semi-finalists. "
               "But it has one weakness. Play against it and try to find it.\n\n"
               f"The [six arcade AIs](https://github.com/{USER}/Humain-VS-AI) each learned their game in a different way.\n\n"
               f"Got data that looks like noise? [Send it to me]({LINKEDIN}).\n")
    (root / "README.md").write_text(readme, encoding="utf-8")


def sign(winners):
    """Add the issue's author to the winners, if the title is a possible winning score."""
    issue = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))["issue"]
    score = re.fullmatch(r"I beat the model ([0-5])-([0-5])", issue["title"].strip())
    user = issue["user"]["login"]
    possible = {sum(m[3] == m[4] for m in game) for game in GAMES}
    if not score or int(score[2]) not in possible or score[1] <= score[2] or not re.fullmatch(r"[A-Za-z0-9-]{1,39}", user):
        return winners
    return [w for w in winners if w["user"] != user] + [{"user": user, "score": f"{score[1]}-{score[2]}"}]


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    store = here / "winners.json"
    people = json.loads(store.read_text(encoding="utf-8")) if store.exists() else []
    if "sign" in sys.argv:
        people = sign(people)
    store.write_text(json.dumps(people, indent=1) + "\n", encoding="utf-8")
    build(here, people, calendar(here / "calendar.json"), int(time.time() // 3600) % len(GAMES))
