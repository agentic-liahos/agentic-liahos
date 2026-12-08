#!/usr/bin/env python3
"""Generate neo-brutalist light & dark design-system SVGs for agentic-liahos."""

from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

from fonts import FONT_CSS

USERNAME = "agentic-liahos"
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

THEMES = {
    "light": {
        "canvas": "#fbf6ee",
        "card": "#ffffff",
        "inner_card": "#f4efe6",
        "stroke": "#22201c",
        "shadow": "#22201c",
        "dots": "#66615a",
        "dots_op": "0.22",
        "text": "#22201c",
        "muted": "#66615a",
        "coral": "#ff5a36",
        "coral_text": "#22201c",
        "highlight": "#ffd3cf",
        "blue": "#cfe6ff",
        "amber": "#ffe1b8",
        "purple": "#e7defc",
        "pink": "#ffd3cf",
        "teal": "#cceee8",
        "green": "#dcfce7",
        "status_bg": "#4ade80",
        "status_fg": "#062b16",
        "thesis_bg": "#fbbf24",
        "thesis_fg": "#22201c",
        "heat": ["#ebe6dc", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
    },
    "dark": {
        "canvas": "#15172b",
        "card": "#1f2240",
        "inner_card": "#213056",
        "stroke": "#0a0b18",
        "shadow": "#0a0b18",
        "dots": "#cac9e1",
        "dots_op": "0.16",
        "text": "#f3f1ff",
        "muted": "#cac9e1",
        "coral": "#ff7a59",
        "coral_text": "#15172b",
        "highlight": "#7a2f3b",
        "blue": "#24477a",
        "amber": "#7a4b1c",
        "purple": "#4a3a80",
        "pink": "#7a2f3b",
        "teal": "#1b5560",
        "green": "#1f5a3a",
        "status_bg": "#4ade80",
        "status_fg": "#062b16",
        "thesis_bg": "#fbbf24",
        "thesis_fg": "#15172b",
        "heat": ["#1f2240", "#0e4429", "#006d32", "#26a641", "#39d353"],
    },
}

FONT = "ZF, system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO = "ZM, ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"


def get_token() -> str | None:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        return token.strip()
    try:
        out = subprocess.check_output(["gh", "auth", "token"], text=True, stderr=subprocess.DEVNULL)
        return out.strip()
    except Exception:
        return None


def fetch_github_stats() -> dict:
    token = get_token()
    fallback = {
        "total_year": 0,
        "current_streak": 0,
        "longest_streak": 0,
        "public_repos": 6,
        "weeks": [],
    }
    if not token:
        return fallback

    query = """
    query($login: String!) {
      user(login: $login) {
        repositories(privacy: PUBLIC) {
          totalCount
        }
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
              }
            }
          }
        }
      }
    }
    """
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "agentic-liahos-profile-gen",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        user = payload["data"]["user"]
        cal = user["contributionsCollection"]["contributionCalendar"]
        weeks = cal["weeks"]
        days = [d for w in weeks for d in w["contributionDays"]]

        longest = 0
        running = 0
        for d in days:
            if d["contributionCount"] > 0:
                running += 1
                longest = max(longest, running)
            else:
                running = 0

        current = 0
        for idx, d in enumerate(reversed(days)):
            if d["contributionCount"] > 0:
                current += 1
            elif idx == 0:
                continue
            else:
                break

        return {
            "total_year": cal["totalContributions"],
            "current_streak": current,
            "longest_streak": longest,
            "public_repos": user["repositories"]["totalCount"],
            "weeks": weeks,
        }
    except Exception as exc:
        print(f"Warning: GitHub GraphQL fetch failed ({exc}); using fallback stats.")
        return fallback


def write_svg(name: str, content: str) -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / name).write_text(content.strip() + "\n", encoding="utf-8")


