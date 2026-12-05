# Pixel Studio: how the profile images update

The images in `assets/` are drawn by `generate.py` from live GitHub data.
The workflow in `.github/workflows/pixel-studio.yml` runs it four times a
day and commits whatever changed, so the profile keeps itself up to date.

| Image | Data it shows |
| --- | --- |
| `room.svg` | your name, latest commits (monitor), languages (books), time of day and weather (window), refresh time (clock and calendar) |
| `about.svg` | name, bio, status, avatar, followers, repo count, the repo you pushed to most recently |
| `stats.svg` | commits in the last year, pull requests, stars, best streak |
| `project-*.svg` | every repo you pin on your profile (up to 6), or your 4 most recently updated if nothing is pinned |
| `activity.svg` | contribution calendar for the last 30 weeks, current and best streak, 12-month total |
| `connect-*.svg` | the links on your GitHub profile: social accounts (LinkedIn first) and the Website field (shown as Portfolio) |

The profile repo itself is ignored everywhere, so the bot's own commits never show up.

## Common changes

- **Refresh now:** Actions tab > Pixel Studio > Run workflow.
- **Show real weather:** in the workflow file set `PROFILE_CITY: "Your City"`.
- **Change time zone:** set `PROFILE_TZ` (for example `Europe/London`).
- **Choose the projects:** pin repos on your GitHub profile; the cards and links follow.
- **Change the links:** edit Website or Social accounts on your GitHub profile; the Connect buttons follow.
- **Count private work:** turn on "Include private contributions on my profile" in GitHub settings.

## Run it on your own computer

```bash
pip install pillow
GITHUB_TOKEN=<token> PROFILE_USER=<username> python scripts/generate.py
```
