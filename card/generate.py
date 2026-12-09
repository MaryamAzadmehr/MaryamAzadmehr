#!/usr/bin/env python3
"""Draw the profile card: dark_mode.svg and light_mode.svg in the repo root.

    GH_TOKEN=$(gh auth token) python3 card/generate.py   # fetch GitHub stats, then draw
    python3 card/generate.py --offline                   # draw again from card/stats.json

Change the text in the "Card text" block below. Standard library only.
The daily workflow (.github/workflows/profile-card.yml) runs the first form.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
USER = os.environ.get("GH_USER", "MaryamAzadmehr")

# ── Card text ─────────────────────────────────────────────────────────────────
TITLE = "maryam@azadmehr"
SINCE = dt.date(2022, 7, 3)  # "Uptime" counts from the day the GitHub account was made

# (key, value). None draws an empty "." line. "{uptime}" becomes the time since SINCE.
ABOUT = [
    ("OS", "macOS, iOS, Android"),
    ("Uptime", "{uptime}"),
    ("Host", "Iran"),
    ("Kernel", "Full Stack & Mobile Developer"),
    ("Shell", "zsh, Oh My Zsh"),
    ("IDE", "VS Code, PyCharm, Android Studio"),
    ("Tools", "Git, Docker, Postman, Figma"),
    None,
    ("Languages.Programming", "Python, PHP, JavaScript, TypeScript"),
    ("Languages.Mobile", "Dart, Kotlin, Swift, Java"),
    ("Languages.Computer", "HTML, CSS, SQL, Bash, Markdown"),
    ("Languages.Real", "Persian, English"),
    None,
    ("Focus.Backend", "Laravel, Django, FastAPI, REST APIs"),
    ("Focus.Frontend", "React, Vue.js, Tailwind CSS"),
    ("Focus.Mobile", "Flutter, iPhone & Android Apps"),
    ("Focus.Database", "MySQL, PostgreSQL, Redis"),
    ("Focus.DevOps", "Linux, Docker, CI/CD"),
]

CONTACT = [
    ("Email", "meraz120678@gmail.com"),
    ("GitHub", "MaryamAzadmehr"),
    ("LinkedIn", "maryam-azadmhr"),
    ("X", "maryamazadmehr"),
]

# ── Layout ────────────────────────────────────────────────────────────────────
PAD = 30
FONT_SIZE = 16
LINE_HEIGHT = 20
ADVANCE = 0.6            # glyph width of the embedded font, in em
WIDTH_CHARS = 64         # characters per text line, the leading ". " included
HALF = 34                # width of the left half of a two-column stats line

ART_FONT_SIZE = 10
ART_LINE_HEIGHT = 10
GAP = 30                 # between the portrait and the text

THEMES = {
    "dark": {
        "bg": "#0d1117", "border": "#30363d", "text": "#e6edf3", "art": "#ff9ec4",
        "key": "#f778ba", "value": "#a5d6ff", "cc": "#484f58", "accent": "#d2a8ff",
    },
    "light": {
        "bg": "#fff8fb", "border": "#f3d1e2", "text": "#24292f", "art": "#bf3989",
        "key": "#bf3989", "value": "#0a3069", "cc": "#d6c2cc", "accent": "#8250df",
    },
}

# ── GitHub stats ──────────────────────────────────────────────────────────────
QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    following { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {
      totalCount
      nodes { stargazerCount }
    }
    contributionsCollection {
      contributionYears
      contributionCalendar { totalContributions }
    }
  }
}"""

