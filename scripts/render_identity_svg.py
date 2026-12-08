
from card_theme import *

# ==================================================
# ANIMATED IDENTITY CARDS
# ==================================================

W = 840
H = 250

CARD_WIDTH = 272
GAP = 12

DARK_COPPER = "#93492F"

# --------------------------------------------------
# Card content
# --------------------------------------------------

IDENTITIES = [
    {
        "id": "build",
        "number": "01",
        "title": "Build.",
        "subtitle": "SOFTWARE ENGINEERING",
        "background": FOREST,
        "foreground": PAPER,
        "lines": [
            "Backend architecture",
            "Full-stack applications",
            "Automation & tooling",
        ],
    },
    {
        "id": "secure",
        "number": "02",
        "title": "Secure.",
        "subtitle": "APPLIED CYBERSECURITY",
        "background": DARK_COPPER,
        "foreground": WHITE,
        "lines": [
            "Applied cryptography",
            "Threat detection",
            "Security engineering",
        ],
    },
    {
        "id": "explore",
        "number": "03",
        "title": "Explore.",
        "subtitle": "LINUX & SYSTEMS",
        "background": GOLD,
        "foreground": INK,
        "lines": [
            "Linux internals",
            "Networking",
            "Systems observability",
        ],
    },
]

# --------------------------------------------------
# Custom animations
# --------------------------------------------------

IDENTITY_STYLE = """
@keyframes draw-icon {
    from { stroke-dashoffset: 180; }
    to   { stroke-dashoffset: 0; }
}

@keyframes card-shine {
    0% {
        opacity: 0;
        transform: translateX(-160px);
    }

    25% {
        opacity: 0.2;
    }

    75% {
        opacity: 0.2;
    }

    100% {
        opacity: 0;
        transform: translateX(450px);
    }
}

.draw-icon {
    stroke-dasharray: 180;
    animation: draw-icon 1.2s ease-out both;
}

.card-shine {
    opacity: 0;
    animation: card-shine 1.5s ease-in-out both;
}

@media (prefers-reduced-motion: reduce) {

    .draw-icon {
        animation: none !important;
        stroke-dashoffset: 0 !important;
    }

    .card-shine {
        animation: none !important;
        opacity: 0 !important;
    }
}
"""

# --------------------------------------------------
# Custom vector icons
# --------------------------------------------------

def render_icon(kind, colour, delay):

    icons = {
        "build": """
            <path d="M12 3 L1 15 L12 27"/>
            <path d="M34 3 L45 15 L34 27"/>
            <path d="M28 0 L17 30"/>
        """,

        "secure": """
            <path d="M23 1 L42 9 V22
                     Q42 36 23 44
                     Q4 36 4 22 V9 Z"/>

            <path d="M14 22 L21 29 L33 16"/>
        """,

        "explore": """
            <rect x="0" y="0"
                  width="45" height="35"
                  rx="4"/>

            <path d="M9 9 L18 17 L9 25"/>
            <path d="M24 25 H36"/>
        """,
    }

    return f"""
    <g transform="translate(204,19)"
       stroke="{colour}"
       stroke-width="1.6"
       stroke-linecap="round"
       stroke-linejoin="round"
       fill="none">

        <g class="draw-icon"
           style="animation-delay:{delay:.2f}s">

            {icons[kind]}

        </g>

    </g>
    """


# --------------------------------------------------
# Render one identity card
# --------------------------------------------------

def render_identity_card(item, index):

    x = index * (CARD_WIDTH + GAP)

    delay = 0.15 + index * 0.22

    fg = item["foreground"]
    bg = item["background"]

    card_id = item["id"]

    icon = render_icon(
        card_id,
        fg,
        delay + 0.3
    )

    parts = [f"""

    <defs>

        <clipPath id="clip-{card_id}">

            <rect width="{CARD_WIDTH}"
                  height="{H}"
                  rx="12"/>

        </clipPath>

    </defs>

    <g id="identity-{card_id}"
       transform="translate({x},0)">

        <g class="rise"
           style="animation-delay:{delay:.2f}s">

            <!-- CARD BACKGROUND -->

            <rect width="{CARD_WIDTH}"
                  height="{H}"
                  rx="12"
                  fill="{bg}"/>


            <!-- SHINE EFFECT -->

            <g clip-path="url(#clip-{card_id})">

                <rect class="card-shine"
                      x="0" y="0"
                      width="100" height="{H}"
                      fill="url(#identity-shine)"
                      style="animation-delay:
                             {delay + 0.8:.2f}s"/>

            </g>


            <!-- NUMBER -->

            <text x="20" y="29"
                  font-family="{MONO}"
                  font-size="12"
                  letter-spacing="1"
                  fill="{fg}">
                {item["number"]} /
            </text>


            <!-- VECTOR ICON -->

            {icon}


            <!-- TITLE -->

            <text x="18" y="105"
                  font-family="{SERIF}"
                  font-size="53"
                  fill="{fg}">
                {escape(item["title"])}
            </text>


            <!-- SUBTITLE -->

            <text x="20" y="132"
                  font-family="{MONO}"
                  font-size="10"
                  letter-spacing="0.5"
                  fill="{fg}">
                {escape(item["subtitle"])}
            </text>


            <!-- DIVIDER -->

            <line x1="20" y1="151"
                  x2="252" y2="151"
                  stroke="{fg}"
                  stroke-opacity="0.3"/>

    """]


    # Technical interest list

    for i, line in enumerate(item["lines"]):

        y = 178 + i * 23

        line_delay = delay + 0.4 + i * 0.12

        parts.append(f"""

            <g class="fade"
               style="animation-delay:
                      {line_delay:.2f}s">

                <circle cx="23"
                        cy="{y - 4}"
                        r="2"
                        fill="{fg}"/>

                <text x="34" y="{y}"
                      font-family="{SANS}"
                      font-size="14"
                      fill="{fg}">
                    {escape(line)}
                </text>

            </g>

        """)

    parts.append("</g></g>")

    return "".join(parts)


# --------------------------------------------------
# Assemble all three identity cards
# --------------------------------------------------

def render_identity():

    parts = [f"""

    <style>
        {IDENTITY_STYLE}
    </style>

    <defs>

        <linearGradient id="identity-shine">

            <stop offset="0%"
                  stop-color="#FFFFFF"
                  stop-opacity="0"/>

            <stop offset="50%"
                  stop-color="#FFFFFF"
                  stop-opacity="1"/>

            <stop offset="100%"
                  stop-color="#FFFFFF"
                  stop-opacity="0"/>

        </linearGradient>

    </defs>

    """]

    for index, item in enumerate(IDENTITIES):

        parts.append(
            render_identity_card(item, index)
        )

        print(f"Rendered: {item['title']}")

    return svg_card(
        content="".join(parts),
        height=H,
        width=W,
        title="Engineering, Cybersecurity and Systems",
        background="none"
    )


# --------------------------------------------------
# Generate SVG
# --------------------------------------------------

if __name__ == "__main__":

    svg = render_identity()

    save_card("identity.svg", svg)
