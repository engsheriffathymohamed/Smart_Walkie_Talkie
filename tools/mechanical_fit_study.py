"""Smart Walkie-Talkie V1.0 - preliminary mechanical fit study.

Checks that the planned placement regions fit a 60 x 100 mm board without
overlapping, on the front and on the back, and draws the placement plan.

Coordinates: millimetres, origin at the top-left board corner seen from the
FRONT, X to the right, Y down. Back-side parts use the same coordinates
(seen through the board), so a through-hole part blocks both sides.

Sizes marked "KiCad" are courtyards read from the installed KiCad 10
footprints. Sizes marked "datasheet" are reported datasheet dimensions that
still need a first-hand check when the footprint is drawn.

Designer: SHERIF FATHY
"""
from itertools import combinations
from pathlib import Path
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

BOARD_WIDTH = 60.0
BOARD_HEIGHT = 100.0
CORNER_RADIUS = 3.0
HOLE_KEEPOUT_RADIUS = 3.0  # M3 pan head 5.5 mm plus tolerance
SPEAKER = {"center": (30.0, 76.0), "diameter": 40.0}
MOUNTING_HOLES = [(4.0, 4.0), (56.0, 4.0), (4.0, 96.0), (56.0, 96.0)]

# name: (x0, y0, x1, y1, side, blocks_both_sides, colour, size source)
REGIONS = {
    "J1 SMA edge": (7.9, 0.0, 16.1, 5.0, "front", True, "#d9534f", "KiCad Samtec SMA-J-P-H-ST-EM1, 8.2 wide"),
    "RV1 volume + switch": (24.8, 0.0, 35.2, 9.0, "front", True, "#f0ad4e", "KiCad Alps RK097 horizontal with switch"),
    "U2 SA818S RF module": (2.0, 9.0, 21.0, 44.6, "front", False, "#d9534f", "datasheet 35.6 x 19 x 3.2"),
    "DS1 OLED 0.96in": (23.0, 11.0, 50.5, 39.0, "front", False, "#5bc0de", "typical module 27.3 x 27.8, SMD socket"),
    "SW1 PTT (side)": (55.0, 15.0, 60.0, 23.0, "front", False, "#f0ad4e", "side-push SMD tact switch"),
    "MK1 mic": (53.0, 29.0, 58.0, 34.0, "front", False, "#5cb85c", "4 mm SMD electret"),
    "Mic preamp": (51.5, 36.0, 59.0, 45.5, "front", False, "#5cb85c", "MAX4466 SC70-5 + passives"),
    "Status LEDs": (24.0, 40.5, 46.0, 43.0, "front", False, "#bbbbbb", "4 x 0603 LED"),
    "SW2 CH-": (7.0, 46.6, 17.1, 53.4, "front", False, "#f0ad4e", "KiCad PTS645 SMD courtyard"),
    "SW3 MENU": (24.95, 46.6, 35.05, 53.4, "front", False, "#f0ad4e", "KiCad PTS645 SMD courtyard"),
    "SW4 CH+": (42.9, 46.6, 53.0, 53.4, "front", False, "#f0ad4e", "KiCad PTS645 SMD courtyard"),
    "J4 speaker": (2.0, 80.0, 9.0, 88.0, "front", False, "#9370db", "JST PH 2-pin SMD"),
    "Audio amp": (10.0, 86.0, 22.0, 97.0, "front", False, "#9370db", "PAM8302A + passives, max 2 mm tall"),
    "Charge LEDs": (40.0, 94.0, 48.0, 97.0, "front", False, "#bbbbbb", "2 x 0603 LED"),
    "BT1 18650 holder": (36.8, 10.5, 59.3, 89.0, "back", False, "#337ab7", "KiCad MPD BK-18650-PC2, 78.5 x 22.5, THT"),
    "U1 ESP32-S3-WROOM-1": (0.0, 58.0, 25.5, 76.0, "back", False, "#5bc0de", "datasheet 18 x 25.5, antenna at left edge"),
    "J2 USB-C": (24.7, 90.6, 35.3, 100.0, "back", False, "#f0ad4e", "KiCad HRO TYPE-C-31-M-12"),
    "Charger BQ24074": (8.0, 79.0, 23.5, 89.5, "back", False, "#8a6d3b", "VQFN-16 3x3 + passives"),
    "3V3 buck-boost": (8.0, 90.0, 23.5, 99.0, "back", False, "#8a6d3b", "TPS63001 + 2.2 uH + caps"),
    "USB ESD + fuse": (25.0, 80.0, 36.0, 90.0, "back", False, "#8a6d3b", "USBLC6-2SC6, PTC, TVS"),
    "Battery protection + gauge": (26.5, 58.0, 36.0, 78.5, "back", False, "#8a6d3b", "DW01A, FS8205A, reverse FET, MAX17048"),
    "BOOT / RESET": (26.0, 46.0, 36.0, 56.0, "back", False, "#f0ad4e", "2 x small SMD tact"),
    "Debug header": (2.0, 46.0, 14.0, 56.0, "back", False, "#bbbbbb", "UART 1x4"),
    "Test points + RF bulk caps": (2.0, 12.0, 34.0, 44.0, "back", False, "#dddddd", "17 test pads"),
}

