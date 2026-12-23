#!/usr/bin/env python3
"""Draws the profile images. Standard library only, so the daily job installs nothing.

  python3 film/render.py            redraw from the files in data/
  python3 film/render.py --fetch    first refresh data/days.json and data/github.json (needs GITHUB_TOKEN)

Every image comes out twice: the negative for dark mode and the print for light mode."""
import json
import math
import os
import struct
import sys
import urllib.request
from datetime import date, timedelta
from html import escape
from http.client import HTTPException
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGIN = "rizkyagungnurbaskoro"
GLYPHS = json.loads((ROOT / "film/glyphs.json").read_text())
LOGOS = json.loads((ROOT / "film/logos.json").read_text())   # simple-icons.org, CC0
GOLDEN = 137.50776          # degrees between petals, as in a real flower
MAX_PETALS = 89
MAX_ROSES = 18              # also named in the README and in the thank-you comment

THEMES = {
    "negative": {"film": "#F4709B", "edge": "#2B0817", "frame": "#0B0709", "ink": "#FFEFF3", "soft": "#CF9DAD", "pink": "#FF7BA5", "hot": "#FF3D7F",
                     "line": "#3A1F2A", "stem": "#5E7A68", "rim": "#FFD3DF",
                     "petals": ["#5B1431", "#8E1F4B", "#C93268", "#F2588C", "#FF9DBB"], "core": "#2B0817"},
    "print": {"film": "#F6C6D3", "edge": "#A30D43", "frame": "#FFF3F5", "ink": "#1C0B12", "soft": "#7D3A50", "pink": "#D42A66", "hot": "#B80F4A",
                  "line": "#EDB4C4", "stem": "#4C6B58", "rim": "#FFE9EF",
                  "petals": ["#F7BACB", "#F391AF", "#E95F8B", "#D42A66", "#A30D43"], "core": "#7A0A33"},
}


# ---------------------------------------------------------------- text and film
def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".") or "0"


def text(s, x, y, size, fill, face="mono", track=0.0, anchor="start"):
    """Outlined text: images on GitHub cannot load fonts."""
    font, k = GLYPHS[face], size / 1000
    width = sum(font[c][0] * k + track * size for c in s) - track * size
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    out, at = [], 0.0
    for c in s:
        adv, d = font[c]
        if d:
            out.append(f'<path transform="translate({n(at)})" d="{d}"/>')
        at += adv + track * 1000
    return f'<g transform="translate({n(x)} {n(y)}) scale({k:.4f})" fill="{fill}">{"".join(out)}</g>'


def film(w, h, t, edge, holes=60):
    """A piece of 35mm film. The sprocket holes are real holes, so the page shows through."""
    d = [f"M0 0H{w}V{h}H0Z"]
    for y in (12, h - 34):
        for i in range(w // holes):
            x = i * holes + holes / 2 - 15
            d.append(f"M{n(x+5)} {y}h20a5 5 0 0 1 5 5v12a5 5 0 0 1-5 5h-20a5 5 0 0 1-5-5v-12a5 5 0 0 1 5-5z")
    out = [f'<path fill-rule="evenodd" d="{"".join(d)}" fill="{t["film"]}"/>',
           f'<rect x="20" y="72" width="{w-40}" height="{h-120}" rx="5" fill="{t["frame"]}"/>']
    for s, x, anchor in edge:
        out.append(text(s, x, 60, 17, t["edge"], track=.08, anchor=anchor))
    return "".join(out)


SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}


