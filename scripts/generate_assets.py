#!/usr/bin/env python3
"""Generate light & dark design-system SVGs for agentic-liahos GitHub profile."""

from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

USERNAME = "agentic-liahos"
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

THEMES = {
    "light": {
        "bg": "#ffffff",
        "card": "#f8fafc",
        "card_alt": "#f1f5f9",
        "border": "#e2e8f0",
        "text": "#0f172a",
        "muted": "#475569",
        "subtle": "#64748b",
        "accent": "#2563eb",
        "accent_bg": "#eff6ff",
        "accent_border": "#bfdbfe",
        "green": "#16a34a",
        "green_bg": "#f0fdf4",
        "heat": ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
    },
    "dark": {
        "bg": "#0d1117",
        "card": "#161b22",
        "card_alt": "#1c2128",
        "border": "#30363d",
        "text": "#f0f6fc",
        "muted": "#8b949e",
        "subtle": "#6e7681",
        "accent": "#58a6ff",
        "accent_bg": "#1f2937",
        "accent_border": "#388bfd",
        "green": "#3fb950",
        "green_bg": "#132e21",
        "heat": ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"],
    },
}

FONT = "system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"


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

        # Compute streaks
        longest = 0
        running = 0
        for d in days:
            if d["contributionCount"] > 0:
                running += 1
                longest = max(longest, running)
            else:
                running = 0

        current = 0
        # Walk backwards from today (allow today to be 0 if day isn't over)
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


def gen_hero(theme_name: str, mobile: bool = False) -> str:
    t = THEMES[theme_name]
    if not mobile:
        w, h = 900, 190
        return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Sohail Sarwar — Agentic AI &amp; Automation Engineer">
  <rect width="{w}" height="{h}" rx="16" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="28" y="26" width="278" height="24" rx="12" fill="{t['green_bg']}" stroke="{t['green']}" stroke-width="1"/>
  <circle cx="42" cy="38" r="4" fill="{t['green']}"/>
  <text x="54" y="42" font-family="{MONO}" font-size="11" font-weight="600" fill="{t['green']}">AVAILABLE FOR AI &amp; AUTOMATION</text>

  <text x="28" y="92" font-family="{FONT}" font-size="34" font-weight="800" fill="{t['text']}" letter-spacing="-0.5">Sohail Sarwar</text>
  <text x="275" y="90" font-family="{MONO}" font-size="15" font-weight="600" fill="{t['accent']}">@agentic-liahos</text>

  <text x="28" y="124" font-family="{FONT}" font-size="16" font-weight="600" fill="{t['muted']}">Agentic AI &amp; LLM Integration Developer · AI Automation &amp; Data Engineering</text>
  <text x="28" y="152" font-family="{FONT}" font-size="14" fill="{t['subtle']}">I build rule-enforced Agentic AI systems, automated Excel/invoice pipelines, and full-stack AI MVPs.</text>
</svg>"""
    else:
        w, h = 420, 210
        return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Sohail Sarwar — Agentic AI &amp; Automation Engineer">
  <rect width="{w}" height="{h}" rx="14" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="20" y="20" width="256" height="22" rx="11" fill="{t['green_bg']}" stroke="{t['green']}" stroke-width="1"/>
  <circle cx="33" cy="31" r="3.5" fill="{t['green']}"/>
  <text x="44" y="35" font-family="{MONO}" font-size="10" font-weight="600" fill="{t['green']}">AVAILABLE FOR AI &amp; AUTOMATION</text>

  <text x="20" y="76" font-family="{FONT}" font-size="28" font-weight="800" fill="{t['text']}">Sohail Sarwar</text>
  <text x="20" y="98" font-family="{MONO}" font-size="13" font-weight="600" fill="{t['accent']}">@agentic-liahos · Lahore, Pakistan</text>

  <text x="20" y="130" font-family="{FONT}" font-size="13.5" font-weight="600" fill="{t['muted']}">Agentic AI &amp; LLM Integration Developer</text>
  <text x="20" y="154" font-family="{FONT}" font-size="12.5" fill="{t['subtle']}">Rule-enforced AI systems, automated pipelines,</text>
  <text x="20" y="172" font-family="{FONT}" font-size="12.5" fill="{t['subtle']}">and full-stack production MVPs.</text>
</svg>"""


