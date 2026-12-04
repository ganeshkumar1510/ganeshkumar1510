"""The pixel-art studio banner.

The scene is drawn on a 220 x 112 grid and scaled 4x, so every "pixel" is a
4 x 4 block. What changes with your data:

* the neon sign shows your name
* the monitor scrolls your latest commits, grouped by repository
* the shelf holds one book per language you write (GitHub linguist colours)
* the window follows the time of day and the weather where you are
* the wall clock and calendar show when the image was last refreshed
"""

from .font import pixel_text, text_width
from .svg import MONO, SANS, esc, lang_color, lang_short, rect, sprite, svg_doc, truncate

W, H, S = 220, 112, 4  # grid size and scale

SKIES = {
    "day":   ["#4aa8f0", "#62b6f5", "#7fc6f8", "#a2d8fb"],
    "dawn":  ["#4b4f9a", "#9a6aa8", "#f08f7a", "#ffc58a"],
    "dusk":  ["#2f2f6e", "#6e4686", "#d8706a", "#f4a96a"],
    "night": ["#070b24", "#0c1333", "#121a42", "#18224e"],
    "grey_day":   ["#6f7d90", "#7f8c9e", "#909cad", "#a3adbb"],
    "grey_night": ["#141a2a", "#1a2133", "#20283c", "#273046"],
}

PANES = [(16, 14, 18, 15), (36, 14, 18, 15), (16, 31, 18, 15), (36, 31, 18, 15)]

CLOUD = ["..####....", ".######.##", "##########", ".########."]
LEAF_R = ["..lll.", ".lgggg", "lggGgg", ".gGGg."]
LEAF_L = [r[::-1] for r in LEAF_R]
LEAF_UP = ["..l..", ".lgg.", ".ggg.", "lgGgg", ".gGg.", "..s.."]
DUCK = ["..yy...", ".yyky..", ".yyyyoo", "yyyyy..", "yyyyyy.", ".yyyy.."]
MUG = ["mmmmm..", "mmmmmhh", "mbbbm.h", "mmmmmhh", "mmmmm..", ".mmm..."]
CAT = [
    ".o...o..............",
    ".oo.oo..............",
    "ooooooo.ooooooooo...",
    "okkokkoooooodooodoo.",
    "ooopoooooooodooodooo",
    ".owwwooooooooooooooo",
    "..ooowwwwwoooooooooo",
    "...ooooooooooooooooo",
    "....ooooooooooooooo.",
]
CAT_TAIL = ["oo..", ".oo.", "..od", "..dd"]
ZED = ["####", "..#.", ".#..", "####"]

STYLE = (
    ".cloud{animation:drift linear infinite}"
    "@keyframes drift{from{transform:translateX(-14px)}to{transform:translateX(44px)}}"
    ".rain{animation:rain .9s linear infinite}@keyframes rain{to{transform:translateY(32px)}}"
    ".snow{animation:snow 5s linear infinite}@keyframes snow{to{transform:translate(3px,32px)}}"
    ".tw{animation:tw 2.6s ease-in-out infinite}@keyframes tw{50%{opacity:.15}}"
    ".flash{opacity:0;animation:flash 7s linear infinite}"
    "@keyframes flash{0%,90%,94%,100%{opacity:0}91%,93%{opacity:.75}}"
    ".neon{animation:neon 4s steps(1) infinite}"
    "@keyframes neon{0%,100%{opacity:.9}62%{opacity:.35}64%{opacity:.9}66%{opacity:.5}68%{opacity:.9}}"
    ".lamp{animation:lamp 5s ease-in-out infinite}@keyframes lamp{50%{opacity:.75}}"
    ".led{animation:led 1.4s steps(1) infinite}@keyframes led{50%{opacity:.2}}"
    ".cursor{animation:led 1s steps(1) infinite}"
    ".steam{animation:steam 2.6s ease-out infinite}"
    "@keyframes steam{from{transform:translateY(0);opacity:.7}to{transform:translateY(-6px);opacity:0}}"
    ".sway{transform-origin:25px 74px;animation:sway 5s ease-in-out infinite}"
    "@keyframes sway{50%{transform:rotate(2.5deg)}}"
    ".breathe{transform-origin:186px 97px;animation:br 3.6s ease-in-out infinite}"
    "@keyframes br{50%{transform:scaleY(1.05)}}"
    ".tail{transform-origin:186px 92px;animation:tail 3s ease-in-out infinite}"
    "@keyframes tail{50%{transform:rotate(-12deg)}}"
    ".zzz{opacity:0;animation:zzz 3.2s ease-out infinite}"
    "@keyframes zzz{from{transform:translate(0,0);opacity:0}25%{opacity:1}to{transform:translate(5px,-9px);opacity:0}}"
    ".sec{transform-origin:190.5px 20.5px;animation:sec 60s steps(60) infinite}"
    "@keyframes sec{to{transform:rotate(360deg)}}"
)