def dot_canvas(t: dict, w: int, h: int, rx: int = 18) -> str:
    return (
        f'<defs><style>{FONT_CSS}</style><pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">'
        f'<circle cx="11" cy="11" r="1.3" fill="{t["dots"]}" opacity="{t["dots_op"]}"/>'
        f'</pattern></defs>'
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="{t["canvas"]}" stroke="{t["stroke"]}" stroke-width="2"/>'
        f'<rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="{rx - 1}" fill="url(#dots)"/>'
    )


def pill(x: float, y: float, text: str, fill: str, t: dict, font_size: int = 14) -> tuple[str, float]:
    w = len(text) * (font_size * 0.57) + 26
    h = 32
    svg = (
        f'<rect x="{x + 3}" y="{y + 3}" width="{w:.1f}" height="{h}" rx="9" fill="{t["shadow"]}"/>'
        f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" rx="9" fill="{fill}" stroke="{t["stroke"]}" stroke-width="2"/>'
        f'<text x="{x + w / 2:.1f}" y="{y + 21}" font-family="{FONT}" font-weight="600" font-size="{font_size}" fill="{t["text"]}" text-anchor="middle">{escape(text)}</text>'
    )
    return svg, w


def gen_hero(theme_name: str, mobile: bool = False) -> str:
    t = THEMES[theme_name]
    if not mobile:
        w, h = 880, 244
        pills_data = [
            ("Agentic AI", t["blue"]),
            ("Policy Gates", t["amber"]),
            ("Excel &amp; BI", t["purple"]),
            ("Full-Stack MVPs", t["pink"]),
        ]
        px = 172.0
        pills_svg = []
        for label, col in pills_data:
            s, pw = pill(px, 170.0, label, col, t)
            pills_svg.append(s)
            px += pw + 14

        return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Hi, I'm Sohail. Agentic AI &amp; Automation Engineer.">
  <title>Hi, I'm Sohail. Agentic AI &amp; Automation Engineer.</title>
  {dot_canvas(t, w, h)}
  <g transform="translate(40 42) scale(3.25)">
    <rect x="4" y="4" width="26" height="26" rx="6" fill="{t['coral']}"/>
    <rect x="1.5" y="1.5" width="26" height="26" rx="6" fill="{t['canvas']}" stroke="{t['stroke']}" stroke-width="2.5"/>
    <text x="14.5" y="20" font-family="{FONT}" font-weight="800" font-size="14" fill="{t['text']}" text-anchor="middle">AL</text>
  </g>
  <rect x="330" y="52" width="176" height="68" rx="12" fill="{t['highlight']}"/>
  <text x="172" y="104" font-family="{FONT}" font-weight="800" font-size="54" fill="{t['text']}" letter-spacing="-1">Hi, I'm Sohail</text>
  <text x="172" y="148" font-family="{FONT}" font-weight="500" font-size="18.5" fill="{t['muted']}">Building rule-enforced Agentic AI, automated pipelines &amp; live MVPs.</text>
  {''.join(pills_svg)}
  <g transform="rotate(4 776 56)">
    <rect x="698" y="38" width="156" height="44" rx="10" fill="{t['shadow']}"/>
    <rect x="694" y="34" width="156" height="44" rx="10" fill="{t['coral']}" stroke="{t['stroke']}" stroke-width="2"/>
    <text x="772" y="62" font-family="{FONT}" font-weight="700" font-size="16" fill="{t['coral_text']}" text-anchor="middle">agentic-liahos</text>
  </g>