# Copper-free strip under the ESP32 PCB antenna, all layers.
ANTENNA_KEEPOUT = (0.0, 56.0, 7.0, 78.0)

# The holder sits on the back, but its two solder pins and its two 3.2 mm
# locating holes go through the board (positions from the KiCad footprint:
# pins 72.9 mm apart, holes 8.445 and 64.055 mm from pin 1).
HOLDER_PIN_1 = (48.05, 13.48)
THROUGH_FEATURES = {
    "BT1 pin 1 (+)": (HOLDER_PIN_1[0], HOLDER_PIN_1[1], 2.0),
    "BT1 hole A": (HOLDER_PIN_1[0], HOLDER_PIN_1[1] + 8.445, 2.0),
    "BT1 hole B": (HOLDER_PIN_1[0], HOLDER_PIN_1[1] + 64.055, 2.0),
    "BT1 pin 2 (-)": (HOLDER_PIN_1[0], HOLDER_PIN_1[1] + 72.9, 2.0),
}
# Parts that stand above the board on a socket: a pin end or hole may sit below them.
RAISED_PARTS = {"DS1 OLED 0.96in"}


def overlap(first, second):
    width = min(first[2], second[2]) - max(first[0], second[0])
    height = min(first[3], second[3]) - max(first[1], second[1])
    return round(width * height, 2) if width > 0.01 and height > 0.01 else 0.0


def circle_hits_rect(center, radius, rect):
    nearest_x = min(max(center[0], rect[0]), rect[2])
    nearest_y = min(max(center[1], rect[1]), rect[3])
    return (nearest_x - center[0]) ** 2 + (nearest_y - center[1]) ** 2 < radius ** 2 - 1e-6


def run_checks():
    findings = []
    for (name_a, a), (name_b, b) in combinations(REGIONS.items(), 2):
        share_a_side = a[4] == b[4] or a[5] or b[5]
        area = overlap(a, b)
        if share_a_side and area:
            findings.append(f"OVERLAP {name_a} / {name_b}: {area} mm2")
    for name, region in REGIONS.items():
        if region[0] < 0 or region[1] < 0 or region[2] > BOARD_WIDTH or region[3] > BOARD_HEIGHT:
            findings.append(f"OUTSIDE BOARD {name}")
        for hole in MOUNTING_HOLES:
            if circle_hits_rect(hole, HOLE_KEEPOUT_RADIUS, region):
                findings.append(f"MOUNTING HOLE {hole} / {name}")
        if name != "U1 ESP32-S3-WROOM-1" and overlap(region, ANTENNA_KEEPOUT):
            findings.append(f"ANTENNA KEEPOUT / {name}")
        for feature_name, (x, y, radius) in THROUGH_FEATURES.items():
            if name == "BT1 18650 holder" or not circle_hits_rect((x, y), radius, region):
                continue
            if name in RAISED_PARTS:
                findings.append(f"NOTE {feature_name} is under raised part {name}: needs 3 mm standoff and insulation")
            else:
                findings.append(f"THROUGH-HOLE {feature_name} / {name}")
    return findings


