"""Small helpers shared by every card."""

import hashlib
from xml.sax.saxutils import escape as _xml_escape

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans','Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

# One palette for every card so the README reads as one piece.
C = {
    "page": "#0d1117",
    "card": "#161b22",
    "card2": "#1c2230",
    "border": "#30363d",
    "text": "#f0f6fc",
    "body": "#c9d1d9",
    "muted": "#8b949e",
    "green": "#3fb950",
    "green_hi": "#7ee787",
    "yellow": "#e3b341",
    "purple": "#bc8cff",
    "orange": "#f0883e",
    "blue": "#58a6ff",
}

# A few GitHub linguist colours; anything else gets a stable hashed colour.
LANG_COLORS = {
    "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "Python": "#3572A5",
    "Java": "#b07219", "HTML": "#e34c26", "CSS": "#663399", "SCSS": "#c6538c",
    "Shell": "#89e051", "Go": "#00ADD8", "Rust": "#dea584", "C": "#555555",
    "C++": "#f34b7d", "C#": "#178600", "Kotlin": "#A97BFF", "Swift": "#F05138",
    "Dart": "#00B4AB", "Ruby": "#701516", "PHP": "#4F5D95", "Vue": "#41b883",
    "Svelte": "#ff3e00", "Jupyter Notebook": "#DA5B0B", "R": "#198CE7",
    "SQL": "#e38c00", "PLpgSQL": "#336790", "Dockerfile": "#384d54",
    "Markdown": "#083fa1", "MDX": "#fcb32c", "Astro": "#ff5a03", "Lua": "#000080",
}

LANG_SHORT = {
    "JavaScript": "JS", "TypeScript": "TS", "Python": "PY", "HTML": "HTML",
    "CSS": "CSS", "SCSS": "SCSS", "Shell": "SH", "Rust": "RS", "Kotlin": "KT",
    "Jupyter Notebook": "NB", "Dockerfile": "DOCK", "Markdown": "MD",
    "PLpgSQL": "SQL", "C++": "C++", "C#": "C#", "Ruby": "RB",
}


def esc(s):
    return _xml_escape(str(s), {'"': "&quot;"})


def hashed_color(key, sat=0.55, light=0.55):
    h = int(hashlib.md5(key.encode()).hexdigest()[:6], 16) / 0xFFFFFF
    return hsl_to_hex(h, sat, light)


def hsl_to_hex(h, s, l):
    import colorsys
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return "#{:02x}{:02x}{:02x}".format(int(r * 255), int(g * 255), int(b * 255))


def lang_color(lang):
    if not lang:
        return C["muted"]
    return LANG_COLORS.get(lang) or hashed_color(lang)


def lang_short(lang):
    return LANG_SHORT.get(lang, lang[:4].upper())


def fmt_num(n):
    n = int(n or 0)
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M".replace(".0M", "M")
    if n >= 10_000:
        return f"{n // 1000}K"
    if n >= 1_000:
        return f"{n / 1000:.1f}K".replace(".0K", "K")
    return str(n)


def wrap(text, max_chars, max_lines=None):
    """Greedy word wrap by character count (good enough for UI fonts)."""
    words = (text or "").split()
    lines, cur = [], ""
    for w in words:
        if len(w) > max_chars:
            w = w[: max_chars - 1] + "…"
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= max_chars:
            cur += " " + w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        if len(last) > max_chars - 1:
            last = last[: max_chars - 1]
        lines[-1] = last.rstrip(" .,;:") + "…"
    return lines


def truncate(s, n):
    s = s or ""
    return s if len(s) <= n else s[: n - 1] + "…"


def sprite(x, y, rows, palette, unit=1):
    """Draw a pixel-art sprite given as strings; '.' is transparent.

    Runs of the same colour on a row become one <rect>.
    """
    out = []
    for r, line in enumerate(rows):
        c = 0
        while c < len(line):
            ch = line[c]
            if ch == "." or ch == " ":
                c += 1
                continue
            start = c
            while c < len(line) and line[c] == ch:
                c += 1
            out.append(
                f'<rect x="{_n(x + start * unit)}" y="{_n(y + r * unit)}" '
                f'width="{_n((c - start) * unit)}" height="{_n(unit)}" fill="{palette[ch]}"/>'
            )
    return "".join(out)


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{_n(h)}" fill="{fill}"{extra}/>'


def _n(v):
    if isinstance(v, float):
        s = f"{v:.2f}".rstrip("0").rstrip(".")
        return s
    return str(v)


def svg_doc(width, height, body, label, style=""):
    reduced = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(label)}">'
        f"<title>{esc(label)}</title>"
        f"<style>{style}{reduced}</style>"
        f"{body}</svg>"
    )


def identicon(seed, size=5):
    """GitHub-style mirrored 5x5 pattern and a colour, from a seed string."""
    h = hashlib.md5(seed.encode()).digest()
    bits = []
    for i in range(15):
        bits.append((h[i // 8 + 1] >> (i % 8)) & 1)
    grid = [[0] * size for _ in range(size)]
    i = 0
    for col in range(3):
        for row in range(size):
            on = bits[i]
            grid[row][col] = on
            grid[row][size - 1 - col] = on
            i += 1
    hue = h[0] / 255
    return grid, hue