</svg>"""
    else:
        w, h = 420, 260
        return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Hi, I'm Sohail. Agentic AI &amp; Automation Engineer.">
  {dot_canvas(t, w, h, rx=16)}
  <g transform="translate(22 22) scale(2.1)">
    <rect x="4" y="4" width="26" height="26" rx="6" fill="{t['coral']}"/>
    <rect x="1.5" y="1.5" width="26" height="26" rx="6" fill="{t['canvas']}" stroke="{t['stroke']}" stroke-width="2.5"/>
    <text x="14.5" y="20" font-family="{FONT}" font-weight="800" font-size="14" fill="{t['text']}" text-anchor="middle">AL</text>
  </g>
  <rect x="196" y="24" width="112" height="46" rx="10" fill="{t['highlight']}"/>
  <text x="98" y="60" font-family="{FONT}" font-weight="800" font-size="34" fill="{t['text']}">Hi, I'm Sohail</text>
  <text x="22" y="114" font-family="{FONT}" font-weight="500" font-size="15" fill="{t['muted']}">Rule-enforced Agentic AI, automated</text>
  <text x="22" y="135" font-family="{FONT}" font-weight="500" font-size="15" fill="{t['muted']}">pipelines &amp; full-stack live MVPs.</text>
  {pill(22, 158, "Agentic AI", t["blue"], t, 13)[0]}
  {pill(138, 158, "Policy Gates", t["amber"], t, 13)[0]}
  {pill(22, 202, "Excel & BI", t["purple"], t, 13)[0]}
  {pill(138, 202, "Full-Stack MVPs", t["pink"], t, 13)[0]}
</svg>"""


def gen_badge(theme_name: str, label: str, accent: bool = False) -> str:
    t = THEMES[theme_name]
    text_w = len(label) * 9.5 + 30
    w = int(text_w + 10)
    h = 46
    bg = t["coral"] if accent else t["card"]
    fg = t["coral_text"] if accent else t["text"]
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">
  <defs><style>{FONT_CSS}</style></defs>
  <rect x="4" y="7" width="{w - 10}" height="36" rx="10" fill="{t['shadow']}"/>
  <rect x="1" y="3" width="{w - 10}" height="36" rx="10" fill="{bg}" stroke="{t['stroke']}" stroke-width="2"/>
  <text x="{(w - 10) / 2 + 1:.1f}" y="27" font-family="{FONT}" font-weight="600" font-size="16" fill="{fg}" text-anchor="middle">{escape(label)}</text>
</svg>"""


def gen_label(theme_name: str, title: str, sub: str, badge_color: str) -> str:
    t = THEMES[theme_name]
    w, h = 880, 66
    tw = len(title) * 15 + 36
    sw = len(sub) * 8.5 + 28
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
  <defs><style>{FONT_CSS}</style></defs>
  <g transform="rotate(-1.2 100 33)">
    <rect x="16" y="14" width="{tw}" height="44" rx="12" fill="{t['shadow']}"/>
    <rect x="12" y="10" width="{tw}" height="44" rx="12" fill="{badge_color}" stroke="{t['stroke']}" stroke-width="2"/>
    <text x="30" y="40" font-family="{FONT}" font-weight="700" font-size="24" fill="{t['text']}" text-anchor="start">{escape(title)}</text>
  </g>
  <rect x="{tw + 36}" y="20" width="{sw}" height="30" rx="6" fill="{t['card']}" stroke="{t['stroke']}" stroke-width="1.5"/>
  <text x="{tw + 36 + sw / 2:.1f}" y="40" font-family="{MONO}" font-weight="500" font-size="13.5" fill="{t['text']}" text-anchor="middle">{escape(sub)}</text>
</svg>"""


