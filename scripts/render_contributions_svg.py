
import json
from datetime import date, timedelta

from card_theme import *

# ==================================================
# CONTRIBUTION HEATMAP
# ==================================================

W = 840
H = 290

SOURCE = DATA / "contributions.json"

GRID_X = 65
GRID_Y = 130
GRID_WIDTH = 745


# --------------------------------------------------
# Contribution intensity
# --------------------------------------------------

def contribution_level(count):

    if count == 0:
        return 0
    if count <= 5:
        return 1
    if count <= 15:
        return 2
    if count <= 30:
        return 3
    if count <= 50:
        return 4

    return 5


# --------------------------------------------------
# Calendar animation
# --------------------------------------------------

HEATMAP_STYLE = """
@keyframes cell-reveal {

    from {
        opacity: 0;
        transform: translateY(-6px);
    }

    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.cell {
    animation: cell-reveal 0.45s
               cubic-bezier(.2,.8,.2,1) both;
}

@media (prefers-reduced-motion: reduce) {

    .cell {
        animation: none !important;
        opacity: 1 !important;
        transform: none !important;
    }
}
"""


# --------------------------------------------------
# Generate calendar grid
# --------------------------------------------------

def build_calendar(days):

    if not days:
        raise ValueError("Contribution data is empty")

    records = {
        date.fromisoformat(day["date"]): day["count"]
        for day in days
    }

    first = min(records)
    last = max(records)

    # Align the calendar to Sunday.
    offset = (first.weekday() + 1) % 7

    calendar_start = first - timedelta(days=offset)

    total_weeks = (
        (last - calendar_start).days // 7
    ) + 1

    return records, calendar_start, total_weeks


# --------------------------------------------------
# Render complete heatmap
# --------------------------------------------------

def render_contributions(data):

    records, start, weeks = build_calendar(
        data["days"]
    )

    step = min(14, GRID_WIDTH / weeks)
    cell_size = step - 2.5

    total = data["total_contributions"]

    first_date = min(records)
    last_date = max(records)

    date_range = (
        first_date.strftime("%b %Y")
        + " — "
        + last_date.strftime("%b %Y")
    ).upper()

    parts = [f"""

    <style>
        {HEATMAP_STYLE}
    </style>

    <!-- HEADER -->

    <g class="fade">

        <text x="30" y="30"
              font-family="{MONO}"
              font-size="11"
              letter-spacing="2"
              fill="{MUTED}">
            DEVELOPMENT JOURNAL / 002
        </text>

        <text x="810" y="30"
              text-anchor="end"
              font-family="{MONO}"
              font-size="10"
              fill="{FOREST}">
            PUBLIC ACTIVITY
        </text>

        <line x1="30" y1="44"
              x2="810" y2="44"
              stroke="{BORDER}"/>

    </g>


    <!-- MAIN HEADING -->

    <g class="rise"
       style="animation-delay:0.1s">

        <text x="30" y="85"
              font-family="{SERIF}"
              font-size="33"
              fill="{INK}">
            The work behind the work.
        </text>

        <text x="810" y="84"
              text-anchor="end"
              font-family="{SERIF}"
              font-size="36"
              fill="{FOREST}">
            {total:,}
        </text>

        <text x="810" y="101"
              text-anchor="end"
              font-family="{MONO}"
              font-size="9"
              fill="{MUTED}">
            CONTRIBUTIONS
        </text>

    </g>

    """]


    # --------------------------------------------------
    # Weekday labels
    # --------------------------------------------------

    for row, label in [
        (1, "Mon"),
        (3, "Wed"),
        (5, "Fri")
    ]:

        y = GRID_Y + row * step + cell_size * 0.8

        parts.append(f"""

        <text x="30" y="{y:.2f}"
              font-family="{MONO}"
              font-size="9"
              fill="{MUTED}">
            {label}
        </text>

        """)


    # --------------------------------------------------
    # Month labels
    # --------------------------------------------------

    seen_months = set()
    last_label_column = -10

    for day in sorted(records):

        month_key = (day.year, day.month)

        if month_key in seen_months:
            continue

        seen_months.add(month_key)

        column = (day - start).days // 7

        # Avoid overlapping labels.
        if column - last_label_column < 3:
            continue

        x = GRID_X + column * step

        parts.append(f"""

        <text x="{x:.2f}" y="119"
              font-family="{MONO}"
              font-size="10"
              fill="{MUTED}">
            {day.strftime("%b")}
        </text>

        """)

        last_label_column = column


    # --------------------------------------------------
    # Contribution cells
    # --------------------------------------------------

    for day, count in sorted(records.items()):

        position = (day - start).days

        column = position // 7
        row = position % 7

        x = GRID_X + column * step
        y = GRID_Y + row * step

        level = contribution_level(count)

        colour = HEATMAP[level]

        delay = (
            0.25
            + column * 0.018
            + row * 0.035
        )

        parts.append(f"""

        <rect class="cell"
              x="{x:.2f}"
              y="{y:.2f}"
              width="{cell_size:.2f}"
              height="{cell_size:.2f}"
              rx="2"
              fill="{colour}"
              style="animation-delay:{delay:.3f}s">

            <title>
                {day.isoformat()}: {count} contributions
            </title>

        </rect>

        """)


    # --------------------------------------------------
    # Calendar date range
    # --------------------------------------------------

    parts.append(f"""

    <text x="30" y="242"
          font-family="{MONO}"
          font-size="10"
          fill="{MUTED}">
        {date_range}
    </text>

    <text x="663" y="241"
          font-family="{MONO}"
          font-size="9"
          fill="{MUTED}">
        Less
    </text>

    """)


    # --------------------------------------------------
    # Contribution legend
    # --------------------------------------------------

    for index, colour in enumerate(HEATMAP):

        x = 692 + index * 13

        parts.append(f"""

        <rect x="{x}" y="232"
              width="10" height="10"
              rx="2"
              fill="{colour}"/>

        """)


    # --------------------------------------------------
    # Footer
    # --------------------------------------------------

    parts.append(f"""

    <text x="810" y="241"
          text-anchor="end"
          font-family="{MONO}"
          font-size="9"
          fill="{MUTED}">
        More
    </text>

    <line x1="30" y1="256"
          x2="810" y2="256"
          stroke="{BORDER}"/>

    <text x="30" y="276"
          font-family="{MONO}"
          font-size="10"
          fill="{FOREST}">
        CONSISTENCY OVER INTENSITY.
    </text>

    <text x="810" y="276"
          text-anchor="end"
          font-family="{MONO}"
          font-size="10"
          fill="{MUTED}">
        02 — ACTIVITY
    </text>

    """)

    print(f"Calendar weeks: {weeks}")
    print(f"Calendar days: {len(records)}")
    print(f"Total contributions: {total}")

    return svg_card(
        content="".join(parts),
        height=H,
        width=W,
        title=f"GitHub activity — {total} contributions"
    )


# --------------------------------------------------
# Generate SVG
# --------------------------------------------------

if __name__ == "__main__":

    data = json.loads(
        SOURCE.read_text(encoding="utf-8")
    )

    svg = render_contributions(data)

    save_card("contributions.svg", svg)