def disk(cx, cy, r, fill):
    out = []
    for dy in range(-r, r + 1):
        hw = int((r * r - dy * dy) ** 0.5 + 0.35)
        out.append(rect(cx - hw, cy + dy, 2 * hw + 1, 1, fill))
    return "".join(out)


def _sky(time_of_day, weather, uid):
    """Everything that is seen through the glass."""
    overcast = weather in ("cloudy", "rain", "snow", "storm")
    night = time_of_day == "night"
    if overcast:
        bands = SKIES["grey_night" if night else "grey_day"]
    else:
        bands = SKIES[time_of_day]
    out = [rect(16, 14 + i * 8, 38, 8, c) for i, c in enumerate(bands)]

    # sun / moon / stars
    if not overcast:
        if time_of_day == "day":
            out.append(f'<g opacity=".35">{disk(45, 21, 6, "#fff3b0")}</g>')
            out.append(disk(45, 21, 4, "#ffd84d"))
        elif time_of_day in ("dawn", "dusk"):
            out.append(f'<g opacity=".4">{disk(26, 40, 7, "#ffd0a0")}</g>')
            out.append(disk(26, 40, 5, "#ff9e4a"))
        else:
            out.append(disk(45, 21, 4, "#f3efcf"))
            out.append(disk(47, 20, 3, bands[0]))  # bite out a crescent
            for i, (sx, sy) in enumerate([(20, 17), (27, 22), (31, 16), (39, 26), (50, 30), (23, 27), (35, 19)]):
                out.append(f'<rect class="tw" x="{sx}" y="{sy}" width="1" height="1" fill="#ffffff" style="animation-delay:-{i * 0.7:.1f}s"/>')

    # far-away rooftops
    roof = {"day": "#6b8fb5", "dawn": "#5a4a7a", "dusk": "#3a2f5c", "night": "#0b1028"}[time_of_day]
    if overcast:
        roof = "#151b2c" if night else "#5d6b80"
    skyline = [(16, 40, 6), (22, 37, 5), (27, 41, 7), (34, 36, 4), (38, 39, 6), (44, 42, 4), (48, 38, 6)]
    for bx, by, bw in skyline:
        out.append(rect(bx, by, bw, 46 - by, roof))
    if night or time_of_day == "dusk":
        for wx, wy in [(17, 42), (23, 39), (24, 42), (29, 43), (35, 38), (39, 41), (41, 44), (49, 40), (51, 43)]:
            out.append(rect(wx, wy, 1, 1, "#ffd76a"))

    # clouds
    if weather != "clear" or time_of_day == "day":
        n = 3 if overcast else 2
        cpal = {"#": "#7d8796" if night else ("#e9eef5" if not overcast else "#c5ccd6")}
        for i in range(n):
            dur = 26 + i * 9
            cy = 16 + i * 5
            out.append(
                f'<g class="cloud" style="animation-duration:{dur}s;animation-delay:-{i * 9 + 4}s">'
                f"{sprite(10 - i * 4, cy, CLOUD, cpal)}</g>"
            )

    # precipitation (two copies stacked so the loop is seamless)
    if weather in ("rain", "storm"):
        drops = "".join(rect(x, y, 1, 2, "#b9d4f5", ' opacity=".8"')
                        for x, y in [(18, 3), (22, 11), (26, 6), (30, 15), (33, 2), (37, 9), (41, 14), (45, 5), (49, 12), (52, 1), (20, 21), (28, 26), (35, 20), (43, 24), (51, 22)])
        out.append(f'<g class="rain"><g transform="translate(0 -18)">{drops}</g><g transform="translate(0 14)">{drops}</g></g>')
    if weather == "snow":
        flakes = "".join(rect(x, y, 1, 1, "#ffffff")
                         for x, y in [(19, 4), (24, 12), (29, 7), (33, 16), (38, 3), (42, 10), (47, 6), (51, 14), (21, 22), (31, 26), (40, 21), (49, 27)])
        out.append(f'<g class="snow"><g transform="translate(0 -18)">{flakes}</g><g transform="translate(-2 14)">{flakes}</g></g>')
    if weather == "storm":
        out.append(rect(16, 14, 38, 32, "#ffffff", ' class="flash"'))

    clip = "".join(rect(x, y, w, h, "#000") for x, y, w, h in PANES)
    return f'<clipPath id="pane-{uid}">{clip}</clipPath><g clip-path="url(#pane-{uid})">{"".join(out)}</g>'