def gen_stats(theme_name: str, stats: dict) -> str:
    t = THEMES[theme_name]
    w, h = 880, 236
    today_str = dt.datetime.now(dt.timezone.utc).strftime("%d %b %Y").lstrip("0")

    cards = [
        (-1.2, 32, t["blue"], f"{stats['total_year']:,}", "contributions in", "the last year",
         f'<rect x="148" y="12" width="22" height="22" rx="5" fill="{t["coral"]}" stroke="{t["stroke"]}" stroke-width="1.8"/><line x1="148" y1="19" x2="170" y2="19" stroke="{t["stroke"]}" stroke-width="1.8"/>'),
        (1.0, 240, t["green"], f"{stats['current_streak']}d", "current streak", "active coding",
         f'<path d="M159 10 C165 18 168 23 164 30 C161 34 155 34 153 30 C150 24 154 18 159 10Z" fill="{t["coral"]}" stroke="{t["stroke"]}" stroke-width="1.8"/>'),
        (-0.8, 448, t["purple"], f"{stats['longest_streak']}d", "longest streak", "all-time best",
         f'<polygon points="159,10 163,18 171,19 165,25 166,33 159,29 152,33 153,25 147,19 155,18" fill="{t["coral"]}" stroke="{t["stroke"]}" stroke-width="1.8"/>'),
        (1.2, 656, t["amber"], f"{stats['public_repos']} / 5", "public repos &amp;", "live MVPs shipped",
         f'<circle cx="159" cy="22" r="10" fill="{t["coral"]}" stroke="{t["stroke"]}" stroke-width="1.8"/><path d="M155 22 L158 25 L164 18" fill="none" stroke="{t["stroke"]}" stroke-width="2" stroke-linecap="round"/>'),
    ]

    cards_svg = []
    for rot, x, fill, val, l1, l2, icon in cards:
        cx = x + 95
        cy = 147
        cards_svg.append(
            f'<g transform="rotate({rot} {cx} {cy})">'
            f'<rect x="{x + 4}" y="82" width="190" height="134" rx="18" fill="{t["shadow"]}"/>'
            f'<rect x="{x}" y="78" width="190" height="134" rx="18" fill="{fill}" stroke="{t["stroke"]}" stroke-width="2"/>'
            f'<g transform="translate({x} 78)">{icon}</g>'
            f'<text x="{x + 18}" y="144" font-family="{FONT}" font-weight="800" font-size="36" fill="{t["text"]}">{val}</text>'
            f'<text x="{x + 18}" y="170" font-family="{MONO}" font-weight="500" font-size="13" fill="{t["text"]}">{l1}</text>'
            f'<text x="{x + 18}" y="188" font-family="{MONO}" font-weight="500" font-size="13" fill="{t["text"]}">{l2}</text>'
            f'</g>'
        )

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="On GitHub Stats">
  {dot_canvas(t, w, h)}
  <text x="32" y="52" font-family="{FONT}" font-weight="700" font-size="28" fill="{t['text']}">On GitHub</text>
  <text x="848" y="50" font-family="{MONO}" font-weight="400" font-size="13.5" fill="{t['muted']}" text-anchor="end">redrawn every night · {today_str}</text>
  {''.join(cards_svg)}
</svg>"""


def level_to_idx(level: str) -> int:
    return {
        "NONE": 0,
        "FIRST_QUARTILE": 1,
        "SECOND_QUARTILE": 2,
        "THIRD_QUARTILE": 3,
        "FOURTH_QUARTILE": 4,
    }.get(level, 0)


def gen_graph_6m(theme_name: str, stats: dict) -> str:
    t = THEMES[theme_name]
    w, h = 880, 176
    weeks = stats.get("weeks", [])[-26:]
    total_6m = sum(d["contributionCount"] for wk in weeks for d in wk["contributionDays"])

    rects = []
    if weeks:
        start_x = 30
        start_y = 58
        cell = 11.5
        step_x = (w - 60) / max(len(weeks), 1)
        for wi, wk in enumerate(weeks):
            for di, day in enumerate(wk["contributionDays"]):
                idx = level_to_idx(day.get("contributionLevel", "NONE"))
                x = start_x + wi * step_x
                y = start_y + di * 15
                rects.append(
                    f'<rect x="{x:.1f}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{t["heat"][idx]}" stroke="{t["stroke"]}" stroke-width="0.6" stroke-opacity="0.35"/>'
                )
    else:
        rects.append(
            f'<text x="30" y="108" font-family="{FONT}" font-size="14" fill="{t["muted"]}">Contribution graph updates nightly via GitHub Actions.</text>'
        )

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="6-month contribution graph">
  {dot_canvas(t, w, h)}
  <text x="30" y="38" font-family="{FONT}" font-weight="700" font-size="18" fill="{t['text']}">{total_6m:,} contributions in the last 6 months</text>
  <text x="850" y="38" font-family="{MONO}" font-weight="500" font-size="12.5" fill="{t['muted']}" text-anchor="end">26 weeks</text>
  {''.join(rects)}
</svg>"""


