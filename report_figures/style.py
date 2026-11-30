"""Shared look for every report figure: colours, fonts, axes and saving.

Colours follow the role, never the chart: content is always blue, frequency always
orange, the item signals always aqua. The three were checked for colour-blind
separation (all pass). Orange and aqua are light on white, so every chart labels
its values directly as well.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # files only, no window
import matplotlib.pyplot as plt  # noqa: E402

CONTENT = "#257de0"     # content signals (blue)
FREQUENCY = "#f47230"   # frequency baseline, freq_articles (orange)
ITEMS = "#00b894"       # item signals, Part 3 (aqua)
CALENDAR = "#9c9c9c"    # calendar reference, no news (grey)
NEUTRAL = "#c9c9c9"     # misses, "not useful" and other quiet marks
TEXT = "#191919"
TEXT_SOFT = "#666666"
GRID = "#e6e6e6"
HIT_WINDOW = "#eef5fd"  # shading for the hit window, weeks -4 to +1
SEQUENTIAL = ["#f3f8fe", "#cfe3fa", "#8dbdf2", "#4f97e8", "#257de0", "#1a5aa3"]

POST_HOC_TAG = "POST HOC: designed after the results; describes the data, not a test"


def apply_style() -> None:
    """Set the rcParams every figure uses."""
    plt.rcParams.update({
        "figure.dpi": 110,
        "savefig.dpi": 200,
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.labelcolor": TEXT_SOFT,
        "axes.edgecolor": GRID,
        "axes.linewidth": 1,
        "axes.grid": True,
        "grid.color": GRID,
        "grid.linewidth": 1,
        "axes.axisbelow": True,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "xtick.color": TEXT_SOFT,
        "ytick.color": TEXT_SOFT,
        "text.color": TEXT,
        "legend.frameon": False,
        "lines.linewidth": 2,
        "lines.solid_capstyle": "round",
    })


def tag_post_hoc(fig, text: str = POST_HOC_TAG) -> None:
    """Stamp a figure as post hoc, so it is never shown as the main result."""
    fig.text(0.01, 0.005, text, fontsize=8, color="#b03a2e",
             fontweight="bold", ha="left", va="bottom")


def source_note(fig, text: str) -> None:
    """Name the file a figure was drawn from, bottom right."""
    fig.text(0.99, 0.005, f"Source: {text}", fontsize=7, color=TEXT_SOFT,
             ha="right", va="bottom")


def save(fig, out_dir: Path, name: str) -> Path:
    """Write the figure as PNG and close it."""
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}.png"
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path
