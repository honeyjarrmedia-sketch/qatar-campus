"""The picture shown when a link to the site is shared (og:image).

Drawn from the same Qatar totals as the page's headline cards, so it is
rebuilt with the site and never shows a figure the page does not.
"""
from pathlib import Path

W, H = 1200, 630
INK, MUTED, ACCENT = "#111827", "#4B5563", "#1E3A8A"
GROUND, SURFACE, RULE = "#F6F7F9", "#FFFFFF", "#D9DEE5"

FONT_DIRS = ["/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/truetype/liberation"]
FONTS = {"sans": ["DejaVuSans.ttf", "LiberationSans-Regular.ttf"],
         "bold": ["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"],
         "mono": ["DejaVuSansMono-Bold.ttf", "LiberationMono-Bold.ttf"]}


def _font(kind: str, size: int):
    from PIL import ImageFont
    for d in FONT_DIRS:
        for name in FONTS[kind]:
            p = Path(d) / name
            if p.exists():
                return ImageFont.truetype(str(p), size)
    return ImageFont.load_default(size)


def make_card(stats: list, updated: str, site_host: str, path: Path) -> bool:
    """stats: up to four (label, value) pairs. Returns False if Pillow is missing."""
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return False
    img = Image.new("RGB", (W, H), GROUND)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 12], fill=ACCENT)
    d.text((60, 52), "QATAR CAMPUS", font=_font("bold", 26), fill=ACCENT)
    d.text((60, 92), "Qatar in United States disclosure records", font=_font("bold", 44), fill=INK)
    d.text((60, 152), "Foreign agent registrations, lobbying filings and university gift reports",
           font=_font("sans", 24), fill=MUTED)

    n = len(stats[:4])
    gap, top, bottom = 20, 214, 500
    cw = (W - 120 - gap * (n - 1)) // max(n, 1)
    for i, (label, value) in enumerate(stats[:4]):
        x = 60 + i * (cw + gap)
        d.rectangle([x, top, x + cw, bottom], fill=SURFACE, outline=RULE, width=2)
        y = top + 26
        for line in _wrap(d, label.upper(), _font("bold", 17), cw - 44):
            d.text((x + 22, y), line, font=_font("bold", 17), fill=MUTED)
            y += 24
        num, _, unit = value.partition(" ")
        d.text((x + 22, top + 120), num, font=_font("mono", 52), fill=INK)
        if unit:
            d.text((x + 22, top + 186), unit, font=_font("mono", 34), fill=INK)

    d.line([60, 540, W - 60, 540], fill=RULE, width=2)
    d.text((60, 560), "Every figure links to its government filing.",
           font=_font("sans", 21), fill=INK)
    right = f"{site_host}  ·  updated {updated}"
    f = _font("bold", 21)
    d.text((W - 60 - d.textlength(right, font=f), 560), right, font=f, fill=ACCENT)
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "PNG", optimize=True)
    return True


def _wrap(d, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + ([cur] if cur else [])
