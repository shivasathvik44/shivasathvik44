import base64

from pathlib import Path
from html import escape

# ==================================================
# SHIVA SATHVIK - PROFILE DESIGN SYSTEM
# ==================================================

ROOT = Path(__file__).resolve().parent.parent
CARDS = ROOT / "cards"
DATA = ROOT / "data"

# Colour palette

PAPER = "#F0EEE5"
INK = "#20251F"
FOREST = "#345E50"
COPPER = "#B96B4B"
GOLD = "#D9C17D"

MUTED = "#626B60"
SURFACE = "#E4E5DA"
BORDER = "#CBCFC2"
WHITE = "#FFFFFF"

# Contribution heatmap colours

HEATMAP = [
    "#DEDFD3",  # No contributions
    "#729B85",  # 1-5 contributions
    "#638E79",  # 6-15 contributions
    "#547F6C",  # 16-30 contributions
    "#456F5E",  # 31-50 contributions
    "#345E50",  # 51+ contributions
]

# Typography

SERIF = "Instrument Serif, Georgia, serif"
SANS = "Geist, Arial, sans-serif"
MONO = "JetBrains Mono, Consolas, monospace"

# Layout

WIDTH = 840
PADDING = 30
RADIUS = 12

# Shared animations

ANIMATIONS = """
@keyframes rise {
    from {
        opacity: 0;
        transform: translateY(16px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes fade {
    from { opacity: 0; }
    to   { opacity: 1; }
}

@keyframes grow {
    from { transform: scaleY(0); }
    to   { transform: scaleY(1); }
}

.rise {
    animation: rise 0.8s ease-out both;
}

.fade {
    animation: fade 0.8s ease-out both;
}

.bar {
    transform-box: fill-box;
    transform-origin: bottom;
    animation: grow 0.8s ease-out both;
}

@media (prefers-reduced-motion: reduce) {
    .rise, .fade, .bar {
        animation: none !important;
        opacity: 1 !important;
        transform: none !important;
    }
}
"""



FONT_DIR = ROOT / "fonts"

FONT_FILES = [
    ("Instrument Serif", "normal", "instrument-serif.woff2"),
    ("Instrument Serif", "italic", "instrument-serif-italic.woff2"),
    ("Geist", "normal", "geist.woff2"),
    ("JetBrains Mono", "normal", "jetbrains-mono.woff2"),
]


def embedded_fonts(content):

    rules = []

    for family, style, filename in FONT_FILES:

        if family not in content:
            continue

        if style == "italic" and 'font-style="italic"' not in content:
            continue

        path = FONT_DIR / filename

        if not path.is_file():
            raise FileNotFoundError(path)

        encoded = base64.b64encode(
            path.read_bytes()
        ).decode("ascii")

        rules.append(
            "@font-face {"
            f"font-family:'{family}';"
            f"font-style:{style};"
            "font-weight:400;"
            f"src:url(data:font/woff2;base64,{encoded}) "
            "format('woff2');"
            "}"
        )

    return "\n".join(rules)


def svg_card(content, height, title, width=WIDTH,
             background=PAPER):

    return f"""<svg
        xmlns="http://www.w3.org/2000/svg"
        width="{width}"
        height="{height}"
        viewBox="0 0 {width} {height}"
        role="img"
        aria-labelledby="card-title">

        <title id="card-title">{escape(title)}</title>

        <style>
            {embedded_fonts(content)}
            {ANIMATIONS}
        </style>

        <rect
            width="{width}"
            height="{height}"
            rx="{RADIUS}"
            fill="{background}"
        />

        {content}

    </svg>"""


def save_card(filename, svg):

    CARDS.mkdir(parents=True, exist_ok=True)

    path = CARDS / filename

    path.write_text(svg, encoding="utf-8")

    print(f"Generated: {path.name}")

    return path