def stamp(s, x, y, h, fill):
    """The date a film camera burns into the corner of the picture."""
    w, g, out = h * .52, h * .035, []
    line = {"a": (g, 0, w-g, 0), "b": (w, g, w, h/2-g), "c": (w, h/2+g, w, h-g), "d": (g, h, w-g, h),
            "e": (0, h/2+g, 0, h-g), "f": (0, g, 0, h/2-g), "g": (g, h/2, w-g, h/2)}
    for c in s:
        if c == "'":
            out.append(f"M{n(x)} {n(y)}v{n(h*.22)}"); x += h * .22
        elif c == " ":
            x += h * .42
        else:
            for a, b, e, f in (line[q] for q in SEG[c]):
                out.append(f"M{n(x+a)} {n(y+b)}L{n(x+e)} {n(y+f)}")
            x += w + h * .24
    return f'<path d="{"".join(out)}" stroke="{fill}" stroke-width="{n(h*.12)}" stroke-linecap="round" fill="none"/>'


def svg(w, h, title, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t"><title id="t">{escape(title)}</title>'
            f'{f"<style>{style}</style>" if style else ""}{body}</svg>\n')


# ---------------------------------------------------------------- the rose
def petal(length, width):
    L, W = length, width
    return (f"M0 0C{n(-W)} {n(-.18*L)} {n(-1.2*W)} {n(-.8*L)} {n(-.5*W)} {n(-.96*L)}"
            f"C{n(-.2*W)} {n(-1.04*L)} {n(.12*W)} {n(-.93*L)} {n(.42*W)} {n(-.98*L)}C{n(1.2*W)} {n(-.84*L)} {n(W)} {n(-.18*L)} 0 0Z")


def level(count, ranked):
    """Which fifth of the active days this one falls in, by number of contributions."""
    return min(4, int(5 * sum(c < count for c in ranked) / len(ranked)))


def rose(cx, cy, radius, counts, t, uid, bloom=False):
    """One petal per active day. Oldest in the heart, newest outside."""
    total, out = len(counts), []
    defs = "".join(f'<radialGradient id="{uid}{i}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{n(radius)}">'
                   f'<stop offset="0" stop-color="{t["core"]}"/><stop offset=".62" stop-color="{c}"/><stop offset="1" stop-color="{c}"/></radialGradient>'
                   for i, c in enumerate(t["petals"]))
    for i in reversed(range(total)):
        size = radius * (.17 + .83 * ((i + 1) / total) ** .72)
        lv = level(counts[i], counts)
        shape = (f'<path d="{petal(size, size*.56)}" fill="url(#{uid}{lv})" stroke="{t["rim"]}" stroke-opacity=".5" stroke-width="1.3"/>')
        if bloom:
            shape = f'<g class="p" style="animation-delay:{.2 + 2.6*i/total:.2f}s">{shape}</g>'
        out.append(f'<g transform="rotate({n(i*GOLDEN % 360)})">{shape}</g>')
    return f'<defs>{defs}</defs><g transform="translate({n(cx)} {n(cy)})">{"".join(out)}</g>'


def hero(t, days):
    counts = [c for _, c in days][-MAX_PETALS:]
    y, m, d = days[-1][0].split("-")
    cx, cy = 905, 282
    corners = "".join(f'<path d="M{cx+sx*225} {cy+sy*150}V{cy+sy*180}H{cx+sx*195}" />' for sx in (-1, 1) for sy in (-1, 1))
    body = (film(1200, 540, t, [("ROSE 400", 30, "start"), ("27", 600, "middle"), ("27A", 1170, "end")])
            + rose(cx - 22, cy - 10, 168, counts, t, "r", bloom=True)
            + f'<g fill="none" stroke="{t["ink"]}" stroke-width="2.5">{corners}</g>'
            + text("Rizky Agung", 62, 236, 104, t["ink"], "serif", -.012)
            + text("Nurbaskoro", 62, 346, 104, t["pink"], "serif", -.012)
            + text("Software, applied AI, product", 66, 414, 27, t["soft"], track=-.01)
            + stamp(f"'{y[2:]} {m} {d}", 1003, 428, 21, t["hot"]))
    style = (".p{animation:b 1.5s cubic-bezier(.2,.8,.2,1) backwards}@keyframes b{from{transform:scale(.3)}}"
             "@media (prefers-reduced-motion:reduce){.p{animation:none}}")
    return svg(1200, 540, f"Rizky Agung Nurbaskoro. Software, applied AI, product. A rose with {len(counts)} petals, one for each recent day with contributions.", body, style)


