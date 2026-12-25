# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Add portable Paper, Black and White palettes to authored SVGs without changing their drawing.

Paper is selected by the color scheme of the <img>. Black and White are selected by the
fragment that marp/plugin.mjs adds to the figure's URL (figs/x.svg#jinno-black).
"""
import argparse
import colorsys
from pathlib import Path
import re
from xml.etree import ElementTree

# Authored accent, ink, wash and rule colors. Status green/orange and product art
# use separate roles. Accent colors are not selected by a hue threshold.
PAPER = {
    "#4a8399": "#78549e", "#28677d": "#70458e", "#2f6273": "#56346f",
    "#1c4858": "#492b60", "#345c6b": "#594064", "#16323c": "#38253e",
    "#0b8f8c": "#8654a1", "#8fd3c6": "#d9b2e6",
    "#edf4f6": "#eee6f6", "#e7eff2": "#e9dff0", "#e3ebee": "#e5d9ed",
    "#e5edef": "#ede4f2", "#c9dde3": "#cfbcd9", "#bcd3db": "#c5afd2",
    "#d5e3e8": "#d8c8e3", "#dfeaee": "#e3d6eb", "#d3e1e6": "#d7c4e1",
    "#e9f0f3": "#eee6f3", "#e5edf0": "#ece2f0", "#e6edf3": "#eae3f3",
    "#232f3e": "#342a3c", "#545b64": "#64586d", "#3a3f44": "#42344c",
    "#5f6b76": "#70647a", "#3d444b": "#514458", "#69727a": "#756a7c",
    "#c9d0d5": "#d1c6d8", "#b9c0c6": "#c3b7ca", "#dde3e6": "#e3dce7",
    "#f4f5f7": "#f3eff6", "#f5f5f5": "#f5f1f6", "#d8dce0": "#ddd3e3",
    "#c6d1d6": "#d0c4d9", "#9aa6b0": "#a399ad", "#e3e7ea": "#e8e0ed",
    "#a9b0b6": "#b3a8bc", "#b5bbc0": "#bfb6c6", "#1f2328": "#332c39",
    "#293135": "#3b2d45", "#556166": "#675a70", "#48595e": "#654576",
    "#69767a": "#71657b", "#b9c2c4": "#c9bad3", "#c4cccd": "#cfc1d6",
    "#f4f5f5": "#f4eff6", "#e5e9e9": "#e7dfed", "#343a40": "#42334b",
}
PROPERTIES = ("fill", "stroke", "color", "stop-color", "flood-color")
STYLE = re.compile(rb'\n<style (?:id="jinno-(?:black|white)" )?data-jinno-palette="(?:dark|light|black|white)"[^>]*>.*?</style>\n', re.S)

# Monochrome themes. Roles are (Black, White); green, orange and violet keep their meaning.
MONO = {}
for pair, sources in {
    ("#ffffff", "#000000"): "#4a8399 #28677d #2f6273 #1c4858 #345c6b #16323c #0b8f8c #48595e "
                            "#232f3e #3a3f44 #3d444b #1f2328 #293135 #343a40",
    ("#b4b4b9", "#5a5a5f"): "#545b64 #5f6b76 #69727a #556166 #69767a",
    ("#7c7c82", "#a0a0a5"): "#9aa6b0 #a9b0b6 #b5bbc0 #b9c0c6 #b9c2c4 #c4cccd #c6d1d6 #c9d0d5",
    ("#3a3a3c", "#d9d9dd"): "#c9dde3 #bcd3db #d5e3e8 #dfeaee #d3e1e6 #d8dce0 #dde3e6 #e3e7ea",
    ("#2b2b2d", "#ececef"): "#edf4f6 #e7eff2 #e3ebee #e5edef #e9f0f3 #e5edf0 #e6edf3 #e5e9e9",
    ("#1f1f21", "#f3f3f5"): "#f4f5f7 #f5f5f5 #f4f5f5",
}.items():
    for source in sources.split():
        MONO[source] = pair
BLACK_ROLES = {
    "#2e8b6f": "#7cc9ac", "#1f6b54": "#a5dcc7", "#247458": "#a5dcc7",
    "#c2703d": "#e79a6b", "#9a5428": "#f0b592", "#a85327": "#f0b592",
    "#6f5ba6": "#b3a3e0", "#54448a": "#c9bdec",
}
NAMES = {"white": "#ffffff", "black": "#000000"}


def rgb(value):
    """Return #rrggbb for the plain paints used in authored figures, or None."""
    value = NAMES.get(value, value)
    if re.fullmatch(r"#[0-9a-f]{3}", value):
        value = "#" + "".join(c * 2 for c in value[1:])
    return value if re.fullmatch(r"#[0-9a-f]{6}", value) else None