def gen_badge(theme_name: str, label: str, accent: bool = False) -> str:
    t = THEMES[theme_name]
    w = max(130, len(label) * 9 + 36)
    h = 40
    bg = t["accent"] if accent else t["card"]
    fg = "#ffffff" if accent else t["text"]
    bd = t["accent"] if accent else t["border"]
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">
  <rect width="{w}" height="{h}" rx="10" fill="{bg}" stroke="{bd}" stroke-width="1.2"/>
  <text x="{w / 2}" y="25" text-anchor="middle" font-family="{FONT}" font-size="13.5" font-weight="600" fill="{fg}">{escape(label)}</text>
</svg>"""


def gen_label(theme_name: str, text: str) -> str:
    t = THEMES[theme_name]
    w, h = 900, 36
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(text)}">
  <text x="2" y="24" font-family="{MONO}" font-size="12" font-weight="700" letter-spacing="1.4" fill="{t['accent']}">{escape(text.upper())}</text>
  <line x1="0" y1="33" x2="{w}" y2="33" stroke="{t['border']}" stroke-width="1"/>
</svg>"""


def gen_app_card(theme_name: str, tag: str, title: str, line1: str, line2: str, footer: str) -> str:
    t = THEMES[theme_name]
    w, h = 440, 156
    tag_w = len(tag) * 7 + 22
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
  <rect width="{w}" height="{h}" rx="14" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="20" y="18" width="{tag_w}" height="22" rx="6" fill="{t['accent_bg']}" stroke="{t['accent_border']}" stroke-width="1"/>
  <text x="31" y="33" font-family="{MONO}" font-size="10.5" font-weight="600" fill="{t['accent']}">{escape(tag)}</text>

  <text x="20" y="66" font-family="{FONT}" font-size="20" font-weight="700" fill="{t['text']}">{escape(title)}</text>
  <text x="20" y="90" font-family="{FONT}" font-size="13" fill="{t['muted']}">{escape(line1)}</text>
  <text x="20" y="108" font-family="{FONT}" font-size="13" fill="{t['muted']}">{escape(line2)}</text>

  <text x="20" y="136" font-family="{MONO}" font-size="11.5" font-weight="600" fill="{t['subtle']}">{escape(footer)}</text>
  <text x="420" y="136" text-anchor="end" font-family="{FONT}" font-size="12" font-weight="600" fill="{t['accent']}">Live MVP ↗</text>