def _screen_lines(commits, max_chars=27):
    """[(segments)] where a segment is (text, colour)."""
    lines = [[("$ git log --oneline", "#e6edf3")]]
    current = None
    for c in commits:
        if c["repo"] != current:
            current = c["repo"]
            lines.append([("# " + truncate(current, max_chars - 2), "#8b949e")])
        msg = truncate(c["msg"], max_chars - 8)
        lines.append([(c["sha"][:7] + " ", "#e3b341"), (msg, "#7ee787")])
    if len(lines) == 1:
        lines.append([("# no public commits yet", "#8b949e")])
    return lines


def _screen(commits, uid):
    x0, y0, sw, sh = 88, 30, 44, 24
    lh, fs = 3.4, 2.5
    lines = _screen_lines(commits)

    def block(dy):
        out = []
        for i, segs in enumerate(lines):
            y = y0 + 4 + i * lh + dy
            spans = "".join(f'<tspan fill="{col}">{esc(t)}</tspan>' for t, col in segs)
            out.append(f'<text x="{x0 + 1.5}" y="{y:.1f}" font-family="{MONO}" font-size="{fs}" xml:space="preserve">{spans}</text>')
        # prompt with a blinking cursor at the end of the log
        y = y0 + 4 + len(lines) * lh + dy
        out.append(f'<text x="{x0 + 1.5}" y="{y:.1f}" font-family="{MONO}" font-size="{fs}" fill="#e6edf3">$</text>')
        out.append(rect(x0 + 4, y - 2.2, 1.4, 2.6, "#7ee787", ' class="cursor"'))
        return "".join(out)

    total = (len(lines) + 1) * lh + lh  # one blank line between loops
    if total <= sh - 2:
        content = block(0)
    else:
        dur = max(10, round(len(lines) * 1.7))
        content = (
            f'<g style="animation:scroll-{uid} {dur}s linear infinite">{block(0)}{block(total)}</g>'
            f"<style>@keyframes scroll-{uid}{{to{{transform:translateY(-{total:.1f}px)}}}}</style>"
        )
    scan = "".join(rect(x0, y, sw, 0.5, "#000000", ' opacity=".18"') for y in range(y0, y0 + sh, 2))
    glare = f'<polygon points="{x0},{y0} {x0 + 14},{y0} {x0},{y0 + 12}" fill="#ffffff" opacity=".035"/>'
    return (
        f'<clipPath id="scr-{uid}">{rect(x0, y0, sw, sh, "#000")}</clipPath>'
        f'<g clip-path="url(#scr-{uid})">{content}{scan}{glare}</g>'
    )