def black(value):
    """Every authored paint needs a dark-stock counterpart, including one-off colors."""
    color = rgb(value)
    if color is None:
        return None
    if color in MONO:
        return MONO[color][0]
    if color in BLACK_ROLES:
        return BLACK_ROLES[color]
    if color == "#ffffff":
        return "#000000"
    h, light, sat = colorsys.rgb_to_hls(*(int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)))
    # Pale washes become dim surfaces; saturated mid-tones stay readable on black.
    light, sat = (max(1 - light, .12), sat * .4) if light > .8 else (max(1 - light, .62), sat)
    return "#" + "".join(f"{round(c * 255):02x}" for c in colorsys.hls_to_rgb(h, light, sat))


def white(value):
    color = rgb(value)
    return MONO[color][1] if color in MONO else None


def adaptive_svg(data):
    """Keep original SVG bytes, adding only selectors for paint actually used."""
    original = STYLE.sub(b"", data)
    root = ElementTree.fromstring(original)
    paints = set()

    def visit(node):
        tag = node.tag.rsplit("}", 1)[-1]
        if (node is not root and tag in ("svg", "image")) or "data-fixed-color" in node.attrib:
            return
        for prop in PROPERTIES:
            value = node.get(prop, "").lower()
            if value:
                paints.add((prop, value))
        for child in node:
            visit(child)

    visit(root)
    canvas = first_canvas(root)
    blocks = [(b'data-jinno-palette="dark" media="(prefers-color-scheme: dark)"',
               palette_rules(root, paints, PAPER.get, ":root", canvas, STOCK))]
    for name, convert, stock in (("black", black, "#000000"), ("white", white, "#ffffff")):
        selected = f":root:has(#jinno-{name}:target)"
        rules = palette_rules(root, paints, convert, selected, canvas, stock)
        if name == "black" and not root.get("fill"):
            # SVG text and shapes without a fill are black by default.
            rules.append(f"{selected} {{ fill: #ffffff }}")
        blocks.append((f'id="jinno-{name}" data-jinno-palette="{name}"'.encode(), rules))
    style = b"".join(b"\n<style " + attrs + b">\n" + "\n".join(rules).encode() + b"\n</style>\n"
                     for attrs, rules in blocks if rules)
    if not style:
        return original
    end = original.rindex(b"</svg>")
    return original[:end] + style + original[end:]


def palette_rules(root, paints, convert, selected, canvas, stock):
    rules = []
    guard = ':not(svg svg, svg svg *, [data-fixed-color], [data-fixed-color] *)'
    for prop, value in sorted(paints):
        color = convert(value)
        if color is None or color == rgb(value):
            continue
        selector = f'[{prop}="{value}" i]'
        selectors = f'{selected} {selector}{guard}'
        if root.get(prop, "").lower() == value:
            selectors += f', {selected}{selector}'
        rules.append(f'{selectors} {{ {prop}: {color} }}')
    # Extend the slide stock behind a figure. Paper and White keep white cards and icons white.
    if canvas is not None and stock != "#ffffff":
        rules.append(f'{selected} > rect:first-of-type[fill="{canvas.get("fill")}" i] {{ fill: {stock} }}')
    return rules


STOCK = "#fcfafd"


def first_canvas(root):
    viewbox = root.get("viewBox", "").replace(",", " ").split()
    if len(viewbox) != 4 or "data-fixed-color" in root.attrib:
        return None
    rect = root.find("{*}rect")
    if rect is None or rect.get("fill", "").lower() not in {"white", "#fff", "#ffffff"}:
        return None
    if "data-fixed-color" in rect.attrib or "transform" in rect.attrib:
        return None
    try:
        bounds = [float(rect.get(key, "0")) for key in ("x", "y", "width", "height")]
        if bounds == [float(v) for v in viewbox]:
            return rect
    except ValueError:
        pass
    return None


def prepare(directory):
    for file in sorted(directory.rglob("*.svg")):
        before = file.read_bytes()
        after = adaptive_svg(before)
        if before != after:
            file.write_bytes(after)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="folder of authored SVG figures")
    prepare(parser.parse_args().directory)