# ---------------------------------------------------------------- the contact sheet
def pitwall(t):
    track = "M806 318L1046 318C1098 318 1128 292 1124 250C1121 214 1090 212 1096 186C1102 158 1140 156 1138 122C1136 88 1096 82 1052 86L936 94C908 96 904 122 880 118C856 114 852 88 822 92C786 97 770 134 770 176L770 284C770 306 784 318 806 318Z"
    tyre = "".join(f'<circle cx="455" cy="196" r="{r}" fill="none" stroke="{c}" stroke-width="{w}"/>' for r, c, w in
                   ((62, t["ink"], 20), (46, t["hot"], 5), (28, t["soft"], 2), (9, t["soft"], 2)))
    spokes = "".join(f'<path transform="translate(455 196) rotate({a})" d="M0-10V-27" stroke="{t["soft"]}" stroke-width="3"/>' for a in range(0, 360, 36))
    return (f'<g transform="translate(-545 26) scale(.8)" fill="none" stroke-linejoin="round" stroke-linecap="round"><path d="{track}" stroke="{t["line"]}" stroke-width="22"/>'
            f'<path d="{track}" stroke="{t["ink"]}" stroke-width="3"/><path d="M806 318H1000" stroke="{t["hot"]}" stroke-width="9"/></g>{tyre}{spokes}')


def atlas(t):
    out = []
    for x, y, c, ok in ((330, 122, 3, 1), (474, 190, 4, 1), (330, 258, 1, 0)):
        out.append(f'<path d="M150 190C220 190 230 {y} {x-42} {y}" fill="none" stroke="{t["stem"]}" stroke-width="5"{"" if ok else " stroke-dasharray=" + chr(34) + "9 9" + chr(34)}/>')
        out.append(f'<rect x="{x-42}" y="{y-34}" width="84" height="68" rx="4" fill="{t["frame"]}" stroke="{t["ink"] if ok else t["soft"]}" stroke-width="3"/>')
        out.append(rose(x, y, 25, [1, 2, 3, 4, 5, 6, 7, 8, 9] if ok else [1] * 9, t, f"a{x}{y}"))
    leaf = f'<path d="M206 176C214 150 236 144 254 150C248 170 230 180 206 176Z" fill="{t["stem"]}"/>'
    hub = f'<circle cx="124" cy="190" r="42" fill="{t["hot"]}"/><path d="M106 204L124 170L142 204Z" fill="none" stroke="{t["frame"]}" stroke-width="6" stroke-linejoin="round"/>'
    return "".join(out) + leaf + hub


def beanlog(t):
    rows = "".join(f'<path d="M300 {y}H530" stroke="{t["line"]}" stroke-width="2"/><path d="M300 {y-14}h{w}" stroke="{c}" stroke-width="7" stroke-linecap="round"/>'
                   for y, w, c in ((132, 150, t["ink"]), (176, 96, t["pink"]), (220, 178, t["ink"]), (264, 62, t["pink"])))
    def bean(x, y, a, s, c):
        return (f'<g transform="translate({x} {y}) rotate({a}) scale({s})"><ellipse rx="44" ry="64" fill="{c}"/>'
                f'<path d="M4-62C-26-26 28 20-4 62" fill="none" stroke="{t["frame"]}" stroke-width="7" stroke-linecap="round"/></g>')
    return rows + bean(188, 158, 24, 1.05, t["hot"]) + bean(104, 214, -38, .8, t["pink"]) + bean(222, 260, 78, .58, t["petals"][1])