def _books(languages):
    out = []
    heights = [12, 10, 13, 11, 12, 9]
    x = 169
    langs = (languages or [])[:6]
    if not langs:
        langs = [None, None, None]
    for i, lang in enumerate(langs):
        h = heights[i % len(heights)]
        col = lang_color(lang) if lang else ["#6e7681", "#8b949e", "#484f58"][i % 3]
        top = 40 - h
        out.append(rect(x, top, 5, h, col))
        out.append(rect(x, top + 1, 5, 1, "#000000", ' opacity=".25"'))
        out.append(rect(x, 40 - 2, 5, 1, "#000000", ' opacity=".25"'))
        out.append(rect(x + 4, top, 1, h, "#000000", ' opacity=".18"'))
        if lang:
            label = lang_short(lang)
            lum = _luminance(col)
            fill = "#111111" if lum > 0.55 else "#ffffff"
            cx, cy = x + 2.6, top + h / 2
            fs = 2.3 if len(label) <= 3 else 1.9
            out.append(
                f'<text x="{cx}" y="{cy}" transform="rotate(-90 {cx} {cy})" text-anchor="middle" '
                f'dominant-baseline="central" font-family="{SANS}" font-weight="700" font-size="{fs}" fill="{fill}">{esc(label)}</text>'
            )
        x += 6
    # a leaning book to close the row
    if x < 206:
        out.append(f'<g transform="rotate(14 {x + 2} 40)">{rect(x, 30, 4, 10, "#3a3f55")}{rect(x, 31, 4, 1, "#596080")}</g>')
    return "".join(out)


def _luminance(hex_color):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _sign(name):
    label = (name or "").upper()
    if text_width(label) > 86:
        label = label.split()[0]
    if text_width(label) > 86:
        label = label[:14]
    tw = text_width(label)
    bw = int(tw) + 8
    bx = 110 - bw // 2
    by = 7
    base = (
        rect(bx + 4, 0, 1, by, "#3a3f55") + rect(bx + bw - 5, 0, 1, by, "#3a3f55")
        + rect(bx - 1, by - 1, bw + 2, 15, "#2a3050")
        + rect(bx, by, bw, 13, "#0c0f1d")
    )
    letters = pixel_text(label, bx + 4, by + 3, 1, "#7ee787")
    glow = pixel_text(label, bx + 4, by + 3, 1, "#3fb950")
    lit = f'<g class="neon"><g filter="url(#glow)">{glow}</g></g>{letters}'
    return base, lit


def _clock(hour, minute):
    import math

    out = [disk(190, 20, 8, "#2b2f45"), disk(190, 20, 7, "#f2ead3")]
    out += [rect(190, 13, 1, 2, "#2b2f45"), rect(190, 26, 1, 2, "#2b2f45"),
            rect(183, 20, 2, 1, "#2b2f45"), rect(196, 20, 2, 1, "#2b2f45")]
    cx, cy = 190.5, 20.5

    def hand(angle, length, width, color, cls=""):
        a = math.radians(angle - 90)
        x2, y2 = cx + length * math.cos(a), cy + length * math.sin(a)
        c = f' class="{cls}"' if cls else ""
        return f'<line{c} x1="{cx}" y1="{cy}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'

    out.append(hand((hour % 12 + minute / 60) * 30, 3.6, 1.1, "#2b2f45"))
    out.append(hand(minute * 6, 5.4, 0.8, "#2b2f45"))
    out.append(hand(0, 5.8, 0.4, "#e5534b", "sec"))
    out.append(rect(190, 20, 1, 1, "#e5534b"))
    return "".join(out)


