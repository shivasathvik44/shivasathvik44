
import json
import math

from datetime import date
from card_theme import *

# ==================================================
# ANIMATED ACTIVITY DASHBOARD
# ==================================================

W = 840
H = 390

SOURCE = DATA / "contributions.json"

FRAMES = 12
COUNT_DURATION = 1.2

# --------------------------------------------------
# Additional animations
# --------------------------------------------------

ACTIVITY_STYLE = """
@keyframes count-frame {
    from { opacity: 1; }
    to   { opacity: 0; }
}

@keyframes count-final {
    from { opacity: 0; }
    to   { opacity: 1; }
}

.count-frame {
    opacity: 0;
}

.count-final {
    opacity: 1;
}

@media (prefers-reduced-motion: reduce) {

    .count-frame {
        animation: none !important;
        opacity: 0 !important;
    }

    .count-final {
        animation: none !important;
        opacity: 1 !important;
    }
}
"""


# --------------------------------------------------
# Format numbers
# --------------------------------------------------

def format_number(value, original):

    if isinstance(original, float):
        return f"{value:,.1f}"

    return f"{round(value):,}"


# --------------------------------------------------
# Animated numerical counter
# --------------------------------------------------

def animated_counter(x, y, value, delay):

    parts = []

    frame_duration = COUNT_DURATION / FRAMES

    for frame in range(FRAMES):

        progress = frame / FRAMES

        eased = 1 - (1 - progress) ** 3

        number = value * eased

        start = delay + frame * frame_duration

        parts.append(f"""
        <text class="count-frame"
              x="{x}" y="{y}"
              font-family="{SERIF}"
              font-size="39"
              fill="{FOREST}"
              style="animation:count-frame
                     {frame_duration:.3f}s
                     steps(1,end)
                     {start:.3f}s">
            {format_number(number, value)}
        </text>
        """)

    # Final value remains visible permanently.

    end = delay + COUNT_DURATION

    parts.append(f"""
    <text class="count-final"
          x="{x}" y="{y}"
          font-family="{SERIF}"
          font-size="39"
          fill="{FOREST}"
          style="animation:count-final
                 {end:.3f}s steps(1,end) both">
        {format_number(value, value)}
    </text>
    """)

    return "".join(parts)


# --------------------------------------------------
# Main activity renderer
# --------------------------------------------------