def draw(side, axis):
    axis.add_patch(FancyBboxPatch(
        (0, 0), BOARD_WIDTH, BOARD_HEIGHT,
        boxstyle=f"round,pad=0,rounding_size={CORNER_RADIUS}",
        facecolor="#14351f", edgecolor="black", linewidth=1.5,
    ))
    for name, (x0, y0, x1, y1, region_side, both, colour, _source) in REGIONS.items():
        own_side = region_side == side
        if not own_side and not both:
            continue
        axis.add_patch(Rectangle(
            (x0, y0), x1 - x0, y1 - y0,
            facecolor=colour, edgecolor="white",
            alpha=0.9 if own_side else 0.35,
            hatch=None if own_side else "//",
        ))
        label = name if own_side else name + "\n(through-hole pins)"
        axis.text((x0 + x1) / 2, (y0 + y1) / 2, label, ha="center", va="center",
                  fontsize=5.5, color="black", wrap=True)
    for hole in MOUNTING_HOLES:
        axis.add_patch(Circle(hole, 1.6, facecolor="white", edgecolor="black"))
        axis.add_patch(Circle(hole, HOLE_KEEPOUT_RADIUS, fill=False, edgecolor="yellow", linestyle=":"))
    for x, y, radius in THROUGH_FEATURES.values():
        axis.add_patch(Circle((x, y), radius, facecolor="#ffd700", edgecolor="black", alpha=0.9))
    x0, y0, x1, y1 = ANTENNA_KEEPOUT
    axis.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor="red", linestyle="--"))
    axis.text(x1 + 0.5, y0 - 0.8, "antenna keep-out (all layers)", fontsize=5, color="red")
    if side == "front":
        axis.add_patch(Circle(SPEAKER["center"], SPEAKER["diameter"] / 2, fill=False,
                              edgecolor="white", linestyle="--", linewidth=1.2))
        axis.text(SPEAKER["center"][0], SPEAKER["center"][1],
                  "LS1 speaker 40 mm, 4 ohm\n(in front shell, parts below max 2 mm)",
                  ha="center", va="center", fontsize=6, color="white")
    axis.set_xlim(-6, BOARD_WIDTH + 6)
    axis.set_ylim(BOARD_HEIGHT + 4, -8)
    axis.set_aspect("equal")
    axis.set_title(f"{side.upper()} side (seen from the front)", fontsize=9)
    axis.set_xlabel("X, mm")
    axis.set_ylabel("Y, mm")


def main():
    output_folder = Path(__file__).resolve().parent.parent / "docs" / "images"
    output_folder.mkdir(parents=True, exist_ok=True)
    findings = run_checks()
    figure, axes = plt.subplots(1, 2, figsize=(11, 9), dpi=170)
    draw("front", axes[0])
    draw("back", axes[1])
    figure.suptitle("Smart Walkie-Talkie V1.0 - preliminary placement plan, 60 x 100 mm - SHERIF FATHY",
                    fontsize=10)
    figure.tight_layout()
    picture = output_folder / "placement_plan.png"
    figure.savefig(picture)
    plt.close(figure)
    used = {"front": 0.0, "back": 0.0}
    for region in REGIONS.values():
        used[region[4]] += (region[2] - region[0]) * (region[3] - region[1])
    summary = {
        "findings": findings,
        "areaUsedPercent": {side: round(100 * area / (BOARD_WIDTH * BOARD_HEIGHT), 1) for side, area in used.items()},
        "picture": str(picture),
    }
    (output_folder.parent / "mechanical_fit_study.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
