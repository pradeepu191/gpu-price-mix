#!/usr/bin/env python3
"""Draw the one chart in the note: what moves the average asking price, by GPU model.

The numbers come from notes/data/step_parts.csv, which is copied from the
"what moved the average" lines printed by analysis/repricing.py on the full
archive (151 snapshots, 20 November to 3 December 2026). Each number is the
typical size of one cause of a 2-hour move in the average asking price, as a
percent of that price.

Usage
  python3 analysis/note_chart.py
  python3 analysis/note_chart.py --data notes/data/step_parts.csv --out notes/step_parts.png
"""

import argparse
import csv
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

# Three causes, in a fixed order and with fixed colours.
PARTS = [
    ("price_moved_card_taken", "Price changed on cards that were taken", "#2a78d6"),
    ("price_moved_card_rentable", "Price changed on cards that were rentable", "#eb6834"),
    ("cards_entered_or_left", "Cards entered or left the listings", "#1baf7a"),
]
SURFACE = "#fcfcfb"
INK = "#0b0b0b"
SECONDARY = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"


def read_rows(path):
    """Rows of the table as numbers, biggest whole step first."""
    rows = []
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            clean = {"model": row["model"]}
            for key, value in row.items():
                if key != "model":
                    clean[key] = float(value)
            rows.append(clean)
    rows.sort(key=lambda row: -row["whole_step"])
    return rows


def largest_part(row):
    """The label of the biggest cause for one model, or "tie" when two are equal."""
    values = sorted(((row[key], label) for key, label, _ in PARTS), reverse=True)
    if values[0][0] == values[1][0]:
        return "tie"
    return values[0][1]


def draw(rows, out_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    bar = 0.24
    figure, axis = plt.subplots(figsize=(8.6, 7.4), facecolor=SURFACE)
    axis.set_facecolor(SURFACE)
    for index, row in enumerate(rows):
        for offset, (key, _, colour) in enumerate(PARTS):
            y = index + (offset - 1) * (bar + 0.03)
            axis.barh(y, row[key], height=bar, color=colour, zorder=3)
            axis.text(row[key] + 0.04, y, f"{row[key]:.2f}%", va="center", ha="left", fontsize=8, color=SECONDARY)
    axis.set_yticks(range(len(rows)))
    axis.set_yticklabels([row["model"] for row in rows], fontsize=10, color=INK)
    axis.invert_yaxis()
    axis.set_xlim(0, max(row["price_moved_card_taken"] for row in rows) * 1.12)
    axis.xaxis.set_major_formatter(lambda value, _: f"{value:g}%")
    axis.tick_params(axis="x", colors=MUTED, labelsize=9, length=0)
    axis.tick_params(axis="y", length=0)
    axis.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)
    for side in ("top", "right", "bottom", "left"):
        axis.spines[side].set_visible(False)

    handles = [plt.Rectangle((0, 0), 1, 1, color=colour) for _, _, colour in PARTS]
    axis.legend(handles, [label for _, label, _ in PARTS], loc="lower right", frameon=False, fontsize=9,
                labelcolor=SECONDARY)
    figure.suptitle("In 7 of 10 models, the top cause is price changes on cards nobody can rent",
                    x=0.02, y=0.975, ha="left", fontsize=12.5, color=INK, fontweight="bold")
    figure.text(0.02, 0.925, "Typical size of each cause of a 2-hour move in the average asking price, "
                "as a percent of that price.", ha="left", fontsize=9.5, color=SECONDARY)
    figure.text(0.02, 0.012, "Vast.ai on-demand listings, 151 snapshots, 20 November to 3 December 2026. "
                "Each physical card counted once. Short gaps in the listings filled.",
                ha="left", fontsize=8, color=MUTED)
    figure.subplots_adjust(left=0.13, right=0.97, top=0.89, bottom=0.07)
    figure.savefig(out_path, dpi=200, facecolor=SURFACE)
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description="Draw the chart for the note")
    parser.add_argument("--data", type=Path, default=REPO / "notes" / "data" / "step_parts.csv")
    parser.add_argument("--out", type=Path, default=REPO / "notes" / "step_parts.png")
    args = parser.parse_args()
    draw(read_rows(args.data), args.out)
    print(f"chart: {args.out}")


if __name__ == "__main__":
    main()