YEAR_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar { totalContributions }
    }
  }
}"""


def graphql(token: str, query: str, **variables) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"Bearer {token}", "User-Agent": "profile-card"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read())
    if data.get("errors"):
        raise RuntimeError(data["errors"])
    return data["data"]["user"]


def fetch_stats(token: str) -> dict:
    user = graphql(token, QUERY, login=USER)
    repos = user["repositories"]
    years = user["contributionsCollection"]["contributionYears"]
    commits = contributions = 0
    for year in years:
        c = graphql(token, YEAR_QUERY, login=USER,
                    **{"from": f"{year}-01-01T00:00:00Z", "to": f"{year}-12-31T23:59:59Z"})
        c = c["contributionsCollection"]
        commits += c["totalCommitContributions"]
        contributions += c["contributionCalendar"]["totalContributions"]
    return {
        "repos": repos["totalCount"],
        "stars": sum(n["stargazerCount"] for n in repos["nodes"]),
        "followers": user["followers"]["totalCount"],
        "following": user["following"]["totalCount"],
        "commits": commits,
        "contributions": contributions,
        "this_year": user["contributionsCollection"]["contributionCalendar"]["totalContributions"],
    }


# ── Drawing ───────────────────────────────────────────────────────────────────
def uptime(since: dt.date, today: dt.date) -> str:
    years, months, days = today.year - since.year, today.month - since.month, today.day - since.day
    if days < 0:
        months -= 1
        days += (today.replace(day=1) - dt.timedelta(days=1)).day
    if months < 0:
        years -= 1
        months += 12
    unit = lambda n, w: f"{n} {w}{'' if n == 1 else 's'}"  # noqa: E731
    return ", ".join([unit(years, "year"), unit(months, "month"), unit(days, "day")])


Seg = tuple[str, "str | None"]  # (text, css class; None = plain text)


def kv(key: str, value, width: int, lead: bool = True) -> list[Seg]:
    """'. Key: ....... value', filled with dots to exactly `width` characters."""
    vals = [(value, "value")] if isinstance(value, str) else value
    used = (2 if lead else 0) + len(key) + 1 + sum(len(t) for t, _ in vals) + 2
    segs: list[Seg] = [(". ", "cc")] if lead else []
    return segs + [(key, "key"), (":", None), (" " + "." * max(width - used, 1) + " ", "cc")] + vals


def rule(label: str, width: int, prefix: str = "— ") -> list[Seg]:
    head = f"{prefix}{label} "
    return [(prefix, "accent"), (label + " ", None), ("—" * max(width - len(head), 0), None)]


def text_lines(stats: dict, today: dt.date) -> list[list[Seg]]:
    W = WIDTH_CHARS
    lines: list[list[Seg]] = [[(TITLE.split("@")[0], "accent"), ("@", None),
                               (TITLE.split("@")[1] + " ", "accent"),
                               ("—" * (W - len(TITLE) - 1), None)]]
    for item in ABOUT:
        if item is None:
            lines.append([(".", "cc")])
        else:
            lines.append(kv(item[0], item[1].replace("{uptime}", uptime(SINCE, today)), W))

    lines += [[], rule("Contact", W)] + [kv(k, v, W) for k, v in CONTACT]

    n = lambda x: f"{x:,}"  # noqa: E731
    right = W - HALF - 3
    lines += [[], rule("GitHub Stats", W)]
    lines.append(kv("Repos", n(stats["repos"]), HALF) + [(" | ", "cc")]
                 + kv("Stars", n(stats["stars"]), right, lead=False))
    lines.append(kv("Followers", n(stats["followers"]), HALF) + [(" | ", "cc")]
                 + kv("Following", n(stats["following"]), right, lead=False))
    lines.append(kv("Commits", n(stats["commits"]), HALF) + [(" | ", "cc")]
                 + kv("This year", n(stats["this_year"]), right, lead=False))
    lines.append(kv("Contributions", n(stats["contributions"]), W))
    return lines


def render(theme: str, stats: dict, today: dt.date, font_b64: str) -> str:
    c = THEMES[theme]
    art = (HERE / "art.txt").read_text(encoding="utf-8").splitlines()
    lines = text_lines(stats, today)

    art_cols = max(len(r) for r in art)
    art_w = art_cols * ART_FONT_SIZE * ADVANCE
    art_h = len(art) * ART_LINE_HEIGHT
    text_w = WIDTH_CHARS * FONT_SIZE * ADVANCE
    text_h = len(lines) * LINE_HEIGHT
    width = round(PAD + art_w + GAP + text_w + PAD)
    height = round(PAD + max(art_h, text_h) + PAD)
    text_x = PAD + art_w + GAP
    art_top = (height - art_h) / 2
    text_top = (height - text_h) / 2

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" xml:space="preserve" '
        f'font-family="CardMono, ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" '
        f'font-size="{FONT_SIZE}px">',
        f"<title>{escape(TITLE)} — GitHub profile card</title>",
        "<style>",
        f"@font-face{{font-family:CardMono;src:url(data:font/woff2;base64,{font_b64}) format('woff2');}}",
        "text,tspan{white-space:pre;font-variant-ligatures:none;font-feature-settings:'liga' 0,'calt' 0}",
        f".t{{fill:{c['text']}}}.key{{fill:{c['key']}}}.value{{fill:{c['value']}}}"
        f".cc{{fill:{c['cc']}}}.accent{{fill:{c['accent']}}}"
        f".art{{fill:{c['art']};font-size:{ART_FONT_SIZE}px}}",
        "</style>",
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="15" '
        f'fill="{c["bg"]}" stroke="{c["border"]}"/>',
    ]
    for i, row in enumerate(art):
        if row.strip():
            y = art_top + i * ART_LINE_HEIGHT + ART_FONT_SIZE * 0.8
            out.append(f'<text class="art" x="{PAD}" y="{y:.1f}">{escape(row)}</text>')
    for i, segs in enumerate(lines):
        if segs:
            y = text_top + i * LINE_HEIGHT + FONT_SIZE * 0.8
            spans = "".join(f'<tspan class="{cls}">{escape(t)}</tspan>' if cls else escape(t)
                            for t, cls in segs)
            out.append(f'<text class="t" x="{text_x:.1f}" y="{y:.1f}">{spans}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description="Draw the profile card SVGs.")
    ap.add_argument("--offline", action="store_true", help="skip the API; use card/stats.json")
    args = ap.parse_args()

    stats_file = HERE / "stats.json"
    if args.offline:
        stats = json.loads(stats_file.read_text())
    else:
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if not token:
            sys.exit("set GH_TOKEN (for example GH_TOKEN=$(gh auth token)) or pass --offline")
        try:
            stats = fetch_stats(token)
        except (urllib.error.URLError, RuntimeError) as err:
            if not stats_file.exists():
                raise
            print(f"stats fetch failed ({err}); using card/stats.json", file=sys.stderr)
            stats = json.loads(stats_file.read_text())
        stats_file.write_text(json.dumps(stats, indent=2) + "\n")

    today = dt.datetime.now(dt.timezone.utc).date()
    font_b64 = base64.b64encode((HERE / "font.woff2").read_bytes()).decode()
    for theme in THEMES:
        (ROOT / f"{theme}_mode.svg").write_text(render(theme, stats, today, font_b64), encoding="utf-8")
    print(json.dumps(stats))


if __name__ == "__main__":
    main()
