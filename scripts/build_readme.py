"""Build the optional hero SVG locally. The public README is maintained separately."""

from __future__ import annotations

from pathlib import Path

from config import Config
from utils import get_logger, xml_escape

log = get_logger("build_readme")

MONO = "'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, monospace"
SANS = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif"


def build_hero_svg(config: Config) -> str:
    width = config.layout.width
    height = 228
    name = xml_escape(config.identity.display_name)
    handle = xml_escape(f"@{config.github.username}")
    tagline = xml_escape(config.identity.tagline)
    location = xml_escape((config.identity.location or "Earth").upper())
    focus = xml_escape((config.identity.current_focus or "Systems & Security").upper())
    accent = config.theme.accent
    border = config.theme.border
    text_primary = config.theme.text_primary
    text_secondary = config.theme.text_secondary

    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{name} — {handle}">
  <defs>
    <pattern id="dotGrid" x="0" y="0" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="1.5" cy="1.5" r="1" fill="#27272a" opacity="0.65"/>
    </pattern>
    <radialGradient id="emeraldGlow" cx="86%" cy="22%" r="48%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.16"/>
      <stop offset="55%" stop-color="{accent}" stop-opacity="0.03"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0c0c0f"/>
      <stop offset="100%" stop-color="#09090b"/>
    </linearGradient>
    <linearGradient id="ruleGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.7"/>
      <stop offset="45%" stop-color="#27272a" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="#27272a" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <!-- Base card -->
  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="14" fill="url(#bgGrad)" stroke="{border}" stroke-width="1"/>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="13" fill="url(#dotGrid)"/>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="13" fill="url(#emeraldGlow)"/>

  <!-- Subtle corner ticks -->
  <path d="M18 30 V18 H30" fill="none" stroke="#3f3f46" stroke-width="1.2"/>
  <path d="M{width - 30} 18 H{width - 18} V30" fill="none" stroke="#3f3f46" stroke-width="1.2"/>

  <!-- Geometric layered emblem (right side) -->
  <g transform="translate({width - 135}, 100)" opacity="0.9">
    <polygon points="0,-54 47,-27 47,27 0,54 -47,27 -47,-27" fill="none" stroke="#27272a" stroke-width="1.2"/>
    <polygon points="0,-38 33,-19 33,19 0,38 -33,19 -33,-19" fill="none" stroke="{accent}" stroke-width="1.2" opacity="0.55"/>
    <polygon points="0,-22 19,-11 19,11 0,22 -19,11 -19,-11" fill="{accent}" fill-opacity="0.08" stroke="{accent}" stroke-width="1.4"/>
    <circle cx="0" cy="0" r="3.8" fill="{accent}">
      <animate attributeName="opacity" values="1;0.4;1" dur="3s" repeatCount="indefinite"/>
    </circle>
  </g>

  <!-- Status pill -->
  <g transform="translate(46, 40)">
    <rect x="0" y="0" width="218" height="24" rx="12" fill="#18181b" stroke="#27272a" stroke-width="1"/>
    <circle cx="14" cy="12" r="3.5" fill="{accent}">
      <animate attributeName="opacity" values="1;0.3;1" dur="2.2s" repeatCount="indefinite"/>
    </circle>
    <text x="26" y="15.5" fill="#d4d4d8" font-family="{MONO}" font-size="9.5" letter-spacing="1.1">ACTIVE &#x00B7; {location}</text>
  </g>

  <!-- Main name + handle -->
  <text x="46" y="114" fill="{text_primary}" font-family="{SANS}" font-size="44" font-weight="800" letter-spacing="-1.2">{name}</text>
  <text x="48" y="140" fill="{accent}" font-family="{MONO}" font-size="13.5" font-weight="500" letter-spacing="0.4">{handle}</text>

  <!-- Tagline -->
  <text x="48" y="166" fill="{text_secondary}" font-family="{SANS}" font-size="14.5" font-weight="400">{tagline}</text>

  <!-- Divider + bottom meta bar -->
  <line x1="46" y1="184" x2="{width - 46}" y2="184" stroke="url(#ruleGrad)" stroke-width="1"/>
  <text x="48" y="206" fill="#71717a" font-family="{MONO}" font-size="10" letter-spacing="1.2">FOCUS // <tspan fill="#d4d4d8">{focus}</tspan></text>
  <text x="{width - 46}" y="206" text-anchor="end" fill="#71717a" font-family="{MONO}" font-size="10" letter-spacing="1.2">STACK // <tspan fill="#d4d4d8">PYTHON &#x00B7; C++ &#x00B7; LINUX &#x00B7; DOCKER</tspan></text>
</svg>
'''


def run(config: Config) -> Path:
    hero_path = config.assets_dir / "hero.svg"
    hero_path.write_text(build_hero_svg(config), encoding="utf-8")
    log.info("Wrote %s", hero_path)
    return hero_path


if __name__ == "__main__":
    from config import load_config
    run(load_config())
