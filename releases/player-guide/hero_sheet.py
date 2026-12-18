"""Render a one-page Speed hero reference from the existing offline field guide."""

import argparse
import json
import re
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[2]
WIDTH, HEIGHT = A4
LEFT, RIGHT = 32, WIDTH - 32
INK = "#142F28"
FOREST = "#123F34"
ACCENT = "#954619"
SUBTLE = "#465D54"
LINE = "#CAD8D0"
PAPER = "#FFFEFA"
HEADER = "#F8F5E9"
SANS = "Helvetica"
BOLD = "Helvetica-Bold"
BOOK = "Times-Roman"


def read_guide(path):
    source = path.read_text(encoding="utf-8")
    payload, = re.findall(r"^const guide = (.+);$", source, re.MULTILINE)
    data = json.loads(payload)
    tiers = data["tiers"]
    if [row["kills"] for row in tiers] != [0, 200, 400, 600, 800, 1000, 1500, 2000, 2501, 3001, 3500, 5000]:
        raise ValueError("Review hero unlocks before printing this version")
    if tiers[-1]["seconds"] != [4, 6] or tiers[6]["seconds"] != [3] or tiers[7]["seconds"] != [5]:
        raise ValueError("Update the timing notes for the revised hero rules")
    return data["speed"], tiers


def draw(destination, version, tiers):
    canvas = Canvas(str(destination) if isinstance(destination, Path) else destination,
                    pagesize=A4, invariant=1, pageCompression=1)
    canvas.setTitle(f"CBA Speed Rush v{version} | Hero tiers")
    canvas.setAuthor("CBA Field Guide")
    canvas.setCreator("CBA Field Guide")
    canvas.setSubject("Personal kills, hero arrivals, attack types and team controls")

    def text(x, y, value, *, font=SANS, size=11, ink=INK, align="left", span=None):
        width = stringWidth(value, font, size)
        if span and width > span:
            raise ValueError(f"Text exceeds column by {width - span:.1f} pt: {value}")
        start = x if align == "left" else x - width
        assert 0 <= start and start + width <= WIDTH and 0 < y < HEIGHT
        canvas.setFont(font, size)
        canvas.setFillColor(HexColor(ink))
        canvas.drawString(start, HEIGHT - y, value)

    def band(top, height, color):
        canvas.setFillColor(HexColor(color))
        canvas.rect(LEFT, HEIGHT - top - height, RIGHT - LEFT, height, fill=1, stroke=0)

    def rule(y, color=LINE, weight=0.55):
        canvas.setStrokeColor(HexColor(color))
        canvas.setLineWidth(weight)
        canvas.line(LEFT, HEIGHT - y, RIGHT, HEIGHT - y)

    # Simple battlements identify the Castle game mode without external art.
    canvas.setFillColor(HexColor(FOREST))
    canvas.rect(LEFT, HEIGHT - 43, 18, 10, fill=1, stroke=0)
    for offset in (0, 7, 14):
        canvas.rect(LEFT + offset, HEIGHT - 33, 4, 4, fill=1, stroke=0)
    canvas.setFillColor(HexColor(PAPER))
    canvas.rect(LEFT + 7, HEIGHT - 43, 4, 4, fill=1, stroke=0)
    text(LEFT + 27, 41, "CBA   /   SPEED RUSH", font=BOLD, size=10, ink=FOREST)
    text(RIGHT, 41, f"FIELD GUIDE     /     v{version}", font=BOLD, size=9.5, ink=SUBTLE, align="right")
    rule(55, FOREST, 1.1)
    text(LEFT, 92, "Hero tiers", font=BOOK, size=37)
    text(LEFT, 115, "Your kills unlock new heroes. Only new arrivals receive the tier bonus.", size=12)
    fields = (
        ("KILLS", LEFT + 10, 82, "left"), ("HERO", 143, 117, "left"), ("ARRIVAL", 270, 76, "left"),
        ("HP", 385, 29, "right"), ("ATTACK", 475, 72, "right"), ("RANGE", RIGHT - 10, 56, "right"),
    )
    band(132, 25, FOREST)
    for title, x, span, align in fields:
        text(x, 149, title, ink=HEADER, font=BOLD, size=9.2, span=span, align=align)
    for index, row in enumerate(tiers):
        top = 157 + 30 * index
        if index % 2 == 0:
            band(top, 30, "#F0F5F1")
        if index in (5, 7, 9, 11):
            rule(top, "#91AB9D", 0.75)
        name = "Starting Khan" if index == 0 else row["name"]
        cadence = "At start" if not row["seconds"] else " + ".join(f"{n}s" for n in row["seconds"])
        hp, attack, reach = row["stats"].split(" · ")
        values = (
            row["band"].replace("–", "-"), name, cadence, hp.removesuffix(" HP"), attack,
            "Close" if reach == "close combat" else reach.removesuffix(" range"),
        )
        for col, (value, (_, x, span, align)) in enumerate(zip(values, fields, strict=True)):
            text(x, top + 19.1, value, ink=ACCENT if col == 0 else INK, span=span, align=align,
                 font=BOLD if col < 2 else SANS, size=10.9 if col == 0 else 11.4)
    rule(517, FOREST, 0.95)
    text(LEFT, 535, "Intervals are in game seconds. Stats include tier bonuses before other upgrades.",
         size=10.4, ink=SUBTLE, span=RIGHT - LEFT)
    text(LEFT, 550, "Charles and Harald deal melee damage at range. Theodoric fights up close.", ink=SUBTLE,
         size=10.4, span=RIGHT - LEFT)

    text(LEFT, 585, "Timing a team push", font=BOOK, size=24)
    notes = [
        ("Starting Khan", "Only your original commander gains 5 HP and 3 pierce attack every 8 seconds",
         "while alive. Keep him behind your Castle troops during a push."),
        ("At 2,000 kills", "Super Khans hit harder, but the timer slows from 3 to 5 seconds.",
         "Protect the group until your allies are ready to move."),
        ("At 5,000 kills", "One pad produces a hero every 4 seconds, the other every 6 seconds.",
         "With clear pads and enough population space, you can get 25 in a game minute."),
        ("White King", "Select your white King to check your next Castle wave, military space and kills",
         "to the next age and hero. Deselect for 3 seconds before checking again."),
        ("Penguin & Sheep", "Move the Penguin onto snow to pause heroes or onto the road to resume.",
         "Keep the Sheep on HOLD to gather several waves before pushing together."),
    ]
    for index, (topic, first, second) in enumerate(notes):
        y = 609 + index * 40
        text(LEFT, y, topic, font=BOLD, ink=FOREST, size=10.8, span=102)
        for line, content in enumerate((first, second)):
            text(143, y + 14 * line, content, size=10.8, span=RIGHT - 143)
    rule(799)
    text(LEFT, 816, "CBA HERO   /   4v4", font=BOLD, ink=SUBTLE, size=9)
    text(RIGHT, 816, f"RA Speed v{version}    /    Definitive Set    /    1 of 1", ink=SUBTLE, size=9,
         align="right")
    canvas.showPage()
    canvas.save()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--guide", type=Path, default=ROOT / "dist" / "CBA-Player-Guide.html")
    parser.add_argument("--out", type=Path, default=ROOT / "output/pdf")
    args = parser.parse_args()
    version, tiers = read_guide(args.guide)
    args.out.mkdir(exist_ok=True, parents=True)
    output = args.out / f"CBA-Speed-Rush-Hero-Tiers-v{version}.pdf"
    draw(output, version, tiers)
    print(output)


if __name__ == "__main__":
    main()