def gen_app_card(
    theme_name: str,
    title: str,
    status: str,
    is_thesis: bool,
    line1: str,
    line2: str,
    chips: list[tuple[str, str]],
    footer: str,
    icon_svg: str,
) -> str:
    t = THEMES[theme_name]
    w, h = 440, 276
    status_bg = t["thesis_bg"] if is_thesis else t["status_bg"]
    status_fg = t["thesis_fg"] if is_thesis else t["status_fg"]
    status_w = len(status) * 8 + 24

    cx = 36.0
    chips_svg = []
    for label, col_key in chips:
        cw = len(label) * 7.8 + 22
        chips_svg.append(
            f'<rect x="{cx}" y="186" width="{cw:.1f}" height="26" rx="6" fill="{t[col_key]}" stroke="{t["stroke"]}" stroke-width="1.5"/>'
            f'<text x="{cx + cw / 2:.1f}" y="203.5" font-family="{MONO}" font-weight="500" font-size="12" fill="{t["text"]}" text-anchor="middle">{escape(label)}</text>'
        )
        cx += cw + 8

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
  <defs><style>{FONT_CSS}</style></defs>
  <defs><style>{FONT_CSS}</style><pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="1.3" fill="{t['dots']}" opacity="{t['dots_op']}"/></pattern></defs>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18" fill="{t['canvas']}"/>
  <rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="17" fill="url(#dots)"/>
  <rect x="20" y="20" width="404" height="244" rx="18" fill="{t['shadow']}"/>
  <rect x="16" y="16" width="404" height="244" rx="18" fill="{t['inner_card']}" stroke="{t['stroke']}" stroke-width="2"/>

  <rect x="36" y="36" width="64" height="64" rx="14" fill="{t['card']}" stroke="{t['stroke']}" stroke-width="2"/>
  <g transform="translate(36 36)">{icon_svg}</g>

  <text x="114" y="64" font-family="{FONT}" font-weight="700" font-size="25" fill="{t['text']}">{escape(title)}</text>
  <rect x="114" y="75" width="{status_w}" height="23" rx="11.5" fill="{status_bg}" stroke="{t['stroke']}" stroke-width="1.5"/>
  <text x="{114 + status_w / 2:.1f}" y="91" font-family="{MONO}" font-weight="600" font-size="11.5" fill="{status_fg}" text-anchor="middle">{escape(status)}</text>

  <rect x="374" y="32" width="28" height="28" rx="8" fill="{t['shadow']}"/>
  <rect x="372" y="30" width="28" height="28" rx="8" fill="{t['coral']}" stroke="{t['stroke']}" stroke-width="2"/>
  <path d="M380.4 49.6 L391.6 38.4 M382.4 38.4 H391.6 V47.6" stroke="{t['coral_text']}" stroke-width="2.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>

  <text x="36" y="136" font-family="{FONT}" font-weight="500" font-size="16.5" fill="{t['text']}">{escape(line1)}</text>
  <text x="36" y="160" font-family="{FONT}" font-weight="500" font-size="16.5" fill="{t['text']}">{escape(line2)}</text>

  {''.join(chips_svg)}

  <text x="36" y="240" font-family="{MONO}" font-weight="400" font-size="13.5" fill="{t['muted']}">{escape(footer)}</text>
