"""The cards that sit under the studio banner."""

import datetime as dt

from .font import pixel_text, text_width
from .svg import C, MONO, SANS, esc, fmt_num, hsl_to_hex, identicon, lang_color, rect, svg_doc, truncate, wrap

POP = (
    ".pop{opacity:0;animation:pop .6s cubic-bezier(.2,.8,.2,1) forwards}"
    "@keyframes pop{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:translateY(0)}}"
    ".blink{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
)


def _card(w, h):
    return f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="{C["card"]}" stroke="{C["border"]}" stroke-width="1.5"/>'


def _heading(text, x, y, scale=2):
    tw = text_width(text, scale)
    cursor = rect(x + tw + scale * 2, y, scale * 4, scale * 7, C["green"], ' class="blink"')
    return pixel_text(text, x, y, scale, C["green"]) + cursor, tw + scale * 6


# ---------------------------------------------------------------- about ----
def about(d):
    W, H = 880, 230
    out = [_card(W, H)]
    head, hw = _heading("> ABOUT", 36, 30)
    out.append(head)
    if d.get("status"):
        status = truncate(d["status"], 42)
        pw = len(status) * 7.4 + 34
        px = 36 + hw + 18
        out.append(
            f'<rect x="{px}" y="27" width="{pw:.0f}" height="20" rx="10" fill="#0f2618" stroke="{C["green"]}" stroke-opacity=".5"/>'
            f'<circle cx="{px + 12}" cy="37" r="3.5" fill="{C["green"]}" class="blink"/>'
            f'<text x="{px + 22}" y="41" font-family="{MONO}" font-size="11.5" fill="{C["green_hi"]}">{esc(status)}</text>'
        )
    out.append(f'<text x="36" y="98" font-family="{SANS}" font-size="32" font-weight="800" fill="{C["text"]}">{esc(d.get("name") or d["login"])}</text>')

    bio = " ".join(x for x in [d.get("bio") or "", d.get("now_line") or ""] if x)
    lines = wrap(bio, 62, 3)
    for i, line in enumerate(lines):
        out.append(f'<text x="36" y="{132 + i * 23}" font-family="{SANS}" font-size="16" fill="{C["body"]}">{esc(line)}</text>')
    meta_y = 132 + len(lines) * 23 + 12
    meta = f'{fmt_num(d.get("followers", 0))} followers · {fmt_num(d.get("public_repos", 0))} repositories · ★ {fmt_num(d.get("stars", 0))} stars'
    out.append(f'<text x="36" y="{meta_y}" font-family="{MONO}" font-size="12.5" fill="{C["muted"]}">{esc(meta)}</text>')

    # pixel avatar in a double frame
    out.append(rect(712, 47, 136, 136, C["text"]) + rect(716, 51, 128, 128, C["card"]))
    out.append(f'<g shape-rendering="crispEdges">{_avatar(d, 720, 55, 120)}</g>')
    for i, (sx, sy, s) in enumerate([(700, 60, 6), (856, 150, 6), (842, 36, 4)]):
        out.append(
            f'<g class="blink" style="animation-duration:{1.6 + i * .5:.1f}s;animation-delay:-{i * .4:.1f}s">'
            f'{rect(sx, sy - s, s / 2, s * 2.5, C["green_hi"])}{rect(sx - s, sy, s * 2.5, s / 2, C["green_hi"])}</g>'
        )
    return svg_doc(W, H, "".join(out), f'About {d.get("name") or d["login"]}: {bio}', POP)


def _avatar(d, x, y, size):
    px = d.get("avatar_pixels")
    if px:
        n = int(len(px) ** 0.5)
        cell = size / n
        rows = []
        for i, color in enumerate(px):
            r, c = divmod(i, n)
            rows.append(rect(round(x + c * cell, 2), round(y + r * cell, 2), round(cell + 0.05, 2), round(cell + 0.05, 2), "#" + color))
        return "".join(rows)
    grid, hue = identicon(d["login"])
    cell = size / 5
    fg = hsl_to_hex(hue, .6, .6)
    out = [rect(x, y, size, size, "#0d1117")]
    for r in range(5):
        for c in range(5):
            if grid[r][c]:
                out.append(rect(x + c * cell, y + r * cell, cell, cell, fg))
    return "".join(out)


