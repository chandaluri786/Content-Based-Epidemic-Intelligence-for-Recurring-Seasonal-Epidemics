"""Where every figure's numbers come from, and small loaders for them.

Every number is read from an output file in the project. None is typed in.
Paths are relative to the parent folder that holds the worktrees
(repo/, repo-llm-v2/, repo-content-signals/, archive/). Several inputs are
gitignored, so the figures can only be rebuilt on a machine that has them.
"""

import csv
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parents[2]

# Extractor runs. Checkpoint 1 = the run its slides reported; now = the v5.2 gold run.
CP1_RUN = "archive/repo-llm/llm-extractor/results/run_20261019_211120"
GOLD_RUN = "repo-llm-v2/llm-extractor/results/run_20261106_154751"
FIREWORKS_SUB200 = "repo-llm-v2/llm-extractor/results/fireworks_gold_sub200"
DEEPSEEK_SUB200 = "repo-llm-v2/llm-extractor/results/run_20261106_205756"
POOL_RUN = "repo-llm-v2/llm-extractor/results/pool_combined/summary.json"
POOL_DIR = "repo/output/pool"
FILTER_DECISIONS = "repo-llm-v2/usefulness_filter/output/filter_decisions.csv"
SIGNAL_OUT = "repo-content-signals/flu_signal/output"


class MissingInput(FileNotFoundError):
    """An input file is not on this machine."""


@dataclass(frozen=True)
class Confusion:
    """Useful-or-not counts. Positive class = useful."""
    tp: int
    fn: int
    fp: int
    tn: int

    @property
    def total(self) -> int:
        return self.tp + self.fn + self.fp + self.tn

    @property
    def precision(self) -> float:
        return self.tp / (self.tp + self.fp)

    @property
    def recall(self) -> float:
        return self.tp / (self.tp + self.fn)

    @property
    def f1(self) -> float:
        p, r = self.precision, self.recall
        return 2 * p * r / (p + r)

    @property
    def accuracy(self) -> float:
        return (self.tp + self.tn) / self.total


class Sources:
    """Reads the project's output files under one root folder."""

    def __init__(self, root: Path = DEFAULT_ROOT) -> None:
        self.root = Path(root)

    # ---- low-level readers -------------------------------------------------
    def path(self, rel: str) -> Path:
        p = self.root / rel
        if not p.exists():
            raise MissingInput(f"Missing input: {p}. It is gitignored or on another branch.")
        return p

    def json(self, rel: str) -> dict:
        with self.path(rel).open(encoding="utf-8") as f:
            return json.load(f)

    def csv(self, rel: str) -> list[dict]:
        with self.path(rel).open(encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))

    def signal_json(self, name: str) -> dict:
        return self.json(f"{SIGNAL_OUT}/{name}")

    def signal_csv(self, name: str) -> list[dict]:
        return self.csv(f"{SIGNAL_OUT}/{name}")

    # ---- pipeline ------------------------------------------------------------
    def funnel(self) -> list[tuple[str, int]]:
        """Articles left after each step, from collection to useful."""
        dedup = self.json(f"{POOL_DIR}/dedup_report.json")
        assign = self.json(f"{POOL_DIR}/season_assignment_report.json")
        decisions = self.csv(FILTER_DECISIONS)
        passed = [r for r in decisions if r["layer"] != "drop_no_flu_word"]
        sent = [r for r in passed if r["in_gold"] != "True"]
        pool = self.json(POOL_RUN)
        if len(sent) != pool["articles"]:
            raise ValueError(f"Filter sent {len(sent)} but the pool run has {pool['articles']}")
        return [
            ("GDELT records collected", dedup["rows_in"]),
            ("Unique records", dedup["rows_out"]),
            ("In a season window, cohort country", assign["assigned"]),
            ("One per near-copy story (the pool)", len(decisions)),
            ("Pass the keyword filter", len(passed)),
            ("Sent to the LLM (gold left out)", len(sent)),
            ("Useful, per the LLM", pool["useful"]),
        ]

    def per_country(self) -> dict:
        return self.signal_json("tables_report.json")["per_country"]

    # ---- extractor -----------------------------------------------------------
    def confusion_cp1(self) -> Confusion:
        rows = [r for r in self.csv(f"{CP1_RUN}/row_results.csv") if r["status"] == "scored"]
        return _confusion(rows, "human_useful", "model_useful")

    def confusion_now(self) -> Confusion:
        rows = [r for r in self.csv(f"{GOLD_RUN}/article_metrics.csv") if r["status"] == "scored"]
        return _confusion(rows, "gold_useful", "model_useful")

    def gold_summary(self) -> dict:
        return self.json(f"{GOLD_RUN}/evaluation_summary.json")

    def kind_errors(self) -> list[dict]:
        return self.csv(f"{GOLD_RUN}/kind_error_summary.csv")

    def field_errors(self) -> list[dict]:
        return self.csv(f"{GOLD_RUN}/field_error_summary.csv")

    def article_outcomes(self) -> Counter:
        return Counter(r["outcome"] for r in self.csv(f"{GOLD_RUN}/article_metrics.csv"))

    def provider_check(self) -> dict[str, dict]:
        """Useful F1 and mean item F1 on the same 200 gold articles."""
        out = {}
        for name, run in (("Fireworks", FIREWORKS_SUB200), ("DeepSeek API", DEEPSEEK_SUB200)):
            pop = self.json(f"{run}/evaluation_summary.json")["populations"]["all_articles"]
            out[name] = {"useful_f1": pop["useful"]["f1"], "item_f1": pop["metrics"]["f1"]["mean"],
                         "articles": pop["articles"]}
        return out


def _confusion(rows: list[dict], gold_key: str, model_key: str) -> Confusion:
    pairs = Counter((r[gold_key] == "True", r[model_key] == "True") for r in rows)
    return Confusion(tp=pairs[(True, True)], fn=pairs[(True, False)],
                     fp=pairs[(False, True)], tn=pairs[(False, False)])


def week_or_none(value: str) -> int | None:
    """Alarm weeks are blank when the detector never alarmed."""
    return int(float(value)) if value not in ("", None) else None
