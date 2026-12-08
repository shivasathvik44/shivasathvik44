
import re

from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "fonts"

FONTS.mkdir(exist_ok=True)

FAMILIES = [
    ("Instrument Serif:ital@0", "instrument-serif.woff2"),
    ("Instrument Serif:ital@1", "instrument-serif-italic.woff2"),
    ("Geist:wght@400", "geist.woff2"),
    ("JetBrains Mono:wght@400", "jetbrains-mono.woff2"),
]

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)


def download(url):

    request = Request(
        url,
        headers={"User-Agent": USER_AGENT}
    )

    with urlopen(request, timeout=30) as response:
        return response.read()


for family, filename in FAMILIES:

    query = urlencode({"family": family})

    css_url = (
        "https://fonts.googleapis.com/css2?"
        + query
    )

    css = download(css_url).decode("utf-8")

    match = re.search(
        r"/\*\s*latin\s*\*/\s*@font-face\s*\{([^}]+)\}",
        css
    )

    if not match:
        raise RuntimeError(
            f"Latin font subset not found: {family}"
        )

    font_url = re.search(
        r"url\(([^)]+)\)",
        match.group(1)
    ).group(1).strip("'\"")

    font_data = download(font_url)

    if not font_data.startswith(b"wOF2"):
        raise ValueError(f"Invalid WOFF2: {filename}")

    path = FONTS / filename

    path.write_bytes(font_data)

    print(
        f"Downloaded: {filename} "
        f"({len(font_data) / 1024:.1f} KB)"
    )


# Preserve font licenses.

for family in [
    "instrumentserif",
    "geist",
    "jetbrainsmono"
]:

    url = (
        "https://raw.githubusercontent.com/"
        "google/fonts/main/ofl/"
        f"{family}/OFL.txt"
    )

    path = FONTS / f"{family}-LICENSE.txt"

    path.write_bytes(download(url))

    print(f"Saved: {path.name}")

print("\nAll profile fonts downloaded successfully")