# ------------------------------------------------------------------ hud ----
def hud(d):
    W, H = 880, 84
    stats = [
        (fmt_num(d.get("commits", 0)), "COMMITS", C["green"]),
        (fmt_num(d.get("prs", 0)), "PULL REQS", C["purple"]),
        (fmt_num(d.get("stars", 0)), "STARS", C["yellow"]),
        (f'{d.get("best_streak", 0)}D', "BEST STREAK", C["orange"]),
    ]
    out = [_card(W, H)]
    for i, (num, label, col) in enumerate(stats):
        x = i * 220 + 28
        if i:
            out.append(f'<line x1="{i * 220}" y1="20" x2="{i * 220}" y2="64" stroke="{C["border"]}" stroke-dasharray="4 4"/>')
        out.append(
            f'<g class="pop" style="animation-delay:{i * .12:.2f}s">'
            f'{pixel_text(num, x, 16, 4, C["text"])}'
            f'{rect(x, 57, 8, 8, col)}'
            f'{pixel_text(label, x + 14, 55, 2, C["muted"])}</g>'
        )
    label = ", ".join(f"{l.title()} {n}" for n, l, _ in stats)
    return svg_doc(W, H, "".join(out), label, POP)


# --------------------------------------------------------------- header ----
def header(title):
    W, H = 880, 44
    text = title.upper()
    tw = text_width(text, 3)
    out = [pixel_text(text, 2, 11, 3, C["green"])]
    out.append(f'<line x1="{tw + 22}" y1="22" x2="{W - 2}" y2="22" stroke="{C["border"]}" stroke-width="2" stroke-dasharray="6 6"/>')
    return svg_doc(W, H, "".join(out), title, "")


# -------------------------------------------------------------- project ----
def project(repo):
    W, H = 430, 168
    out = [_card(W, H)]
    grid, hue = identicon(repo["name"])
    tile_bg = hsl_to_hex(hue, .35, .2)
    fg = hsl_to_hex(hue, .75, .62)
    hi = hsl_to_hex(hue, .85, .78)
    tile = [f'<rect x="16" y="36" width="96" height="96" rx="10" fill="{tile_bg}"/>']
    for r in range(5):
        for c in range(5):
            if grid[r][c]:
                cx, cy = 29 + c * 14, 49 + r * 14
                tile.append(rect(cx, cy, 14, 14, fg) + rect(cx, cy, 14, 3, hi))
    out.append(f'<g class="bob">{"".join(tile)}</g>')

    out.append(f'<text x="128" y="54" font-family="{MONO}" font-size="15" font-weight="700" fill="{C["text"]}">{esc(truncate(repo["name"], 30))}</text>')
    desc = repo.get("description") or "No description yet."
    for i, line in enumerate(wrap(desc, 40, 3)):
        out.append(f'<text x="128" y="{80 + i * 19}" font-family="{SANS}" font-size="13" fill="{C["muted"]}">{esc(line)}</text>')

    meta = f'★ {fmt_num(repo.get("stars", 0))}'
    if repo.get("forks"):
        meta += f'   ⑂ {fmt_num(repo["forks"])}'
    out.append(f'<text x="128" y="150" font-family="{MONO}" font-size="14" fill="{C["green"]}">{esc(meta)}</text>')
    lang = repo.get("language")
    if lang:
        tw = len(lang) * 7.3
        out.append(rect(W - 16 - tw - 16, 140, 10, 10, lang_color(lang), ' rx="2"'))
        out.append(f'<text x="{W - 16}" y="149" text-anchor="end" font-family="{MONO}" font-size="12" fill="{C["muted"]}">{esc(lang)}</text>')
    style = ".bob{animation:bob 3.2s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-3px)}}"
    return svg_doc(W, H, "".join(out), f'{repo["name"]}: {desc}', style)


# ------------------------------------------------------------- activity ----
LEVELS = ["#21262d", "#0e4429", "#006d32", "#26a641", "#39d353"]


