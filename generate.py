"""Generates the animated SVGs of the GitHub profile (standard library only)."""
import json
import math
import os
import random
import urllib.request
from datetime import date
from pathlib import Path

# ---------- Edit here ----------
NAME = "Rafaela Tiengo"
TAGLINE = "Remote Sensing · Geospatial news and tips"
CONTRIB_TITLE = "My contributions seen from space"
GREEN = "#00FF7F"
# -------------------------------

W, H = 1100, 480
SANS = "Inter,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,Menlo,Consolas,'DejaVu Sans Mono',monospace"
RAMP = [(110, 74, 48), (190, 145, 80), (226, 205, 110), (120, 190, 80), (0, 230, 115)]


def fetch(user, token):
    query = """query($u:String!){user(login:$u){
      repositories(ownerAffiliations:OWNER,privacy:PUBLIC){totalCount}
      contributionsCollection{contributionCalendar{weeks{
        contributionDays{contributionCount weekday}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"u": user}}).encode(),
        headers={"Authorization": f"Bearer {token}", "User-Agent": "profile-readme"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors") or not body.get("data", {}).get("user"):
        raise SystemExit(f"GitHub API error: {body}")
    u = body["data"]["user"]
    weeks = [
        [(d["weekday"], d["contributionCount"]) for d in w["contributionDays"]]
        for w in u["contributionsCollection"]["contributionCalendar"]["weeks"]
    ]
    return u["repositories"]["totalCount"], weeks


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def ndvi(v):
    v = max(0, min(1, v)) * 3.999
    i, k = int(v), v - int(v)
    return "#%02x%02x%02x" % tuple(round(a + (b - a) * k) for a, b in zip(RAMP[i], RAMP[i + 1]))


def text(s, y, size, fill, weight=700, font=SANS, x=550, anchor="middle"):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{esc(s)}</text>')


def satellite(beam_half, beam_end):
    p = [f'<path d="M0 24L{-beam_half} {beam_end}H{beam_half}Z" fill="url(#beam)"/>',
         '<rect x="-24" y="-2" width="48" height="4" fill="#8b949e"/>']
    for x in (22, 43, 64, -41, -62, -83):
        p.append(f'<rect x="{x}" y="-13" width="19" height="26" rx="2" fill="#1f4f8f" stroke="#7fb2ff"/>')
    p.append('<rect x="-14" y="-17" width="28" height="34" rx="4" fill="#d8dee6"/>'
             '<rect x="-9" y="-11" width="18" height="12" rx="2" fill="#5b6672"/>'
             f'<path d="M-8 21A8 8 0 0 0 8 21Z" fill="{GREEN}"/>')
    return "".join(p)


def wrap(title, defs, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">'
            f'<title>{esc(title)}</title><defs>'
            f'<clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>'
            f'<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1">'
            f'<stop stop-color="{GREEN}" stop-opacity=".6"/><stop offset="1" stop-color="{GREEN}" stop-opacity=".08"/>'
            f'</linearGradient>{defs}</defs><g clip-path="url(#card)">{body}</g>'
            f'<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="18" fill="none" stroke="#30363d" stroke-width="1.5"/>'
            '</svg>\n')


def header(repos):
    rnd = random.Random(7)
    stars = []
    for _ in range(130):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, 330), rnd.uniform(.3, 1.6)
        if 200 < x < 900 and 165 < y < 320:
            continue
        tw = (f'<animate attributeName="opacity" values="1;.25;1" dur="{rnd.uniform(2, 5):.1f}s" repeatCount="indefinite"/>'
              if rnd.random() < .35 else "")
        stars.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" opacity=".8">{tw}</circle>')
    dots = []
    for _ in range(380):
        a, r = -math.pi / 2 + rnd.uniform(-.75, .75), 886 - rnd.random() ** 1.5 * 150
        x, y = 550 + r * math.cos(a), 1240 + r * math.sin(a)
        if y > H or (230 < x < 870 and 418 < y < 462):
            continue
        dots.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(.6, 2.2):.1f}"/>')
    defs = (
        '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#03060c"/><stop offset="1" stop-color="#07131a"/></linearGradient>'
        '<filter id="glow" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="22"/></filter>'
        f'<g id="dots">{"".join(dots)}</g>'
        '<clipPath id="scan"><rect width="1190" height="480">'
        '<animate attributeName="width" values="0;0;1190" keyTimes="0;.0703;1" dur="3s" fill="freeze"/></rect></clipPath>')
    body = (
        f'<rect width="{W}" height="{H}" fill="url(#sky)"/><g fill="#fff">{"".join(stars)}</g>'
        f'<circle cx="550" cy="1240" r="890" fill="{GREEN}" opacity=".75" filter="url(#glow)"/>'
        '<circle cx="550" cy="1240" r="890" fill="#06202a" stroke="#4dffb0" stroke-width="2"/>'
        '<use href="#dots" fill="#ffd98a" opacity=".3"/>'
        f'<g clip-path="url(#scan)"><use href="#dots" fill="{GREEN}" opacity=".9"/>'
        + text(NAME, 252, 88, "#fff") + text(TAGLINE, 305, 26, GREEN, 500) + '</g>'
        '<g>' + text(f"ORBIT {date.today().year}  ·  REPOS {repos}  ·  STATUS: ONLINE", 446, 20, "#eafff4", font=MONO)
        + '<animate attributeName="opacity" values="0;0;1" keyTimes="0;.8;1" dur="3.6s" fill="freeze"/></g>'
        '<g transform="translate(1250 90)"><animateTransform attributeName="transform" type="translate" '
        'values="-90 90;1190 90;1190 90" keyTimes="0;.25;1" dur="12s" repeatCount="indefinite"/>'
        + satellite(75, 330) + '</g>')
    return wrap(f"{NAME} - {TAGLINE}", defs, body)


def contributions(weeks):
    counts = sorted(c for w in weeks for _, c in w if c)
    top = counts[int(len(counts) * .95)] if counts else 1
    pitch = 1060 / len(weeks)
    grey, color = [], []
    for i, week in enumerate(weeks):
        for day, n in week:
            pos = f'x="{20 + i * pitch:.1f}" y="{205 + day * 24}" width="{pitch - 3:.1f}" height="21" rx="3"'
            grey.append(f"<rect {pos}/>")
            color.append(f'<rect {pos} fill="{ndvi(.3 + .7 * math.sqrt(min(1, n / top)) if n else 0)}"/>')
    stops = "".join(f'<stop offset="{i * 25}%" stop-color="rgb{c}"/>' for i, c in enumerate(RAMP))
    defs = (
        '<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#0d1117"/><stop offset="1" stop-color="#0a1512"/></linearGradient>'
        f'<linearGradient id="ramp">{stops}</linearGradient>'
        '<clipPath id="scan"><rect width="1200" height="480">'
        '<animate attributeName="width" values="0;0;1200" keyTimes="0;.5385;1" dur="6s" fill="freeze"/></rect></clipPath>')
    body = (
        f'<rect width="{W}" height="{H}" fill="url(#bg)"/>' + text(CONTRIB_TITLE, 56, 32, "#fff")
        + f'<g fill="#1b222b">{"".join(grey)}</g><g clip-path="url(#scan)">{"".join(color)}</g>'
        + text("bare soil · fewer commits", 431, 18, "#c9d1d9", 500, x=436, anchor="end")
        + '<rect x="450" y="418" width="200" height="14" fill="url(#ramp)"/>'
        + text("dense vegetation · more commits", 431, 18, "#c9d1d9", 500, x=664, anchor="start")
        + '<g transform="translate(1250 125)"><animateTransform attributeName="transform" type="translate" '
        'values="-100 125;-100 125;1200 125;1200 125" keyTimes="0;.25;.5;1" dur="12s" repeatCount="indefinite"/>'
        + satellite(30, 250) + '</g>')
    return wrap(CONTRIB_TITLE, defs, body)


def main():
    repos, weeks = fetch(os.environ["GITHUB_REPOSITORY_OWNER"], os.environ["GITHUB_TOKEN"])
    out = Path("assets")
    out.mkdir(exist_ok=True)
    (out / "header.svg").write_text(header(repos), encoding="utf-8")
    (out / "contributions.svg").write_text(contributions(weeks), encoding="utf-8")


if __name__ == "__main__":
    main()