def brewbench(t):
    ribs = "".join(f'<path transform="rotate({a})" d="M0-22C34-40 52-74 40-106" fill="none" stroke="{t["pink"] if i % 2 else t["ink"]}" stroke-width="5" stroke-linecap="round"/>'
                   for i, a in enumerate(range(0, 360, 20)))
    scale = "".join(f'<path d="M{356+i*13} 236v{-26 if i % 5 == 0 else -14}" stroke="{t["soft"]}" stroke-width="2.5"/>' for i in range(14))
    curve = f'<path d="M356 196C384 196 384 172 408 170C436 168 438 138 466 134C496 130 500 112 526 110" fill="none" stroke="{t["hot"]}" stroke-width="6" stroke-linecap="round"/>'
    return (f'<g transform="translate(196 192)"><circle r="116" fill="none" stroke="{t["ink"]}" stroke-width="5"/>{ribs}'
            f'<circle r="17" fill="{t["hot"]}"/></g>{scale}{curve}')


FRAMES = [("pitwall", "FYP-F1-PitStop-Optimization", "Pitwall", pitwall, "A circuit with the pit straight lit, beside a tyre"),
          ("atlas", "atlas", "Atlas", atlas, "One stem feeding three containers, one of them rolled back"),
          ("beanlog", "beanlog", "BeanLog", beanlog, "Coffee beans beside a ledger"),
          ("brew-bench", "brew-bench", "Brew Bench", brewbench, "A V60 dripper from above, its ribs turning like petals")]


CI = {"SUCCESS": "CI PASSED", "FAILURE": "CI FAILED", "ERROR": "CI FAILED", "PENDING": "CI RUNNING", "EXPECTED": "CI RUNNING"}


def frame(t, i, title, art, alt, project):
    """The date burned into the corner is the last commit. The edge shows its CI result; no text means the project has no checks."""
    y, m, d = project["pushed"].split("-")
    edge = [(str(i), 30, "start"), (f"{i}A", 570, "end")] + ([(CI[project["ci"]], 300, "middle")] if project["ci"] else [])
    body = (film(600, 460, t, edge) + f'<g transform="translate(0 14)">{art(t)}</g>'
            + text(title, 44, 388, 56, t["ink"], "serif", -.01) + stamp(f"'{y[2:]} {m} {d}", 442, 366, 20, t["hot"]))
    return svg(600, 460, f"{title}. {alt}. Last commit {project['pushed']}.", body)


# ---------------------------------------------------------------- the camera: live numbers
def camera(t, days, live):
    week = [0] * 7
    for day, count in days:
        week[date.fromisoformat(day).weekday()] += count
    names = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
    top, cx, cy = max(week), 850, 268
    blades = ""
    for i, count in enumerate(week):
        size = 34 + 76 * count / top
        blades += (f'<g transform="translate({cx} {cy}) rotate({n(i * 360 / 7)})"><path d="{petal(size, size * .5)}" fill="{t["hot"] if count == top else t["petals"][2]}" '
                   f'stroke="{t["rim"]}" stroke-width="1.5"/></g>')
        a = math.radians(i * 360 / 7)
        blades += text(names[i], cx + 137 * math.sin(a), cy - 137 * math.cos(a) + 6, 17, t["hot"] if count == top else t["ink"], anchor="middle")
    body = (f'<rect x="150" y="26" width="120" height="30" rx="8" fill="{t["hot"]}"/><rect x="560" y="14" width="250" height="60" rx="12" fill="{t["edge"]}"/>'
            f'<rect x="20" y="48" width="1160" height="400" rx="44" fill="{t["film"]}"/><rect x="20" y="118" width="1160" height="262" fill="{t["frame"]}"/>'
            f'<rect x="1010" y="66" width="120" height="38" rx="6" fill="{t["rim"]}" stroke="{t["edge"]}" stroke-width="3"/>'
            f'<rect x="600" y="64" width="84" height="40" rx="6" fill="{t["edge"]}"/><circle cx="1110" cy="146" r="8" fill="{t["hot"]}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="172" fill="{t["film"]}"/><circle cx="{cx}" cy="{cy}" r="160" fill="{t["frame"]}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="117" fill="{t["core"]}"/>{blades}<circle cx="{cx}" cy="{cy}" r="12" fill="{t["core"]}"/>')
    body += text("ROSE 400", 60, 92, 20, t["edge"], track=.08) + text("35MM F1.4", 60, 424, 20, t["edge"], track=.08)
    for value, label, x, y, h in ((live["contributions"], "contributions in the last year", 62, 150, 84), (len(days), "active days", 62, 292, 44), (live["merged"], "pull requests merged", 300, 292, 44)):
        body += stamp(str(value), x, y, h, t["hot"] if h > 50 else t["ink"]) + text(label, x, y + h + 30, 19, t["soft"])
    busiest = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"][week.index(top)]
    return svg(1200, 470, f"A film camera showing live GitHub numbers: {live['contributions']} contributions in the last year on {len(days)} days, "
               f"{live['merged']} merged pull requests. The lens has a blade for each weekday; {busiest} is the busiest.", body)


