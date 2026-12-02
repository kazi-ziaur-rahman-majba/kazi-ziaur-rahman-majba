import datetime as dt
import html
import json
import os
import urllib.request

USERNAME = os.environ.get("GITHUB_USERNAME", "kazi-ziaur-rahman-majba")
API_URL = f"https://github-contributions-api.jogruber.de/v4/{USERNAME}?y=last"
OUTPUT_DIR = "assets"

WIDTH, HEIGHT = 1100, 295
GRID_X, GRID_Y = 40, 106
CELL_SIZE = 20
CELL_STEP_X, CELL_STEP_Y = 20, 22
PALETTES = {
    "dark": {
        "background": "#0d1117",
        "text": "#e6edf3",
        "muted": "#8b949e",
        "rule": "#30363d",
        "accent": "#238636",
        "badge_text": "#ffffff",
        "cells": ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"],
        "cell_text": ["#c9d1d9", "#e6edf3", "#ffffff", "#0d1117", "#0d1117"],
    },
    "light": {
        "background": "#ffffff",
        "text": "#1f2328",
        "muted": "#59636e",
        "rule": "#d1d9e0",
        "accent": "#1f883d",
        "badge_text": "#ffffff",
        "cells": ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
        "cell_text": ["#59636e", "#1f2328", "#1f2328", "#ffffff", "#ffffff"],
    },
}


def fetch_contributions():
    request = urllib.request.Request(
        API_URL, headers={"User-Agent": "github-profile-contribution-calendar"}
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))

    raw_contributions = payload.get("contributions")
    if not isinstance(raw_contributions, list) or not raw_contributions:
        raise ValueError("Contribution API returned no contribution days.")

    contributions = {}
    for item in raw_contributions:
        date = dt.date.fromisoformat(item["date"])
        count = item["count"]
        level = item["level"]
        if not isinstance(count, int) or count < 0:
            raise ValueError(f"Invalid contribution count for {date}.")
        if not isinstance(level, int) or not 0 <= level < len(PALETTES["dark"]["cells"]):
            raise ValueError(f"Invalid contribution level for {date}.")
        contributions[date] = (count, level)

    return contributions


def build_svg(contributions, theme):
    colors = PALETTES[theme]
    end_date = max(contributions)
    start_date = end_date - dt.timedelta(days=364)
    grid_start = start_date - dt.timedelta(days=(start_date.weekday() + 1) % 7)
    week_count = ((end_date - grid_start).days // 7) + 1
    total = sum(
        count
        for date, (count, _) in contributions.items()
        if start_date <= date <= end_date
    )
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}" role="img" '
        f'aria-label="{html.escape(f"GitHub contributions for {USERNAME}")}">',
        "<style>text{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}"
        ".title{font-family:Arial,Helvetica,sans-serif;font-weight:700}"
        "</style>",
        f'<rect width="{WIDTH}" height="{HEIGHT}" rx="8" fill="{colors["background"]}"/>',
        f'<text class="title" x="24" y="34" font-size="21" fill="{colors["text"]}">'
        "GitHub Activity</text>",
        f'<line x1="24" y1="48" x2="{WIDTH - 24}" y2="48" stroke="{colors["rule"]}"/>',
        f'<line x1="110" y1="66" x2="{WIDTH - 110}" y2="66" stroke="{colors["accent"]}"/>',
        f'<text x="44" y="88" font-size="11" fill="{colors["accent"]}">'
        "Contributions</text>",
        f'<rect x="{WIDTH - 210}" y="18" width="186" height="26" rx="13" '
        f'fill="{colors["accent"]}"/>',
        f'<text x="{WIDTH - 117}" y="35.5" text-anchor="middle" font-size="11" '
        f'font-weight="700" fill="{colors["badge_text"]}">'
        f"{total:,} contributions</text>",
    ]

    month_labels = []
    previous_label_x = -100
    for offset in range((end_date - start_date).days + 1):
        date = start_date + dt.timedelta(days=offset)
        if date.day == 1 or date == start_date:
            week = (date - grid_start).days // 7
            x = GRID_X + week * CELL_STEP_X
            if x - previous_label_x >= 28:
                month_labels.append(
                    f'<text x="{x}" y="101" font-size="9" fill="{colors["muted"]}">'
                    f"{date.strftime('%b')}</text>"
                )
                previous_label_x = x
    parts.extend(month_labels)

    for day_name, weekday in (
        ("Sun", 0),
        ("Mon", 1),
        ("Tue", 2),
        ("Wed", 3),
        ("Thu", 4),
        ("Fri", 5),
        ("Sat", 6),
    ):
        y = GRID_Y + weekday * CELL_STEP_Y + 14
        parts.append(
            f'<text x="8" y="{y}" font-size="9" fill="{colors["muted"]}">'
            f"{day_name}</text>"
        )

    for week in range(week_count):
        for weekday in range(7):
            date = grid_start + dt.timedelta(days=week * 7 + weekday)
            if not start_date <= date <= end_date:
                continue
            count, level = contributions.get(date, (0, 0))
            x = GRID_X + week * CELL_STEP_X
            y = GRID_Y + weekday * CELL_STEP_Y
            label = f"{date.strftime('%b')} {date.day}: {count} contributions"
            parts.append(
                f'<g><title>{html.escape(label)}</title>'
                f'<rect x="{x}" y="{y}" width="{CELL_SIZE}" height="{CELL_SIZE}" '
                f'rx="2" fill="{colors["cells"][level]}" '
                f'stroke="{colors["background"]}" stroke-width="1"/>'
                f'<text x="{x + CELL_SIZE / 2:g}" y="{y + 14:g}" text-anchor="middle" '
                f'font-size="9" font-weight="700" fill="{colors["cell_text"][level]}">'
                f"{count}</text></g>"
            )

    legend_y = 271
    parts.append(f'<text x="24" y="{legend_y + 10}" font-size="9" fill="{colors["muted"]}">Less</text>')
    legend_x = 55
    for level, color in enumerate(colors["cells"]):
        x = legend_x + level * 17
        parts.append(
            f'<rect x="{x}" y="{legend_y}" width="13" height="13" rx="2" fill="{color}"/>'
        )
    parts.extend(
        [
            f'<text x="{legend_x + 5 * 17 + 3}" y="{legend_y + 9}" '
            f'font-size="9" fill="{colors["muted"]}">More</text>',
            "</svg>",
        ]
    )
    return "\n".join(parts)


def main():
    contributions = fetch_contributions()
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    for theme in PALETTES:
        output_path = os.path.join(OUTPUT_DIR, f"contribution-calendar-v2-{theme}.svg")
        with open(output_path, "w", encoding="utf-8") as output:
            output.write(build_svg(contributions, theme))
        print(f"Generated {output_path}")


if __name__ == "__main__":
    main()
