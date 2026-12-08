
import subprocess
import sys
import xml.etree.ElementTree as ET

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
CARDS = ROOT / "cards"

RENDERERS = [
    "render_hero_svg.py",
    "render_identity_svg.py",
    "render_projects_svg.py",
    "render_contributions_svg.py",
    "render_activity_svg.py",
]

EXPECTED_CARDS = [
    "hero.svg",
    "identity.svg",
    "vaultsync.svg",
    "sentinelforge.svg",
    "url-pd.svg",
    "cybershield.svg",
    "afow.svg",
    "contributions.svg",
    "activity.svg",
]


def render_all():

    print("=" * 50)
    print("SHIVA SATHVIK — PROFILE CARD GENERATOR")
    print("=" * 50)

    for renderer in RENDERERS:

        print(f"\nRunning: {renderer}", flush=True)

        subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / renderer)
            ],
            cwd=ROOT,
            check=True
        )

    print("\nValidating generated SVG files...\n")

    for filename in EXPECTED_CARDS:

        path = CARDS / filename

        if not path.is_file():
            raise FileNotFoundError(path)

        root = ET.parse(path).getroot()

        if root.tag != "{http://www.w3.org/2000/svg}svg":
            raise ValueError(f"Invalid SVG: {filename}")

        print(
            f"PASS: {filename:<22}"
            f"{path.stat().st_size / 1024:.1f} KB"
        )

    total_size = sum(
        (CARDS / filename).stat().st_size
        for filename in EXPECTED_CARDS
    )

    print("\n" + "=" * 50)
    print(f"Cards generated: {len(EXPECTED_CARDS)}")
    print(f"Total size: {total_size / 1024:.1f} KB")
    print("All profile cards generated successfully")
    print("=" * 50)


if __name__ == "__main__":

    render_all()
