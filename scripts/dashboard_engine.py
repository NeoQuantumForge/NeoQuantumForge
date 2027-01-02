"""
dashboard_engine.py
--------------------
Renders dashboard.svg: a minimal Obsidian Monochrome KPI telemetry strip
populated from live GitHub statistics (public repos, stars, followers,
top languages, latest repo, and sync timestamp).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional

from config import DashboardConfig, IdentityConfig, ThemeConfig
from github import Profile, Repository
from utils import format_count, get_logger, truncate, utc_now_iso, xml_escape

log = get_logger("dashboard_engine")

MONO = "'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, monospace"
SANS = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif"


@dataclass
class DashboardRow:
    label: str
    value: str


def _total_stars(repos: List[Repository]) -> int:
    return sum(r.stars for r in repos if not r.is_fork)


def _top_languages(repos: List[Repository], max_n: int) -> List[str]:
    totals: Dict[str, int] = {}
    for r in repos:
        if r.language and not r.is_fork:
            totals[r.language] = totals.get(r.language, 0) + 1
    ranked = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
    return [lang for lang, _ in ranked[:max_n]]


def _latest_repository(repos: List[Repository]) -> Optional[Repository]:
    non_forks = [r for r in repos if not r.is_fork and not r.archived]
    pool = non_forks or repos
    if not pool:
        return None
    return max(pool, key=lambda r: r.updated_at or "")


def build_dashboard_rows(profile: Profile, repos: List[Repository], pinned_names: List[str],
                          identity: IdentityConfig, dash_cfg: DashboardConfig) -> List[DashboardRow]:
    top_langs = _top_languages(repos, dash_cfg.max_top_languages)
    latest = _latest_repository(repos)
    available = {repo.name for repo in repos}
    pinned = [name for name in pinned_names if name in available]
    featured = pinned[:3]

    field_map = {
        "name": DashboardRow("name", profile.name or identity.display_name),
        "role": DashboardRow("role", identity.role),
        "followers": DashboardRow("followers", format_count(profile.followers)),
        "stars": DashboardRow("total stars", format_count(_total_stars(repos))),
        "public_repos": DashboardRow("public repos", format_count(profile.public_repos)),
        "pinned_projects": DashboardRow("pinned", ", ".join(pinned) if pinned else "\u2014"),
        "featured_projects": DashboardRow("featured", ", ".join(featured) if featured else "\u2014"),
        "top_languages": DashboardRow("top languages", ", ".join(top_langs) if top_langs else "\u2014"),
        "latest_repository": DashboardRow("latest repo", latest.name if latest else "\u2014"),
        "current_focus": DashboardRow("current focus", identity.current_focus or "\u2014"),
        "website": DashboardRow("website", identity.website or "\u2014"),
        "location": DashboardRow("location", profile.location or identity.location or "\u2014"),
        "last_updated": DashboardRow("last updated", utc_now_iso()),
    }

    rows: List[DashboardRow] = []
    for key in dash_cfg.widgets:
        if key in field_map:
            rows.append(field_map[key])
    return rows


def render_dashboard_svg(rows: List[DashboardRow], theme: ThemeConfig, width: int,
                          height: int, fade_duration_s: float = 0.5) -> str:
    row_map = {r.label: r.value for r in rows}
    public_repos = xml_escape(row_map.get("public repos", "0"))
    stars = xml_escape(row_map.get("total stars", "0"))
    followers = xml_escape(row_map.get("followers", "0"))
    top_langs = xml_escape(truncate(row_map.get("top languages", "\u2014"), 24))
    latest_repo = xml_escape(truncate(row_map.get("latest repo", "\u2014"), 22))
    synced = xml_escape(row_map.get("last updated", utc_now_iso()))

    col_w = width / 4.0
    x1, x2, x3 = col_w, col_w * 2, col_w * 3

    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="GitHub live telemetry">
  <defs>
    <linearGradient id="cardBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0f0f12"/>
      <stop offset="100%" stop-color="#09090b"/>
    </linearGradient>
  </defs>

  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="12" fill="url(#cardBg)" stroke="{theme.border}" stroke-width="1"/>

  <!-- Top bar -->
  <circle cx="26" cy="24" r="3.5" fill="{theme.accent}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.6s" repeatCount="indefinite"/>
  </circle>
  <text x="38" y="28" fill="{theme.text_secondary}" font-family="{MONO}" font-size="10.5" font-weight="600" letter-spacing="1.8">LIVE TELEMETRY</text>
  <text x="{width - 24}" y="28" text-anchor="end" fill="#71717a" font-family="{MONO}" font-size="10" letter-spacing="0.4">SYNCED {synced}</text>
  <line x1="20" y1="42" x2="{width - 20}" y2="42" stroke="#1f1f23" stroke-width="1"/>

  <!-- Vertical dividers -->
  <line x1="{x1:.1f}" y1="58" x2="{x1:.1f}" y2="122" stroke="#1f1f23" stroke-width="1"/>
  <line x1="{x2:.1f}" y1="58" x2="{x2:.1f}" y2="122" stroke="#1f1f23" stroke-width="1"/>
  <line x1="{x3:.1f}" y1="58" x2="{x3:.1f}" y2="122" stroke="#1f1f23" stroke-width="1"/>

  <!-- KPI 1: Public Repos -->
  <g>
    <text x="26" y="72" fill="#71717a" font-family="{MONO}" font-size="10" letter-spacing="1.2">REPOSITORIES</text>
    <text x="26" y="106" fill="{theme.text_primary}" font-family="{SANS}" font-size="28" font-weight="700" letter-spacing="-0.5">{public_repos}</text>
    <text x="26" y="123" fill="{theme.accent}" font-family="{MONO}" font-size="9.5">PUBLIC</text>
  </g>

  <!-- KPI 2: Stars -->
  <g>
    <text x="{x1 + 24:.1f}" y="72" fill="#71717a" font-family="{MONO}" font-size="10" letter-spacing="1.2">STARS EARNED</text>
    <text x="{x1 + 24:.1f}" y="106" fill="{theme.text_primary}" font-family="{SANS}" font-size="28" font-weight="700" letter-spacing="-0.5">{stars}</text>
    <text x="{x1 + 24:.1f}" y="123" fill="#71717a" font-family="{MONO}" font-size="9.5">NON-FORK</text>
  </g>

  <!-- KPI 3: Followers -->
  <g>
    <text x="{x2 + 24:.1f}" y="72" fill="#71717a" font-family="{MONO}" font-size="10" letter-spacing="1.2">FOLLOWERS</text>
    <text x="{x2 + 24:.1f}" y="106" fill="{theme.text_primary}" font-family="{SANS}" font-size="28" font-weight="700" letter-spacing="-0.5">{followers}</text>
    <text x="{x2 + 24:.1f}" y="123" fill="#71717a" font-family="{MONO}" font-size="9.5">NETWORK</text>
  </g>

  <!-- KPI 4: Languages & Latest -->
  <g>
    <text x="{x3 + 24:.1f}" y="72" fill="#71717a" font-family="{MONO}" font-size="10" letter-spacing="1.2">STACK &amp; LATEST</text>
    <text x="{x3 + 24:.1f}" y="96" fill="{theme.text_primary}" font-family="{MONO}" font-size="13" font-weight="600">{top_langs}</text>
    <text x="{x3 + 24:.1f}" y="118" fill="{theme.accent}" font-family="{MONO}" font-size="10.5">&#x21B3; {latest_repo}</text>
  </g>
</svg>
'''


def build_dashboard_svg(profile: Profile, repos: List[Repository], pinned_names: List[str],
                         identity: IdentityConfig, dash_cfg: DashboardConfig,
                         theme: ThemeConfig, width: int, height: int,
                         fade_duration_ms: int = 500) -> str:
    rows = build_dashboard_rows(profile, repos, pinned_names, identity, dash_cfg)
    svg = render_dashboard_svg(rows, theme, width, height, fade_duration_ms / 1000.0)
    log.info("Dashboard generated with %d rows", len(rows))
    return svg
