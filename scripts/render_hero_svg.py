
import copy
import xml.etree.ElementTree as ET

from card_theme import *

# ==================================================
# ANIMATED HERO CARD
# ==================================================

PORTRAIT = ROOT / "shiva-ascii.svg"

W = 840
H = 350

NS = {"svg": "http://www.w3.org/2000/svg"}

ET.register_namespace("", NS["svg"])


# --------------------------------------------------
# Extract the original ASCII portrait
# --------------------------------------------------

def extract_portrait():

    root = ET.parse(PORTRAIT).getroot()

    rows = []

    for group in root.findall("svg:g", NS):

        clip = group.get("clip-path", "")

        if not clip.startswith("url(#r"):
            continue

        for original in group.findall("svg:text", NS):

            row = copy.deepcopy(original)

            row.set("fill", FOREST)
            row.set("class", "portrait-row")

            delay = 0.45 + len(rows) * 0.012

            row.set(
                "style",
                f"animation-delay:{delay:.3f}s"
            )

            # Preserve spaces in ASCII art.
            row.set(
                "{http://www.w3.org/XML/1998/namespace}space",
                "preserve"
            )

            rows.append(
                ET.tostring(row, encoding="unicode")
            )

    if not rows:
        raise RuntimeError(
            "No ASCII portrait rows found in shiva-ascii.svg"
        )

    print(f"Extracted {len(rows)} ASCII rows")

    return "".join(rows)


# --------------------------------------------------
# Additional hero animations
# --------------------------------------------------

HERO_STYLE = """
@keyframes portrait-reveal {
    from {
        opacity: 0;
        transform: translateX(-6px);
    }

    to {
        opacity: 1;
        transform: translateX(0);
    }
}

@keyframes shine {
    0% {
        opacity: 0;
        transform: translateX(0);
    }

    15% {
        opacity: 0.65;
    }

    85% {
        opacity: 0.65;
    }

    100% {
        opacity: 0;
        transform: translateX(480px);
    }
}

.portrait-row {
    animation: portrait-reveal 0.35s ease-out both;
}

.shine {
    opacity: 0;
    animation: shine 1.8s 1.1s ease-in-out both;
}

@media (prefers-reduced-motion: reduce) {

    .portrait-row {
        animation: none !important;
        opacity: 1 !important;
        transform: none !important;
    }

    .shine {
        animation: none !important;
        opacity: 0 !important;
    }
}
"""


# --------------------------------------------------
# Build the hero
# --------------------------------------------------

def render_hero():

    portrait = extract_portrait()

    content = f"""

    <style>
        {HERO_STYLE}
    </style>

    <defs>

        <linearGradient id="name-shine">

            <stop offset="0%"
                  stop-color="{PAPER}"
                  stop-opacity="0"/>

            <stop offset="50%"
                  stop-color="{GOLD}"
                  stop-opacity="1"/>

            <stop offset="100%"
                  stop-color="{PAPER}"
                  stop-opacity="0"/>

        </linearGradient>

        <clipPath id="surname-clip">

            <text x="29" y="207"
                  font-family="{SERIF}"
                  font-size="80"
                  font-style="italic">
                Sathvik.
            </text>

        </clipPath>

    </defs>


    <!-- HEADER -->

    <g class="fade">

        <text x="30" y="34"
              font-family="{MONO}"
              font-size="11"
              letter-spacing="2"
              fill="{MUTED}">
            PERSONAL PROFILE / 001
        </text>

        <circle cx="652" cy="30" r="4"
                fill="{FOREST}"/>

        <text x="665" y="34"
              font-family="{MONO}"
              font-size="10"
              fill="{FOREST}">
            BUILDING IN PUBLIC
        </text>

        <line x1="30" y1="49"
              x2="810" y2="49"
              stroke="{BORDER}"/>

    </g>


    <!-- FIRST NAME -->

    <g class="rise"
       style="animation-delay:0.15s">

        <text x="29" y="129"
              font-family="{SERIF}"
              font-size="80"
              fill="{INK}">
            Shiva
        </text>

    </g>


    <!-- SURNAME -->

    <g class="rise"
       style="animation-delay:0.30s">

        <text x="29" y="207"
              font-family="{SERIF}"
              font-size="80"
              font-style="italic"
              fill="{FOREST}">
            Sathvik.
        </text>

    </g>


    <!-- SURNAME SHINE -->

    <g clip-path="url(#surname-clip)">

        <rect class="shine"
              x="-100" y="135"
              width="110" height="90"
              fill="url(#name-shine)"/>

    </g>


    <!-- PROFESSIONAL IDENTITY -->

    <g class="rise"
       style="animation-delay:0.50s">

        <text x="34" y="242"
              font-family="{MONO}"
              font-size="13"
              letter-spacing="0.6"
              fill="{MUTED}">
            ENGINEERING · SECURITY · SYSTEMS
        </text>

    </g>


    <!-- PERSONAL INFORMATION -->

    <g class="rise"
       style="animation-delay:0.70s">

        <text x="34" y="272"
              font-family="{SANS}"
              font-size="15"
              fill="{INK}">
            Computer Science undergraduate · Class of 2027
        </text>

        <text x="34" y="294"
              font-family="{SANS}"
              font-size="14"
              fill="{MUTED}">
            Hyderabad, India
        </text>

    </g>


    <!-- PORTRAIT BACKGROUND -->

    <rect x="555" y="65"
          width="255" height="245"
          rx="7"
          fill="{SURFACE}"
          stroke="{BORDER}"/>


    <!-- ORIGINAL ASCII PORTRAIT -->

    <svg x="560" y="70"
         width="245" height="235"
         viewBox="0 30 840 850"
         font-family="{MONO}"
         preserveAspectRatio="xMidYMid meet"
         overflow="hidden">

        {portrait}

    </svg>


    <!-- FOOTER -->

    <g class="fade"
       style="animation-delay:1s">

        <line x1="30" y1="320"
              x2="810" y2="320"
              stroke="{BORDER}"/>

        <text x="34" y="338"
              font-family="{MONO}"
              font-size="10"
              letter-spacing="1"
              fill="{FOREST}">
            BUILD. BREAK. UNDERSTAND. SECURE.
        </text>

        <text x="808" y="338"
              font-family="{MONO}"
              font-size="10"
              text-anchor="end"
              fill="{MUTED}">
            01 — IDENTITY
        </text>

    </g>

    """

    return svg_card(
        content=content,
        height=H,
        width=W,
        title="Shiva Sathvik — Engineering, Security and Systems"
    )


# --------------------------------------------------
# Generate the final card
# --------------------------------------------------

if __name__ == "__main__":

    svg = render_hero()

    save_card("hero.svg", svg)