def _calendar(month, day):
    return (
        rect(160, 10, 14, 15, "#f2ead3")
        + rect(160, 10, 14, 5, "#d64545")
        + rect(163, 9, 1, 2, "#2b2f45") + rect(170, 9, 1, 2, "#2b2f45")
        + rect(160, 24, 14, 1, "#c9c0a8")
        + f'<text x="167" y="13.9" text-anchor="middle" font-family="{SANS}" font-weight="800" font-size="3.3" fill="#ffffff">{esc(month.upper())}</text>'
        + f'<text x="167" y="22.6" text-anchor="middle" font-family="{SANS}" font-weight="800" font-size="7" fill="#2b2f45">{day}</text>'
    )


def _plant():
    pal = {"l": "#5cc46a", "g": "#3fa34d", "G": "#2c7a39", "s": "#2d6a35"}
    out = [rect(25, 53, 1, 21, pal["s"])]
    out.append(sprite(23, 48, LEAF_UP, pal))
    for y, side in [(56, "R"), (60, "L"), (64, "R"), (68, "L")]:
        if side == "R":
            out.append(sprite(26, y - 2, LEAF_R, pal))
        else:
            out.append(sprite(19, y - 2, LEAF_L, pal))
    leaves = f'<g class="sway">{"".join(out)}</g>'
    pot = (
        rect(19, 74, 13, 2, "#cf6a3d") + rect(20, 76, 11, 8, "#b5562f")
        + rect(29, 76, 2, 8, "#93431f") + rect(20, 76, 11, 1, "#7d3a1c")
    )
    return leaves + pot


def _cat():
    pal = {"o": "#e8a050", "d": "#c47a34", "w": "#f6d9ae", "k": "#3b2a20", "p": "#e58f8f"}
    body = sprite(176, 88, CAT, pal)
    tail = sprite(195, 92, CAT_TAIL, pal)
    z1 = sprite(172, 84, ZED, {"#": "#c9d1d9"})
    z2 = sprite(176, 80, ["###", "..#", ".#.", "###"], {"#": "#c9d1d9"})
    return (
        f'<g class="tail">{tail}</g><g class="breathe">{body}</g>'
        f'<g class="zzz">{z1}</g><g class="zzz" style="animation-delay:-1.6s">{z2}</g>'
    )


def _rug():
    out = []
    cx, cy, rx, ry = 186, 97, 22, 4
    for dy in range(-ry, ry + 1):
        hw = int(rx * (1 - (dy / (ry + 0.5)) ** 2) ** 0.5)
        out.append(rect(cx - hw, cy + dy, 2 * hw, 1, "#7a3b5a"))
    for dy in range(-ry + 1, ry):
        hw = int((rx - 3) * (1 - (dy / (ry + 0.5)) ** 2) ** 0.5)
        out.append(rect(cx - hw, cy + dy, 2 * hw, 1, "#93506f"))
    out.append(rect(cx - 14, cy, 28, 1, "#b0688a"))
    return "".join(out)


