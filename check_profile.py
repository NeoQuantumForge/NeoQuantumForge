"""Read-only check for the single-image public profile."""
import json
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent


def check(readme, settings, root=ROOT):
    # Parsing a single element also rejects appended Markdown or a second card.
    image = ElementTree.fromstring(readme)
    if (image.tag != "img" or len(image) or image.text
            or image.get("width") != "100%" or not image.get("alt", "").strip()
            or image.get("src") != "assets/profile.gif"):
        raise ValueError("Use one full-width image from assets/profile.gif with descriptive alt text.")
    banner = root / image.get("src")
    if banner.is_symlink() or not banner.is_file():
        raise ValueError("The profile GIF must be committed to this repository.")
    with banner.open("rb") as stream:
        if stream.read(6) not in (b"GIF87a", b"GIF89a"):
            raise ValueError("The profile image is missing a GIF header.")
        stream.seek(-1, 2)
        if stream.read(1) != b"\x3b":
            raise ValueError("The profile GIF is missing its trailer.")
    dashboard = settings.get("dashboard", {})
    if dashboard.get("pinned_repositories") or dashboard.get("featured_repositories"):
        raise ValueError("Keep repository selection on GitHub.")


if __name__ == "__main__":
    check((ROOT / "README.md").read_text(encoding="utf-8"),
          json.loads((ROOT / "profile.json").read_text(encoding="utf-8")))