# ---------------------------------------------------------------- the tech stack: film canisters
LANGUAGES = {"Python": "python", "TypeScript": "typescript", "Go": "go", "JavaScript": "javascript", "Shell": "gnubash", "Swift": "swift", "Dart": "dart"}
NOT_CODE = {"HTML", "CSS", "SCSS", "CMake", "Dockerfile", "Go Template", "Makefile", "Mako", "Jupyter Notebook"}   # markup, templates, build files, notebooks
SHELVES = [("Build", [("FastAPI", "fastapi"), ("React", "react"), ("Next.js", "nextdotjs"), ("SwiftUI", "swift"), ("Vapor", "vapor"), ("PostgreSQL", "postgresql")]),
           ("Ship and plan", [("Docker", "docker"), ("Nginx", "nginx"), ("Actions", "githubactions"), ("Git", "git"), ("Jira", "jira"), ("Scrum", "SC")]),
           ("Model and measure", [("XGBoost", "XG"), ("scikit-learn", "scikitlearn"), ("pandas", "pandas"), ("SHAP", "SH"), ("Power BI", "BI"), ("Analytics", "googleanalytics")])]


def canister(x, y, t, name, logo, style, tongue=46):
    """A 35mm canister with its film pulled out by `tongue`. Without a free logo it carries initials."""
    back, front = [(t["film"], t["edge"]), (t["core"], t["rim"]), (t["hot"], t["frame"]), (t["rim"], t["core"])][style % 4]
    cap, seed = t["soft"], sum(map(ord, name))
    holes = "".join(f"M{n(x + 126 + k * 26)} {y + h}h12v9h-12z" for k in range(int((tongue - 12) // 26)) for h in (46, 99))
    out = (f'<path fill-rule="evenodd" d="M{x+112} {y+40}H{n(x+112+tongue)}V{y+114}H{x+112}Z{holes}" fill="{t["film"]}"/>'
           f'<rect x="{x+44}" y="{y}" width="32" height="16" rx="3" fill="{cap}"/><rect x="{x+102}" y="{y+34}" width="16" height="86" rx="3" fill="{cap}"/>'
           f'<rect x="{x+12}" y="{y+24}" width="96" height="106" fill="{back}"/>'
           f'<rect x="{x+6}" y="{y+12}" width="108" height="16" rx="5" fill="{cap}"/><rect x="{x+6}" y="{y+126}" width="108" height="16" rx="5" fill="{cap}"/>')
    out += "".join(f'<rect x="{x+20+k*14}" y="{y+108}" width="10" height="10" fill="{front}"/>' for k in range(6) if seed >> k & 1 or k in (0, 5))
    if logo in LOGOS:
        return out + f'<path transform="translate({x+34} {y+42}) scale(2.17)" d="{LOGOS[logo]}" fill="{front}"/>'
    return out + text(logo, x + 60, y + 84, 40, front, "serif", anchor="middle")


def languages(t, live):
    """Film pulled out of each canister is that language's share of the code in public repositories."""
    sizes = {k: v for k, v in live["languages"].items() if k not in NOT_CODE}
    total, top = sum(sizes.values()), sorted((k for k in sizes if k in LANGUAGES), key=sizes.get, reverse=True)[:6]
    height, longest, said = 30 + 118 * len(top), sizes[top[0]], []
    body = f'<rect width="1200" height="{height}" rx="10" fill="{t["frame"]}"/>'
    for i, name in enumerate(top):
        share, y = 100 * sizes[name] / total, 22 + i * 118
        tongue = 50 + 850 * sizes[name] / longest
        label = f"{share:.0f}%" if share >= 1 else "under 1%"
        said.append(f"{name} {label}")
        body += f'<g transform="translate(36 {y}) scale(.74)">{canister(0, 0, t, name, LANGUAGES[name], i, tongue)}</g>'
        x = 36 + .74 * (112 + tongue) + 24
        body += text(name, x, y + 58, 40, t["ink"], "serif") + text(label, x, y + 94, 23, t["pink"])
    return svg(1200, height, "Languages by share of the program code in my public repositories: " + ", ".join(said) + ".", body)


def kit(t):
    body, k = f'<rect width="1200" height="780" rx="10" fill="{t["frame"]}"/>', 0
    for row, (shelf, tools) in enumerate(SHELVES):
        y = 30 + row * 250
        body += text(shelf, 40, y + 14, 22, t["pink"])
        body += f'<rect x="30" y="{y+178}" width="1140" height="4" fill="{t["line"]}"/>'
        for col, (name, logo) in enumerate(tools):
            x = 34 + col * 191
            body += canister(x, y + 36, t, name, logo, k + row) + text(name, x + 78, y + 211, 23, t["ink"], track=-.02, anchor="middle")
            k += 1
    return svg(1200, 780, "Tools: " + "; ".join(f"{shelf}: {', '.join(a for a, _ in tools)}" for shelf, tools in SHELVES) + ".", body)


# ---------------------------------------------------------------- the garden and the links
def garden(t, guests):
    """The newest roses, six to a row. The film gets longer as more people leave one."""
    shown = guests[-MAX_ROSES:]
    rows = max(1, math.ceil(len(shown) / 6))
    height = 140 + 240 * rows
    body = film(1200, height, t, [("GUEST ROLL", 30, "start"), ("5", 1170, "end")])
    for i in range(rows * 6):
        x, base = 124 + i % 6 * 190, i // 6 * 240
        up, there = base + 170 + (i * 37) % 34, i < len(shown)
        c = t["stem"] if there else t["line"]
        body += f'<path d="M{x} {up}C{x-14} {up+40} {x+12} {up+60} {x} {base+268}" fill="none" stroke="{c}" stroke-width="5" stroke-linecap="round"/>'
        body += f'<path d="M{x+2} {up+62}c10-24 30-28 44-22c-6 18-22 28-44 22z" fill="{c}"/>'
        if there:
            seed = sum(map(ord, shown[i]))
            body += rose(x, up, 46, [1 + (seed * (k + 3)) % 11 for k in range(21)], t, f"g{i}")
            name = shown[i] if len(shown[i]) <= 14 else shown[i][:13] + "."
            body += text(name, x, base + 296, 17, t["ink"], anchor="middle")
        else:
            body += f'<path d="M{x} {up+6}c-20-10-18-34 0-48c18 14 20 38 0 48z" fill="{t["frame"]}" stroke="{t["soft"]}" stroke-width="2.5" stroke-dasharray="5 6"/>'
    names = ", ".join(shown) if shown else "nobody yet"
    return svg(1200, height, f"Roses left by visitors: {names}.", body)


def link(t, label, main):
    width = round(sum(GLYPHS["mono"][c][0] for c in label) * .022 + 60)
    fill, ink = (t["film"], t["edge"]) if main else (t["frame"], t["ink"])
    line = "" if main else f' stroke="{t["film"]}" stroke-width="2"'
    notch = "".join(f"M12 {y}h9v7h-9z" for y in (10, 25, 40))
    body = f'<path fill-rule="evenodd" d="M5 1H{width-5}a4 4 0 0 1 4 4V51a4 4 0 0 1-4 4H5a4 4 0 0 1-4-4V5a4 4 0 0 1 4-4z{notch}" fill="{fill}"{line}/>'
    return svg(width, 56, label, body + text(label, 38, 36, 22, ink))


# ---------------------------------------------------------------- the 3D rose
def stl(path):
    """The same spiral, folded upwards. GitHub opens .stl files in a 3D viewer."""
    tris, petals, a, b = [], 21, 6, 5
    for i in range(petals):
        f, turn = (i + 1) / petals, math.radians(i * GOLDEN)
        height, spread, lean = 26 + 10 * (1 - f), .75 + .25 * f, .12 + .85 * f ** 1.5
        def at(u, v, f=f, turn=turn, height=height, spread=spread, lean=lean):
            ang = turn + (u - .5) * 2 * spread * math.sqrt(max(.03, 1 - ((v - .5) / .53) ** 2))
            r = 1.5 + 3 * f + height * v * math.sin(lean * (.35 + .65 * v))
            curl = 5 * f * max(0, v - .75) ** 2 * 16
            return ((r + curl) * math.cos(ang), (r + curl) * math.sin(ang), height * v * math.cos(lean * (.35 + .65 * v)) - curl * .5 - 4 * abs(u - .5) ** 2 * v)
        for p in range(a):
            for q in range(b):
                c = [at(x / a, y / b) for x, y in ((p, q), (p+1, q), (p+1, q+1), (p, q+1))]
                for tri in ((c[0], c[1], c[2]), (c[0], c[2], c[3])):
                    tris += [tri, tri[::-1]]
    with open(path, "wb") as out:
        out.write(b"rose".ljust(80, b" ") + struct.pack("<I", len(tris)))
        for tri in tris:
            (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = tri
            u, v = (x2-x1, y2-y1, z2-z1), (x3-x1, y3-y1, z3-z1)
            nx, ny, nz = u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]
            size = math.sqrt(nx*nx + ny*ny + nz*nz) or 1
            out.write(struct.pack("<12fH", nx/size, ny/size, nz/size, *tri[0], *tri[1], *tri[2], 0))


# ---------------------------------------------------------------- data
PROFILE = """query($login:String!,$all:String!){
  user(login:$login){
    contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
    repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{name latestRelease{tagName url publishedAt}
      languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}
      defaultBranchRef{target{... on Commit{committedDate statusCheckRollup{state}}}}}}
  }
  merged:search(query:$all,type:ISSUE,first:1){issueCount}
}"""
MERGED = """query($recent:String!,$after:String){
  search(query:$recent,type:ISSUE,first:100,after:$after){pageInfo{hasNextPage endCursor} nodes{... on PullRequest{title url mergedAt repository{name}}}}
}"""


def ask(query, **variables):
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query, "variables": variables}).encode(),
                                 {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        answer = json.load(r)
    if answer.get("errors"):   # GitHub can send errors together with half the data
        raise ValueError(answer["errors"][0].get("message", "GraphQL error"))
    return answer["data"]


def fetch():
    """Public data only: private repositories are never asked for."""
    year_ago = (date.today() - timedelta(days=365)).isoformat()
    merged = f"author:{LOGIN} user:{LOGIN} is:pr is:merged is:public"
    data = ask(PROFILE, login=LOGIN, all=merged)
    pulls, page = [], {"hasNextPage": True, "endCursor": None}
    while page["hasNextPage"]:   # all of the past year, because search cannot sort by merge date
        found = ask(MERGED, recent=f"{merged} merged:>={year_ago}", after=page["endCursor"])["search"]
        pulls, page = pulls + found["nodes"], found["pageInfo"]
    calendar = data["user"]["contributionsCollection"]["contributionCalendar"]
    days = [[d["date"], d["contributionCount"]] for w in calendar["weeks"] for d in w["contributionDays"] if d["contributionCount"]]
    sizes, projects, fresh, wanted = {}, {}, [], {repo for _, repo, *_ in FRAMES}
    for repo in data["user"]["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            sizes[edge["node"]["name"]] = sizes.get(edge["node"]["name"], 0) + edge["size"]
        if repo["latestRelease"]:
            fresh.append([repo["latestRelease"]["publishedAt"], repo["name"], f"Released {repo['latestRelease']['tagName']}", repo["latestRelease"]["url"]])
        if repo["name"] in wanted:
            commit = repo["defaultBranchRef"]["target"]
            projects[repo["name"]] = {"pushed": commit["committedDate"][:10], "ci": (commit["statusCheckRollup"] or {}).get("state")}
    per_repo = {}
    for pr in sorted(pulls, key=lambda p: p["mergedAt"], reverse=True):
        name = pr["repository"]["name"]
        per_repo[name] = per_repo.get(name, 0) + 1
        if name != LOGIN and per_repo[name] <= 4:
            fresh.append([pr["mergedAt"], name, pr["title"], pr["url"]])
    fresh = [item for item in fresh if item[0] > year_ago]
    if not days or wanted - set(projects):
        raise ValueError("GitHub sent an incomplete answer")
    live = {"contributions": calendar["totalContributions"], "merged": data["merged"]["issueCount"], "languages": dict(sorted(sizes.items())),
            "projects": dict(sorted(projects.items())), "fresh": [[when[:10], *rest] for when, *rest in sorted(fresh, reverse=True)[:4]]}
    (ROOT / "data/days.json").write_text(json.dumps(days) + "\n")
    (ROOT / "data/github.json").write_text(json.dumps(live, indent=1) + "\n")


def plain(s):
    """A title as inert Markdown: no links, HTML, mentions or formatting."""
    s = " ".join(s.split())
    s = s if len(s) <= 90 else s[:89].rstrip() + "…"
    return "".join(f"&#{ord(c)};" if c in "\\`*_[]()<>|&#@~$!:" else c for c in s)


def readme(live):
    path = ROOT / "README.md"
    before, rest = path.read_text().split("<!-- fresh:start -->\n")
    after = rest.split("<!-- fresh:end -->")[1]
    rows = [f"- `{when}` **{repo}** [{plain(title)}]({url})" for when, repo, title, url in live["fresh"]]
    path.write_text(before + "<!-- fresh:start -->\n" + "\n".join(rows) + "\n<!-- fresh:end -->" + after)


def main():
    if "--fetch" in sys.argv:
        try:
            fetch()
        except (OSError, HTTPException, KeyError, TypeError, ValueError) as error:   # a new rose must not wait for this
            print(f"::warning::Could not refresh from GitHub, using the last saved data: {error!r}")
    days = json.loads((ROOT / "data/days.json").read_text())
    live = json.loads((ROOT / "data/github.json").read_text())
    guests = json.loads((ROOT / "data/garden.json").read_text())
    for name, t in THEMES.items():
        out = ROOT / "assets" / name
        out.mkdir(parents=True, exist_ok=True)
        (out / "hero.svg").write_text(hero(t, days))
        for i, (slug, repo, title, art, alt) in enumerate(FRAMES, 1):
            (out / f"{slug}.svg").write_text(frame(t, i, title, art, alt, live["projects"][repo]))
        (out / "camera.svg").write_text(camera(t, days, live))
        (out / "languages.svg").write_text(languages(t, live))
        (out / "kit.svg").write_text(kit(t))
        (out / "garden.svg").write_text(garden(t, guests))
        for slug, label, main_link in (("portfolio", "Portfolio & CV", True), ("linkedin", "LinkedIn", False), ("email", "Email", False), ("leave-a-rose", "Leave a rose", True)):
            (out / f"link-{slug}.svg").write_text(link(t, label, main_link))
    stl(ROOT / "assets/rose.stl")
    readme(live)


if __name__ == "__main__":
    main()
