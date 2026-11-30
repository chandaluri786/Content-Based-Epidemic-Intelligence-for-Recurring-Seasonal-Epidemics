"""Draw every report figure from the project's output files.

Run from this folder with any Python that has matplotlib 3.10:
    python make_figures.py                # all figures into ./figures
    python make_figures.py --only fig03   # figures whose name starts with fig03
    python make_figures.py --root /path/to/capstone-project

Nothing is computed that changes a result: the scripts only read outputs.
"""

import argparse
import sys
from pathlib import Path

import figs_detection
import figs_extraction
import style
from sources import DEFAULT_ROOT, MissingInput, Sources

FIGURES = figs_extraction.ALL + figs_detection.ALL


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="folder holding the worktrees")
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "figures")
    ap.add_argument("--only", default="", help="draw only figures whose function name starts with this")
    args = ap.parse_args(argv)

    style.apply_style()
    src = Sources(args.root)
    failed = 0
    for fn in FIGURES:
        if not fn.__name__.startswith(args.only):
            continue
        try:
            print(f"{fn.__name__:28s} -> {fn(src, args.out)}")
        except MissingInput as e:
            failed += 1
            print(f"{fn.__name__:28s} SKIPPED: {e}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