def render(data, uid="room"):
    """data keys: name, commits_log[{repo, sha, msg}], languages[str],
    time_of_day, weather, hour, minute, month, day, updated_label"""
    tod = data.get("time_of_day", "day")
    weather = data.get("weather", "clear")
    night = tod == "night"

    g = []
    # wall
    g.append(rect(0, 0, W, 63, "#1b2033"))
    for yy in range(4, 60, 8):
        off = 4 if (yy // 8) % 2 else 0
        for xx in range(off, W, 8):
            g.append(rect(xx, yy, 1, 1, "#242b45"))
    g.append(rect(0, 62, W, 2, "#2f3758"))
    g.append(rect(0, 64, W, 18, "#222842"))
    for xx in range(10, W, 22):
        g.append(rect(xx, 66, 16, 14, "#1d2239"))
        g.append(rect(xx, 66, 16, 1, "#181c30"))
    g.append(rect(0, 82, W, 2, "#3b2a22"))
    # floor
    plank = ["#6a4429", "#5f3c24"]
    for i, yy in enumerate(range(84, H, 7)):
        g.append(rect(0, yy, W, 7, plank[i % 2]))
        g.append(rect(0, yy, W, 1, "#47301c"))
        for sx in (30, 95, 160):
            g.append(rect((sx + i * 23) % W, yy, 1, 7, "#47301c"))
    # light falling from the window
    beam = {"day": ("#fff1c1", .07), "dawn": ("#ffc89a", .07), "dusk": ("#ffb070", .07), "night": ("#9fb7ff", .04)}[tod]
    if weather in ("cloudy", "rain", "snow", "storm"):
        beam = (beam[0], beam[1] * 0.5)
    g.append(f'<polygon points="16,46 54,46 122,112 64,112" fill="{beam[0]}" opacity="{beam[1]:.3f}"/>')

    # window
    g.append(rect(14, 12, 42, 36, "#d9d2c0"))
    g.append(rect(16, 14, 38, 32, SKIES["night" if night else "day"][1]))
    g.append(rect(34, 14, 2, 32, "#d9d2c0"))
    g.append(rect(16, 29, 38, 2, "#d9d2c0"))
    g.append(rect(55, 12, 1, 36, "#a59e8c"))
    g.append(rect(12, 48, 46, 2, "#e8e1cf"))
    g.append(rect(12, 50, 46, 1, "#8f8877"))
    # curtains
    g.append(rect(6, 8, 58, 1, "#3a3f55"))
    g.append(rect(5, 7, 2, 3, "#596080") + rect(63, 7, 2, 3, "#596080"))
    for cx0 in (8, 56):
        g.append(rect(cx0, 9, 7, 46, "#8c2f45"))
        g.append(rect(cx0 + 2, 9, 1, 46, "#6e2236"))
        g.append(rect(cx0 + 5, 9, 1, 46, "#6e2236"))
        g.append(rect(cx0, 54, 7, 1, "#6e2236"))
    # sign, clock, calendar, shelves
    sign_base, sign_lit = _sign(data.get("name") or data.get("login", ""))
    g.append(sign_base)
    g.append(_calendar(data.get("month", "Jan"), data.get("day", 1)))
    g.append(_clock(data.get("hour", 9), data.get("minute", 0)))
    for sy in (40, 56):
        g.append(rect(166, sy, 46, 2, "#8a5634") + rect(166, sy + 2, 46, 1, "#5e3920"))
        g.append(rect(170, sy + 3, 1, 2, "#3a3f55") + rect(207, sy + 3, 1, 2, "#3a3f55"))
    g.append(_books(data.get("languages")))
    g.append(rect(169, 52, 16, 2, "#4f6a8f") + rect(170, 50, 14, 2, "#a8574a") + rect(168, 54, 18, 2, "#d4a84a"))
    g.append(sprite(196, 50, DUCK, {"y": "#ffd23f", "k": "#1b1b1b", "o": "#ff8c2a"}))

    # floor items
    g.append(rect(16, 84, 18, 2, "#000000", ' opacity=".25"'))
    g.append(_plant())
    g.append(_rug())
    g.append(_cat())

    # desk
    g.append(rect(66, 84, 90, 2, "#000000", ' opacity=".28"'))
    g.append(rect(68, 62, 84, 1, "#b47a4c") + rect(68, 63, 84, 3, "#8a5634"))
    g.append(rect(70, 66, 3, 18, "#5e3920") + rect(147, 66, 3, 18, "#5e3920"))
    g.append(rect(128, 66, 19, 15, "#7a4a2c") + rect(128, 71, 19, 1, "#5e3920") + rect(128, 76, 19, 1, "#5e3920"))
    g.append(rect(136, 68, 3, 1, "#d9b36c") + rect(136, 73, 3, 1, "#d9b36c") + rect(136, 78, 3, 1, "#d9b36c"))
    # monitor
    g.append(rect(85, 27, 50, 30, "#3a4160") + rect(86, 28, 48, 28, "#232838") + rect(86, 28, 48, 1, "#343b55"))
    g.append(rect(88, 30, 44, 24, "#08101c"))
    g.append(rect(107, 56, 6, 3, "#2b2f3d") + rect(101, 59, 18, 3, "#2b2f3d") + rect(101, 59, 18, 1, "#3a3f52"))
    # lamp
    g.append(rect(70, 60, 9, 2, "#2b2f3d") + rect(73, 41, 2, 19, "#3a3f52"))
    for i, (sx, w) in enumerate([(72, 5), (71, 7), (70, 9), (69, 11), (69, 11)]):
        g.append(rect(sx, 36 + i, w, 1, "#e3b341" if i < 4 else "#f2cc60"))
    g.append(rect(78, 37, 2, 3, "#b8892a"))
    # mug
    g.append(sprite(138, 56, MUG, {"m": "#d8dee9", "h": "#aab3c5", "b": "#3fb9a0"}))
    # chair
    g.append(rect(102, 66, 16, 9, "#363d55") + rect(102, 66, 16, 1, "#4a5374") + rect(103, 67, 1, 7, "#4a5374"))
    g.append(rect(100, 75, 20, 2, "#262b3c") + rect(109, 77, 2, 5, "#1d2130"))
    g.append(rect(101, 82, 18, 1, "#1d2130") + rect(101, 83, 2, 1, "#0d0f16") + rect(109, 83, 2, 1, "#0d0f16") + rect(117, 83, 2, 1, "#0d0f16"))
    g.append(rect(98, 84, 24, 1, "#000000", ' opacity=".25"'))

    # dim the room at night
    if tod == "night":
        g.append(rect(0, 0, W, H, "#040714", ' opacity=".38"'))
    elif tod in ("dusk", "dawn"):
        g.append(rect(0, 0, W, H, "#140a1e", ' opacity=".16"'))

    # things that give off light
    g.append(_sky(tod, weather, uid))
    g.append(f'<ellipse cx="110" cy="42" rx="34" ry="20" fill="#58a6ff" opacity="{.10 if night else .05}" filter="url(#soft)"/>')
    g.append(_screen(data.get("commits_log", []), uid))
    g.append(rect(131, 55, 1, 1, "#3fb950", ' class="led"'))
    cone = .2 if night else .1
    g.append(f'<g opacity="{cone}"><polygon class="lamp" points="70,41 80,41 88,62 62,62" fill="#ffe9a3"/></g>')
    g.append(rect(71, 41, 8, 1, "#fff6cf"))
    g.append(sign_lit)
    for i, sx in enumerate((139, 141)):
        g.append(f'<g class="steam" style="animation-delay:-{i * 1.3:.1f}s">{rect(sx, 53, 1, 1, "#ffffff", ' opacity=".6"')}{rect(sx + (1 if i else -1), 51, 1, 1, "#ffffff", ' opacity=".4"')}</g>')

    defs = (
        '<defs>'
        '<filter id="glow" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="1.1"/></filter>'
        '<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>'
        f'<clipPath id="frame-{uid}"><rect width="{W * S}" height="{H * S}" rx="14"/></clipPath>'
        '</defs>'
    )
    label = data.get("updated_label", "")
    foot = (
        f'<text x="{W * S - 14}" y="{H * S - 12}" text-anchor="end" font-family="{SANS}" font-size="11" '
        f'font-weight="600" fill="#ffffff" fill-opacity=".5">{esc(label)}</text>' if label else ""
    )
    body = (
        f'{defs}<g clip-path="url(#frame-{uid})"><g transform="scale({S})" shape-rendering="crispEdges">'
        f'{"".join(g)}</g>{foot}</g>'
    )
    who = data.get("name") or data.get("login", "")
    return svg_doc(W * S, H * S, body, f"{who}'s pixel studio", STYLE)
