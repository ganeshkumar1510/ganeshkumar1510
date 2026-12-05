#!/usr/bin/env python3
"""Render the Pixel Studio profile images into ./assets.

    python scripts/generate.py                                  # live, from the GitHub API
    python scripts/generate.py --data scripts/sample_data.json  # offline, from a saved snapshot

Live mode reads these environment variables (the workflow sets them):
    GITHUB_TOKEN   token for the GitHub API (Actions provides one automatically)
    PROFILE_USER   GitHub username to draw
    PROFILE_TZ     time zone for the clock and the sky, e.g. Asia/Kolkata
    PROFILE_CITY   optional city name; the window then shows its current weather
"""

import argparse
import datetime as dt
import glob
import json
from html import escape
import os
import re
import sys
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(__file__))
from pixelstudio import cards, github, room  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def streaks(calendar, today):
    """Current and best run of days with at least one contribution."""
    counts = {d["date"]: d["count"] for d in calendar}
    best = run = 0
    for d in sorted(counts):
        run = run + 1 if counts[d] > 0 else 0
        best = max(best, run)
    # today with no activity yet doesn't break the streak
    day = dt.date.fromisoformat(today)
    if counts.get(day.isoformat(), 0) == 0:
        day -= dt.timedelta(days=1)
    current = 0
    while counts.get(day.isoformat(), 0) > 0:
        current += 1
        day -= dt.timedelta(days=1)
    return current, best


def time_of_day(hour):
    if 5 <= hour < 7:
        return "dawn"
    if 7 <= hour < 17:
        return "day"
    if 17 <= hour < 19:
        return "dusk"
    return "night"


def enrich(data, now):
    """Derive the display fields every card needs from raw profile data."""
    d = dict(data)
    d.setdefault("today", now.date().isoformat())
    if d.get("calendar"):
        d["current_streak"], d["best_streak"] = streaks(d["calendar"], d["today"])
        d.setdefault("total_contributions", sum(x["count"] for x in d["calendar"][-365:]))
    d.setdefault("time_of_day", time_of_day(now.hour))
    d.setdefault("weather", "clear")
    d.update(hour=now.hour, minute=now.minute, month=now.strftime("%b"), day=now.day)
    tz = now.strftime("%Z")
    d.setdefault("updated_label", f"Updated {now.day} {now.strftime('%b %Y')}, {now.strftime('%I:%M %p').lstrip('0')} {tz}")
    if d.get("repos") and not d.get("now_line"):
        latest = max(d["repos"], key=lambda r: r.get("pushed_at", ""))
        d["now_line"] = f"Working on {latest['name']} right now."
    return d


def build(d):
    files = {
        "room.svg": room.render(d),
        "about.svg": cards.about(d),
        "stats.svg": cards.hud(d),
        "projects-header.svg": cards.header("> Projects"),
        "activity.svg": cards.activity(d),
    }
    for i, repo in enumerate(d.get("featured", [])[:6]):
        files[f"project-{i + 1}.svg"] = cards.project(repo)
    if d.get("links"):
        files["connect-header.svg"] = cards.header("> Connect")
        for i, link in enumerate(d["links"][:4]):
            files[f"connect-{i + 1}.svg"] = cards.link_button(link)
    return files


def _replace_block(text, name, inner):
    pattern = rf"<!-- {name}:START -->.*?<!-- {name}:END -->"
    block = f"<!-- {name}:START -->\n{inner}<!-- {name}:END -->"
    return re.sub(pattern, lambda _: block, text, flags=re.S)


def update_readme(path, featured, links):
    """Rewrite the project and connect links so they match the generated cards."""
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        text = f.read()
    new = text
    if featured:
        cards_html = "\n".join(
            f'  <a href="{escape(r["url"], quote=True)}"><img src="./assets/project-{i + 1}.svg" width="49%" alt="{escape(r["name"], quote=True)}" /></a>'
            for i, r in enumerate(featured[:6]))
        new = _replace_block(new, "PROJECTS", f'<p align="center">\n{cards_html}\n</p>\n')
    else:
        new = _replace_block(new, "PROJECTS", "")
    if links:
        buttons = "\n".join(
            f'  <a href="{escape(l["url"], quote=True)}"><img src="./assets/connect-{i + 1}.svg" width="49%" alt="{escape(l["label"], quote=True)}" /></a>'
            for i, l in enumerate(links[:4]))
        new = _replace_block(new, "CONNECT",
                             '<p align="center">\n  <img src="./assets/connect-header.svg" width="100%" alt="Connect" />\n</p>\n'
                             f'<p align="center">\n{buttons}\n</p>\n')
    else:
        new = _replace_block(new, "CONNECT", "")
    if new != text:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", help="render from a JSON snapshot instead of the GitHub API")
    ap.add_argument("--out", default=os.path.join(ROOT, "assets"))
    ap.add_argument("--tz", default=os.environ.get("PROFILE_TZ") or "Asia/Kolkata")
    ap.add_argument("--save", help="also write the fetched data to this JSON file")
    args = ap.parse_args()

    now = dt.datetime.now(ZoneInfo(args.tz))
    if args.data:
        with open(args.data, encoding="utf-8") as f:
            data = json.load(f)
    else:
        token = os.environ.get("GITHUB_TOKEN")
        login = os.environ.get("PROFILE_USER")
        if not token or not login:
            sys.exit("Set GITHUB_TOKEN and PROFILE_USER, or pass --data <snapshot.json>.")
        data = github.fetch(token, login, os.environ.get("PROFILE_CITY"))
        if args.save:
            with open(args.save, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=1)

    d = enrich(data, now)
    os.makedirs(args.out, exist_ok=True)
    files = build(d)
    for name, svg in files.items():
        with open(os.path.join(args.out, name), "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"wrote assets/{name}  ({len(svg) / 1024:.1f} KB)")
    # drop cards for projects that are no longer featured
    for old in glob.glob(os.path.join(args.out, "project-*.svg")) + glob.glob(os.path.join(args.out, "connect-*.svg")):
        if os.path.basename(old) not in files:
            os.remove(old)
            print(f"removed assets/{os.path.basename(old)}")
    update_readme(os.path.join(os.path.dirname(args.out), "README.md"), d.get("featured", []), d.get("links", []))


if __name__ == "__main__":
    main()