</svg>"""


def gen_stats(theme_name: str, stats: dict) -> str:
    t = THEMES[theme_name]
    w, h = 900, 92
    items = [
        ("CONTRIBUTIONS (1Y)", f"{stats['total_year']:,}"),
        ("CURRENT STREAK", f"{stats['current_streak']}d"),
        ("LONGEST STREAK", f"{stats['longest_streak']}d"),
        ("PUBLIC REPOS", f"{stats['public_repos']}"),
        ("LIVE MVPS", "5"),
    ]
    col_w = w / len(items)
    cells = []
    for i, (k, v) in enumerate(items):
        cx = i * col_w + col_w / 2
        cells.append(
            f'<text x="{cx}" y="34" text-anchor="middle" font-family="{MONO}" font-size="10.5" font-weight="600" fill="{t["subtle"]}">{k}</text>'
            f'<text x="{cx}" y="64" text-anchor="middle" font-family="{FONT}" font-size="22" font-weight="800" fill="{t["text"]}">{v}</text>'
        )
        if i > 0:
            lx = i * col_w
            cells.append(f'<line x1="{lx}" y1="20" x2="{lx}" y2="72" stroke="{t["border"]}" stroke-width="1"/>')

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub Stats">
  <rect width="{w}" height="{h}" rx="14" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.5"/>
  {''.join(cells)}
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
    w, h = 900, 148
    weeks = stats.get("weeks", [])[-26:]
    total_6m = sum(d["contributionCount"] for wk in weeks for d in wk["contributionDays"])

    rects = []
    if weeks:
        start_x = 24
        start_y = 42
        cell = 11
        gap = 4
        # Stretch across width nicely
        step_x = (w - 48) / max(len(weeks), 1)
        for wi, wk in enumerate(weeks):
            for di, day in enumerate(wk["contributionDays"]):
                idx = level_to_idx(day.get("contributionLevel", "NONE"))
                x = start_x + wi * step_x
                y = start_y + di * (cell + gap)
                rects.append(
                    f'<rect x="{x:.1f}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{t["heat"][idx]}"/>'
                )
    else:
        rects.append(
            f'<text x="24" y="88" font-family="{FONT}" font-size="13" fill="{t["subtle"]}">Contribution graph updates nightly via GitHub Actions.</text>'
        )

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="6-month contribution graph">
  <rect width="{w}" height="{h}" rx="14" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.5"/>
  <text x="24" y="26" font-family="{MONO}" font-size="11.5" font-weight="600" fill="{t['muted']}">LAST 6 MONTHS · {total_6m:,} CONTRIBUTIONS</text>
  {''.join(rects)}
</svg>"""


def main() -> None:
    stats = fetch_github_stats()
    apps = [
        (
            "sahara",
            "AGENTIC AI · FASTAPI + NEXT.JS",
            "Sahara",
            "Policy-gated agentic assistant with guardian-defined",
            "spending caps, allowlists, and immutable audit logs.",
            "ALLOW / NEEDS_APPROVAL / DENY",
        ),
        (
            "finsight",
            "AI AUDIT · GEMINI + STREAMLIT",
            "FinSight AI",
            "5-stage deterministic accounts-payable & PO auditor",
            "paired with grounded LLM discrepancy summaries.",
            "Vendor · PO · Price · Receipt · Dupes",
        ),
        (
            "biteops",
            "MOBILE AI · FLUTTER + SQLCIPHER",
            "BiteOps",
            "Local-first AI nutrition coach with 256-bit encryption,",
            "EXIF sanitization, and deterministic macro math.",
            "Flutter · Drift · Supabase · Gemini",
        ),
        (
            "metrocast",
            "DEEP LEARNING · PYTORCH GNN",
            "MetroCast (HGT-Traffic)",
            "Hybrid spatio-temporal graph transformer ranking #1",
            "of 6 models across 17,000+ METR-LA & PEMS-BAY windows.",
            "MS Thesis · Wilcoxon p < 0.05",
        ),
    ]

    for theme in ("light", "dark"):
        write_svg(f"hero-{theme}.svg", gen_hero(theme, mobile=False))
        write_svg(f"hero-phone-{theme}.svg", gen_hero(theme, mobile=True))
        write_svg(f"badge-portfolio-{theme}.svg", gen_badge(theme, "Live Portfolio & MVPs", accent=True))
        write_svg(f"badge-linkedin-{theme}.svg", gen_badge(theme, "LinkedIn"))
        write_svg(f"badge-github-{theme}.svg", gen_badge(theme, "GitHub Repos"))
        write_svg(f"label-mvps-{theme}.svg", gen_label(theme, "Flagship Live MVPs"))
        write_svg(f"label-repos-{theme}.svg", gen_label(theme, "Experience & Public Repositories"))
        write_svg(f"github-{theme}.svg", gen_stats(theme, stats))
        write_svg(f"graph-6m-{theme}.svg", gen_graph_6m(theme, stats))

        for slug, tag, title, l1, l2, footer in apps:
            write_svg(f"app-{slug}-{theme}.svg", gen_app_card(theme, tag, title, l1, l2, footer))

    print(f"Generated SVGs in {ASSETS}")


if __name__ == "__main__":
    main()
