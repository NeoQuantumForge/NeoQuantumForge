"""Read-only check for the single-image public profile."""
import json
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent


def check(readme, settings):
    # Parsing a single element also rejects appended Markdown or a second card.
    image = ElementTree.fromstring(readme)
    if (image.tag != "img" or len(image) or image.text
            or image.get("width") != "100%" or not image.get("alt", "").strip()
            or not image.get("src", "").strip()):
        raise ValueError("Keep one full-width image with descriptive alt text.")
    dashboard = settings.get("dashboard", {})
    if dashboard.get("pinned_repositories") or dashboard.get("featured_repositories"):
        raise ValueError("Keep repository selection on GitHub.")


if __name__ == "__main__":
    check((ROOT / "README.md").read_text(encoding="utf-8"),
          json.loads((ROOT / "profile.json").read_text(encoding="utf-8")))
