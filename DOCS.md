# Profile maintenance

The [profile GIF](assets/profile.gif) lives in this repository. The README uses a relative path so it loads independently of the [original source](https://github.com/poteto/poteto/blob/fb3a6a0cb9ed4043bd1486557fb8356a4fa138ce/nice.gif). The MIT license covers the code only. The GIF retains its original rights.

## What appears on the profile

- To change the banner, replace `assets/profile.gif` and update the alt text in `README.md`. Keep the self-closing image tag.
- Leave **Customize your pins** empty for GitHub’s automatic **Popular repositories** section. Selecting pins manually changes that section to **Pinned**.
- GitHub draws the contribution calendar and **Activity overview**. The private contributions setting is independent.
- Run `python3 check_profile.py` to check the layout. GitHub Actions runs this read-only check on profile edits. There is no scheduled writer, stored project list or profile token requirement.

## Optional local SVG previews

These older tools remain available for experiments. Their SVGs, cached responses and demo values never appear on the live profile. The local builder never rewrites the README.

```bash
python -m pip install -r requirements.txt
python main.py --no-cache
```

The local builder uses the settings in `profile.json`. Public REST results work without credentials. GitHub GraphQL queries for native pins and the calendar use the optional token environment variable. Avoid committing credentials or private output.

## Configuration for previews

| Section       | Controls |
|---------------|----------|
| `github`      | username, token env var |
| `identity`    | display name, role, tagline, location, focus |
| `photo`       | path to the source headshot |
| `social_links`| optional contact metadata |
| `theme`       | all colors + font family |
| `animation`   | boot/typing/reveal speeds (ms) |
| `dashboard`   | which widgets to show and how many languages to include |
| `ascii`       | charset, columns, contrast, gamma, brightness, reveal speed |
| `terminal`    | prompt string, typing speed, custom commands (supports `auto:pinned_repositories`, `auto:top_languages`, `auto:languages`) |
| `layout`      | panel widths/heights, mobile breakpoint |

## Architecture

```
main.py                    orchestrates the full pipeline
scripts/
  config.py                typed profile.json loader
  utils.py                 logging, JSON cache w/ TTL, retry decorator, formatters
  github.py                single GitHub REST+GraphQL client (all API calls live here)
  svg_engine.py             reusable SVG primitives + SMIL animation helpers
  ascii_engine.py           photo -> processed grayscale -> ASCII grid -> SVG
  dashboard_engine.py       GitHub data -> dashboard rows -> SVG
  terminal_engine.py        typing simulation -> SVG
  heatmap_engine.py         contribution calendar -> heatmap SVG + streak calc
  fetch_profile.py          \
  fetch_repositories.py      |  thin wrappers around github.py,
  fetch_activity.py          |  one responsibility each, per the
  fetch_contributions.py     |  project's "no duplicated GitHub logic
  fetch_languages.py        /   anywhere else" rule
  build_ascii.py            \
  build_dashboard.py         |  glue: fetch + engine -> write assets/*.svg
  build_terminal.py          |
  build_heatmap.py          /
  build_readme.py           optional hero.svg only
  demo_data.py              offline fallback data (no crash without a token/network)
assets/                     generated SVGs + your source photo live here
cache/                      JSON response cache (TTL-based, gitignored contents optional)
data/                       reserved for any additional generated data files
.github/workflows/
  update-profile.yml        read-only layout check
```

## Local tests

Run `python -m pip install pytest` and `python -m pytest tests` after installing the preview dependencies.

## License

See [LICENSE](LICENSE) for the project code.