</svg>"""


def main() -> None:
    stats = fetch_github_stats()

    apps = [
        (
            "sahara",
            "Sahara",
            "live mvp",
            False,
            "Policy-gated agentic assistant with",
            "guardian caps & immutable audit logs.",
            [("FastAPI", "blue"), ("Next.js", "teal"), ("Policy Gate", "purple")],
            "ALLOW / NEEDS_APPROVAL / DENY",
            '<path d="M32 14 L46 20 V33 C46 42 39 48 32 51 C25 48 18 42 18 33 V20 Z" fill="#4ade80" stroke="#0a0b18" stroke-width="2"/><path d="M26 33 L30 37 L39 27" fill="none" stroke="#0a0b18" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>',
        ),
        (
            "finsight",
            "FinSight AI",
            "live mvp",
            False,
            "5-stage deterministic invoice & PO",
            "auditor with grounded LLM summaries.",
            [("Python", "blue"), ("Gemini API", "amber"), ("PyTest", "purple")],
            "Vendor · PO · Price · Receipt · Dupes",
            '<rect x="20" y="15" width="24" height="34" rx="4" fill="#cfe6ff" stroke="#0a0b18" stroke-width="2"/><line x1="25" y1="24" x2="39" y2="24" stroke="#0a0b18" stroke-width="2" stroke-linecap="round"/><line x1="25" y1="31" x2="39" y2="31" stroke="#0a0b18" stroke-width="2" stroke-linecap="round"/><path d="M25 39 L29 43 L38 35" fill="none" stroke="#16a34a" stroke-width="2.5" stroke-linecap="round"/>',
        ),
        (
            "biteops",
            "BiteOps",
            "live mvp",
            False,
            "Local-first AI nutrition coach with",
            "256-bit SQLCipher & EXIF sanitization.",
            [("Flutter", "blue"), ("SQLCipher", "teal"), ("Supabase", "purple")],
            "4P + 4C + 9F deterministic math",
            '<circle cx="32" cy="32" r="15" fill="#ff7a59" stroke="#0a0b18" stroke-width="2"/><path d="M32 22 V32 L39 36" fill="none" stroke="#0a0b18" stroke-width="2.5" stroke-linecap="round"/>',
        ),
        (
            "metrocast",
            "MetroCast",
            "ms thesis",
            True,
            "Hybrid spatio-temporal graph",
            "transformer ranking #1 of 6 models.",
            [("PyTorch", "amber"), ("GNN", "blue"), ("Attention", "purple")],
            "METR-LA & PEMS-BAY · Wilcoxon p < 0.05",
            '<line x1="20" y1="42" x2="32" y2="20" stroke="#0a0b18" stroke-width="2"/><line x1="44" y1="42" x2="32" y2="20" stroke="#0a0b18" stroke-width="2"/><line x1="20" y1="42" x2="44" y2="42" stroke="#0a0b18" stroke-width="2"/><circle cx="32" cy="20" r="5" fill="#fbbf24" stroke="#0a0b18" stroke-width="2"/><circle cx="20" cy="42" r="5" fill="#58a6ff" stroke="#0a0b18" stroke-width="2"/><circle cx="44" cy="42" r="5" fill="#4ade80" stroke="#0a0b18" stroke-width="2"/>',
        ),
    ]

    for theme in ("light", "dark"):
        write_svg(f"hero-{theme}.svg", gen_hero(theme, mobile=False))
        write_svg(f"hero-phone-{theme}.svg", gen_hero(theme, mobile=True))
        write_svg(f"badge-portfolio-{theme}.svg", gen_badge(theme, "agentic-liahos.netlify.app", accent=True))
        write_svg(f"badge-linkedin-{theme}.svg", gen_badge(theme, "LinkedIn"))
        write_svg(f"badge-github-{theme}.svg", gen_badge(theme, "Repositories"))
        write_svg(f"label-mvps-{theme}.svg", gen_label(theme, "What I ship", "5 live MVPs", THEMES[theme]["amber"]))
        write_svg(f"label-repos-{theme}.svg", gen_label(theme, "Background", "NETSOL · Allied Bank · MS DS", THEMES[theme]["purple"]))
        write_svg(f"github-{theme}.svg", gen_stats(theme, stats))
        write_svg(f"graph-6m-{theme}.svg", gen_graph_6m(theme, stats))

        for slug, title, status, is_thesis, l1, l2, chips, footer, icon in apps:
            write_svg(
                f"app-{slug}-{theme}.svg",
                gen_app_card(theme, title, status, is_thesis, l1, l2, chips, footer, icon),
            )

    print(f"Generated neo-brutalist SVGs in {ASSETS}")


if __name__ == "__main__":
    main()
