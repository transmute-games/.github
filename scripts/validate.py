"""Check the profile's local links, SVGs, and brand image exports."""

from html.parser import HTMLParser
from pathlib import Path
import re
import struct
import subprocess
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parent.parent

# Expected dimensions and size budget in megabytes for each exported image.
IMAGES = {
    "avatar.png": ((960, 960), 1),
    "banner.gif": ((1600, 888), 3),
    "banner.png": ((1600, 888), 1),
    "social-preview.png": ((1280, 640), 1),
}


class ImageLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if value and name in {"src", "srcset", "href"}:
                self.paths.append(value)


def image_dimensions(path):
    header = path.read_bytes()[:24]
    if path.suffix == ".gif" and header[:6] == b"GIF89a" and len(header) == 24:
        return struct.unpack("<HH", header[6:10])
    if path.suffix == ".png" and header[:8] == b"\x89PNG\r\n\x1a\n" and len(header) == 24:
        return struct.unpack(">II", header[16:24])
    raise ValueError(f"{path.name}: invalid image header")


def validate():
    subprocess.run(["git", "diff", "--check", "origin/main...HEAD"], cwd=ROOT, check=True)
    subprocess.run(["git", "diff", "--check", "HEAD"], cwd=ROOT, check=True)
    for path in ROOT.rglob("*.md"):
        if ".git" in path.parts or ".flox" in path.parts:
            continue
        content = path.read_text()
        links = ImageLinks()
        links.feed(content)
        links.paths.extend(re.findall(r"\]\(([^)]+)\)", content))
        for link in links.paths:
            target = urlsplit(link)
            if target.scheme or target.netloc or not target.path:
                continue
            destination = (path.parent / unquote(target.path)).resolve()
            if not destination.is_relative_to(ROOT) or not destination.is_file():
                raise ValueError(f"{path.relative_to(ROOT)}: broken local link {link}")

    brand = ROOT / "assets/brand"
    for path in brand.rglob("*.svg"):
        document = ET.parse(path)
        if document.getroot().tag != "{http://www.w3.org/2000/svg}svg":
            raise ValueError(f"{path.name}: invalid SVG root")
        for node in document.iter():
            for key, value in node.attrib.items():
                if key.endswith("href") and not value.startswith(("data:", "#")):
                    raise ValueError(f"{path.name}: external SVG dependency")

    for name, (expected, megabytes) in IMAGES.items():
        path = brand / name
        dimensions = image_dimensions(path)
        if dimensions != expected:
            raise ValueError(f"{name}: expected {expected}, found {dimensions}")
        if path.stat().st_size > megabytes * 1_000_000:
            raise ValueError(f"{name}: exceeds the {megabytes} MB asset budget")
    print("PASS: profile links, self-contained SVGs, image dimensions, and size budgets")


if __name__ == "__main__":
    validate()
