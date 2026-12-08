
from card_theme import *

# ==================================================
# FEATURED PROJECT CARDS
# ==================================================

W = 840
H = 150

PROJECTS = [
    {
        "id": "vaultsync",
        "number": "01",
        "title": "VaultSync",
        "category": "APPLIED CRYPTOGRAPHY",
        "description": (
            "A password manager built around "
            "client-side encryption."
        ),
        "stack": (
            "PYTHON · FASTAPI · AES-256-GCM · KOTLIN"
        ),
        "background": FOREST,
        "foreground": PAPER,
    },
    {
        "id": "sentinelforge",
        "number": "02",
        "title": "SentinelForge",
        "category": "DETECTION ENGINEERING",
        "description": (
            "From Linux activity to investigable "
            "security incidents."
        ),
        "stack": (
            "PYTHON · LINUX · EBPF · MITRE ATT&CK"
        ),
        "background": "#93492F",
        "foreground": WHITE,
    },
    {
        "id": "url-pd",
        "number": "03",
        "title": "URL-PD",
        "category": "THREAT ANALYSIS",
        "description": (
            "Phishing URL detection with reasons, "
            "not just a score."
        ),
        "stack": (
            "PYTHON · MACHINE LEARNING · DNS · TLS"
        ),
        "background": GOLD,
        "foreground": INK,
    },
    {
        "id": "cybershield",
        "number": "04",
        "title": "CyberShield",
        "category": "SECURITY INTELLIGENCE",
        "description": (
            "Vulnerability intelligence, IP reputation "
            "and threat investigation."
        ),
        "stack": (
            "REACT · TYPESCRIPT · NODE.JS · POSTGRESQL"
        ),
        "background": "#34495E",
        "foreground": WHITE,
    },
    {
        "id": "afow",
        "number": "05",
        "title": "AFOW",
        "category": "AUTOMATION & TOOLING",
        "description": (
            "File organization with dry-run previews "
            "and undo support."
        ),
        "stack": "PYTHON · FLASK · PYTEST",
        "background": MUTED,
        "foreground": WHITE,
    },
]

# --------------------------------------------------
# Custom animations
# --------------------------------------------------

PROJECT_STYLE = """
@keyframes icon-draw {
    from { stroke-dashoffset: 240; }
    to   { stroke-dashoffset: 0; }
}

@keyframes arrow-enter {
    from {
        opacity: 0;
        transform: translate(-8px, 8px);
    }
    to {
        opacity: 1;
        transform: translate(0, 0);
    }
}

@keyframes divider-grow {
    from { transform: scaleX(0); }
    to   { transform: scaleX(1); }
}

.project-icon {
    stroke-dasharray: 240;
    animation: icon-draw 1.2s 0.2s
               ease-out both;
}

.project-arrow {
    animation: arrow-enter 0.7s 0.9s
               ease-out both;
}

.project-divider {
    transform-box: fill-box;
    transform-origin: left;
    animation: divider-grow 0.8s 0.4s
               ease-out both;
}

@media (prefers-reduced-motion: reduce) {
    .project-icon,
    .project-arrow,
    .project-divider {
        animation: none !important;
        opacity: 1 !important;
        transform: none !important;
        stroke-dashoffset: 0 !important;
    }
}
"""

# --------------------------------------------------
# Unique vector illustrations
# --------------------------------------------------

ICONS = {
    "vaultsync": """
        <rect x="7" y="25"
              width="46" height="36" rx="6"/>

        <path d="M16 25 V16
                 A14 14 0 0 1 44 16 V25"/>

        <circle cx="30" cy="40" r="4"/>

        <path d="M30 44 V52"/>
    """,

    "sentinelforge": """
        <path d="M30 2 L55 13 V34
                 Q55 50 30 65
                 Q5 50 5 34 V13 Z"/>

        <path d="M16 31 L26 41 L44 21"/>
    """,

    "url-pd": """
        <circle cx="24" cy="24" r="21"/>

        <path d="M39 39 L59 59"/>

        <path d="M9 24 H39 M24 9 V39"/>

        <ellipse cx="24" cy="24"
                 rx="10" ry="21"/>
    """,

    "cybershield": """
        <circle cx="30" cy="30" r="29"/>
        <circle cx="30" cy="30" r="19"/>
        <circle cx="30" cy="30" r="9"/>

        <path d="M30 30 L50 10
                 M1 30 H59 M30 1 V59"/>

        <circle cx="43" cy="40" r="3"
                fill="currentColor"/>
    """,

    "afow": """
        <path d="M3 14 H25 L32 22
                 H59 V59 H3 Z"/>

        <path d="M3 31 H59"/>

        <path d="M17 45 H43
                 M36 38 L43 45 L36 52"/>
    """,
}

# --------------------------------------------------
# Render the vector icon
# --------------------------------------------------

def render_icon(project):

    icon = ICONS[project["id"]]

    colour = project["foreground"]

    return f"""
    <g transform="translate(36,46)"
       color="{colour}"
       stroke="{colour}"
       stroke-width="2"
       stroke-linecap="round"
       stroke-linejoin="round"
       fill="none">

        <g class="project-icon">
            {icon}
        </g>

    </g>
    """


# --------------------------------------------------
# Render a single project card
# --------------------------------------------------

def render_project(project):

    bg = project["background"]
    fg = project["foreground"]

    icon = render_icon(project)

    content = f"""

    <style>
        {PROJECT_STYLE}
    </style>

    <!-- COLOURED ICON PANEL -->

    <rect width="132"
          height="{H}"
          rx="12"
          fill="{bg}"/>

    <text x="16" y="24"
          font-family="{MONO}"
          font-size="11"
          fill="{fg}">
        {escape(project["number"])} /
    </text>

    {icon}


    <!-- PROJECT CATEGORY -->

    <text class="fade"
          x="154" y="29"
          font-family="{MONO}"
          font-size="10"
          letter-spacing="1"
          fill="{MUTED}">
        {escape(project["category"])}
    </text>


    <!-- PROJECT NAME -->

    <text class="rise"
          x="151" y="70"
          font-family="{SERIF}"
          font-size="38"
          fill="{INK}"
          style="animation-delay:0.15s">
        {escape(project["title"])}
    </text>


    <!-- DESCRIPTION -->

    <text class="rise"
          x="154" y="94"
          font-family="{SANS}"
          font-size="15"
          fill="{MUTED}"
          style="animation-delay:0.3s">
        {escape(project["description"])}
    </text>


    <!-- DIVIDER -->

    <line class="project-divider"
          x1="154" y1="109"
          x2="810" y2="109"
          stroke="{BORDER}"/>


    <!-- TECHNOLOGY STACK -->

    <text class="fade"
          x="154" y="133"
          font-family="{MONO}"
          font-size="11"
          fill="{FOREST}"
          style="animation-delay:0.6s">
        {escape(project["stack"])}
    </text>


    <!-- LINK ARROW -->

    <g class="project-arrow"
       stroke="{FOREST}"
       stroke-width="1.8"
       stroke-linecap="round"
       stroke-linejoin="round"
       fill="none">

        <path d="M787 35 L806 16
                 M793 16 H806 V29"/>

    </g>

    """

    return svg_card(
        content=content,
        height=H,
        width=W,
        title=(
            project["title"]
            + " — "
            + project["description"]
        )
    )


# --------------------------------------------------
# Generate every project card
# --------------------------------------------------

if __name__ == "__main__":

    for project in PROJECTS:

        svg = render_project(project)

        filename = project["id"] + ".svg"

        save_card(filename, svg)

    print(
        f"Successfully generated "
        f"{len(PROJECTS)} project cards"
    )