def activity(d, weeks=30):
    W, H = 880, 264
    out = [_card(W, H)]
    head, _ = _heading("> ACTIVITY", 36, 30)
    out.append(head)

    days = d.get("calendar", [])  # [{date: 'YYYY-MM-DD', count, level}]
    by_date = {x["date"]: x for x in days}
    today = dt.date.fromisoformat(d.get("today") or (days[-1]["date"] if days else dt.date.today().isoformat()))
    # last column holds this week; GitHub weeks start on Sunday
    last_sunday = today - dt.timedelta(days=(today.weekday() + 1) % 7)
    start = last_sunday - dt.timedelta(weeks=weeks - 1)
    gx, gy, cell, gap = 36, 84, 12, 3
    pitch = cell + gap
    month_seen = None
    for w in range(weeks):
        col = []
        week_start = start + dt.timedelta(weeks=w)
        if week_start.month != month_seen and week_start.day <= 7 or w == 0:
            if w < weeks - 2:
                out.append(f'<text x="{gx + w * pitch}" y="{gy - 10}" font-family="{MONO}" font-size="10" fill="{C["muted"]}">{week_start.strftime("%b")}</text>')
            month_seen = week_start.month
        for r in range(7):
            day = week_start + dt.timedelta(days=r)
            if day > today:
                continue
            info = by_date.get(day.isoformat(), {})
            lvl = info.get("level", 0)
            col.append(rect(gx + w * pitch, gy + r * pitch, cell, cell, LEVELS[lvl], ' rx="2"'))
        out.append(f'<g class="pop" style="animation-delay:{w * .035:.3f}s">{"".join(col)}</g>')
    # outline today
    tw_ = (today - start).days // 7
    tr_ = (today.weekday() + 1) % 7
    out.append(f'<rect x="{gx + tw_ * pitch - 1.5}" y="{gy + tr_ * pitch - 1.5}" width="{cell + 3}" height="{cell + 3}" rx="3" fill="none" stroke="{C["green_hi"]}" stroke-width="1.5" class="blink"/>')
    # legend
    ly = gy + 7 * pitch + 14
    out.append(f'<text x="{gx}" y="{ly + 9}" font-family="{MONO}" font-size="10" fill="{C["muted"]}">Less</text>')
    for i, c in enumerate(LEVELS):
        out.append(rect(gx + 34 + i * 14, ly, 10, 10, c, ' rx="2"'))
    out.append(f'<text x="{gx + 34 + 5 * 14 + 4}" y="{ly + 9}" font-family="{MONO}" font-size="10" fill="{C["muted"]}">More</text>')

    sx = 590
    stats = [
        ("CURRENT STREAK", f'{d.get("current_streak", 0)} day' + ("" if d.get("current_streak") == 1 else "s")),
        ("BEST STREAK", f'{d.get("best_streak", 0)} day' + ("" if d.get("best_streak") == 1 else "s")),
        ("LAST 12 MONTHS", f'{fmt_num(d.get("total_contributions", 0))} contributions'),
    ]
    for i, (label, value) in enumerate(stats):
        y = 86 + i * 60
        out.append(
            f'<g class="pop" style="animation-delay:{.3 + i * .15:.2f}s">'
            f'<text x="{sx}" y="{y}" font-family="{MONO}" font-size="11" letter-spacing="1.6" fill="{C["muted"]}">{label}</text>'
            f'<text x="{sx}" y="{y + 28}" font-family="{SANS}" font-size="24" font-weight="800" fill="{C["text"]}">{esc(value)}</text></g>'
        )
    label = f'{d.get("current_streak", 0)}-day streak, best {d.get("best_streak", 0)} days, {d.get("total_contributions", 0)} contributions in the last year'
    return svg_doc(W, H, "".join(out), label, POP)


# -------------------------------------------------------------- connect ----
# Plain pixel icons (no brand logos): a briefcase for LinkedIn, a globe for
# your own site, a chain link for anything else.
ICONS = {
    "linkedin": [
        "....####....",
        "...#....#...",
        "############",
        "#bbbbbbbbbb#",
        "#bbbbbbbbbb#",
        "#####yy#####",
        "#bbbbyybbbb#",
        "#bbbbbbbbbb#",
        "#bbbbbbbbbb#",
        "############",
    ],
    "website": [
        "...#####...",
        ".##b.#.b##.",
        ".#b.#.#.b#.",
        "#bb.#.#.bb#",
        "###########",
        "#bb.#.#.bb#",
        "###########",
        "#bb.#.#.bb#",
        ".#b.#.#.b#.",
        ".##b.#.b##.",
        "...#####...",
    ],
    "link": [
        ".####.......",
        "#....#......",
        "#.....#####.",
        "#....#.#...#",
        ".####..#...#",
        "......#....#",
        ".......####.",
    ],
}


def link_button(link):
    from .svg import sprite

    W, H = 430, 76
    kind = link.get("kind", "")
    icon = ICONS["linkedin"] if kind == "linkedin" else ICONS["website"] if kind == "website" else ICONS["link"]
    unit = 4
    iw, ih = len(icon[0]) * unit, len(icon) * unit
    tile_x, tile_y, tile = 12, 10, 56
    pal = {"#": C["green_hi"], "b": "#14532d", "y": C["yellow"]}
    out = [
        _card(W, H),
        f'<rect x="{tile_x}" y="{tile_y}" width="{tile}" height="{tile}" rx="10" fill="#0f2618"/>',
        f'<g shape-rendering="crispEdges">{sprite(tile_x + (tile - iw) / 2, tile_y + (tile - ih) / 2, icon, pal, unit)}</g>',
        pixel_text(link["label"].upper(), 84, 17, 3, C["text"]),
    ]
    shown = link["url"].split("://", 1)[-1].rstrip("/").replace("www.", "", 1)
    out.append(f'<text x="84" y="60" font-family="{MONO}" font-size="12.5" fill="{C["muted"]}">{esc(truncate(shown, 40))}</text>')
    out.append(f'<g class="nudge">{pixel_text(">", W - 38, 28, 3, C["green"])}</g>')
    style = ".nudge{animation:nudge 1.6s ease-in-out infinite}@keyframes nudge{50%{transform:translateX(4px)}}"
    return svg_doc(W, H, "".join(out), f'{link["label"]}: {shown}', style)