def render_activity(data):

    metrics = [

        (
            "CONTRIBUTIONS",
            data["total_contributions"]
        ),

        (
            "ACTIVE DAYS",
            data["active_days"]
        ),

        (
            "LONGEST STREAK",
            data["longest_streak"]["length"]
        ),

        (
            "AVG / ACTIVE DAY",
            data["avg_per_active_day"]
        ),
    ]

    parts = [f"""

    <style>
        {ACTIVITY_STYLE}
    </style>

    <!-- HEADER -->

    <g class="fade">

        <text x="30" y="30"
              font-family="{MONO}"
              font-size="11"
              letter-spacing="2"
              fill="{MUTED}">
            DEVELOPMENT JOURNAL / 003
        </text>

        <text x="810" y="30"
              text-anchor="end"
              font-family="{MONO}"
              font-size="10"
              fill="{FOREST}">
            ACTIVITY IN NUMBERS
        </text>

        <line x1="30" y1="45"
              x2="810" y2="45"
              stroke="{BORDER}"/>

    </g>

    <!-- HEADING -->

    <text class="rise"
          x="30" y="86"
          font-family="{SERIF}"
          font-size="35"
          fill="{INK}"
          style="animation-delay:0.1s">
        Building in public.
    </text>

    """]


    # --------------------------------------------------
    # Statistic tiles
    # --------------------------------------------------

    for index, (label, value) in enumerate(metrics):

        x = 30 + index * 198
        delay = 0.2 + index * 0.15

        counter = animated_counter(
            x=x + 14,
            y=149,
            value=value,
            delay=delay + 0.25
        )

        parts.append(f"""

        <g class="rise"
           style="animation-delay:{delay:.2f}s">

            <rect x="{x}" y="105"
                  width="186" height="82"
                  rx="6"
                  fill="{SURFACE}"
                  stroke="{BORDER}"/>

            {counter}

            <text x="{x + 14}" y="172"
                  font-family="{MONO}"
                  font-size="10"
                  fill="{MUTED}">
                {label}
            </text>

        </g>

        """)


    # --------------------------------------------------
    # Monthly chart
    # --------------------------------------------------

    monthly = data["monthly"]

    if not monthly:
        raise ValueError("Monthly contribution data is empty")

    plot_left = 60
    plot_right = 810

    plot_top = 237
    plot_bottom = 327

    plot_height = plot_bottom - plot_top

    peak = max(item["total"] for item in monthly)

    # Automatically calculate a readable axis scale.

    raw_interval = max(peak / 3, 1)

    magnitude = 10 ** math.floor(
        math.log10(raw_interval)
    )

    interval = next(
        multiplier * magnitude
        for multiplier in (1, 2, 5, 10)
        if multiplier * magnitude >= raw_interval
    )

    interval = max(1, int(interval))
    axis_max = interval * 3

    slot = (plot_right - plot_left) / len(monthly)

    bar_width = slot * 0.66

    parts.append(f"""

    <text x="30" y="217"
          font-family="{MONO}"
          font-size="11"
          fill="{MUTED}">
        MONTHLY CONTRIBUTIONS
    </text>

    """)


    # --------------------------------------------------
    # Chart gridlines and axis labels
    # --------------------------------------------------

    for index in range(4):

        tick = index * interval

        y = plot_bottom - (
            tick / axis_max
        ) * plot_height

        parts.append(f"""

        <line x1="{plot_left}" y1="{y:.2f}"
              x2="{plot_right}" y2="{y:.2f}"
              stroke="{BORDER}"
              stroke-dasharray="3 4"/>

        <text x="49" y="{y + 3:.2f}"
              text-anchor="end"
              font-family="{MONO}"
              font-size="9"
              fill="{MUTED}">
            {tick}
        </text>

        """)


    # --------------------------------------------------
    # Animated monthly bars
    # --------------------------------------------------

    for index, item in enumerate(monthly):

        value = item["total"]

        month = date.fromisoformat(
            item["month"] + "-01"
        )

        label = month.strftime("%b")

        # Include year at both ends of the chart.

        if index == 0 or index == len(monthly) - 1:
            label = month.strftime("%b '%y")

        height = (
            value / axis_max
        ) * plot_height

        x = plot_left + index * slot + (
            slot - bar_width
        ) / 2

        y = plot_bottom - height

        centre = x + bar_width / 2

        colour = (
            FOREST if value == peak
            else "#A3C0AA"
        )

        delay = 1 + index * 0.07

        if value > 0:

            parts.append(f"""

            <rect class="bar"
                  x="{x:.2f}"
                  y="{y:.2f}"
                  width="{bar_width:.2f}"
                  height="{height:.2f}"
                  rx="3"
                  fill="{colour}"
                  style="animation-delay:{delay:.2f}s">

                <title>
                    {month.strftime("%B %Y")}:
                    {value} contributions
                </title>

            </rect>

            <text class="fade"
                  x="{centre:.2f}"
                  y="{y - 7:.2f}"
                  text-anchor="middle"
                  font-family="{MONO}"
                  font-size="9"
                  fill="{FOREST}"
                  style="animation-delay:{delay + 0.8:.2f}s">
                {value}
            </text>

            """)

        parts.append(f"""

        <text x="{centre:.2f}" y="345"
              text-anchor="middle"
              font-family="{MONO}"
              font-size="9"
              fill="{MUTED}">
            {label}
        </text>

        """)


    # --------------------------------------------------
    # Footer
    # --------------------------------------------------

    parts.append(f"""

    <line x1="30" y1="360"
          x2="810" y2="360"
          stroke="{BORDER}"/>

    <text x="30" y="378"
          font-family="{MONO}"
          font-size="10"
          fill="{FOREST}">
        SMALL STEPS. COMPOUNDING PROGRESS.
    </text>

    <text x="810" y="378"
          text-anchor="end"
          font-family="{MONO}"
          font-size="10"
          fill="{MUTED}">
        03 — STATISTICS
    </text>

    """)

    print(f"Statistics tiles: {len(metrics)}")
    print(f"Monthly records: {len(monthly)}")
    print(f"Peak monthly contributions: {peak}")

    return svg_card(
        content="".join(parts),
        height=H,
        width=W,
        title="GitHub activity statistics"
    )


# --------------------------------------------------
# Generate SVG
# --------------------------------------------------

if __name__ == "__main__":

    data = json.loads(
        SOURCE.read_text(encoding="utf-8")
    )

    svg = render_activity(data)

    save_card("activity.svg", svg)
