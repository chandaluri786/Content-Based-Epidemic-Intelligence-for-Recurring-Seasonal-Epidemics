"""Figures 1 to 8: the article pipeline and the LLM extractor."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import style as s
from sources import GOLD_RUN, Confusion, Sources


def _bar_labels(ax, bars, fmt: str, pad: float = 3) -> None:
    for b in bars:
        ax.annotate(fmt.format(b.get_width()), (b.get_width(), b.get_y() + b.get_height() / 2),
                    xytext=(pad, 0), textcoords="offset points", va="center", fontsize=9)


def fig01_funnel(src: Sources, out: Path) -> Path:
    steps = src.funnel()
    labels, values = zip(*steps)
    fig, ax = plt.subplots(figsize=(9, 4.2))
    y = np.arange(len(values))[::-1]
    colors = [s.NEUTRAL] * 3 + [s.FREQUENCY] + [s.NEUTRAL] * 2 + [s.CONTENT]
    bars = ax.barh(y, values, height=0.6, color=colors)
    _bar_labels(ax, bars, "{:,.0f}")
    ax.set_yticks(y, labels)
    ax.set_xlim(0, max(values) * 1.15)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v / 1000:.0f}K" if v else "0")
    ax.grid(axis="y", visible=False)
    ax.set_title("Figure 1. Articles left after each step, 2015 to 2024")
    fig.text(0.01, -0.04, "Orange: the pool the frequency baseline counts. Blue: articles that feed the "
             "content signals.", fontsize=8, color=s.TEXT_SOFT)
    s.source_note(fig, "repo/output/pool/*_report.json, usefulness_filter filter_decisions.csv, "
                       "pool_combined/summary.json")
    return s.save(fig, out, "fig01_funnel")


def fig02_country_coverage(src: Sources, out: Path) -> Path:
    data = src.per_country()
    order = sorted(data, key=lambda c: data[c]["frequency_articles"])
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.4), sharey=True)
    for ax, key, color, title in (
        (axes[0], "frequency_articles", s.FREQUENCY, "Frequency articles"),
        (axes[1], "articles_with_items", s.CONTENT, "Articles with items (content)"),
    ):
        vals = [data[c][key] for c in order]
        bars = ax.barh(order, vals, height=0.6, color=color)
        _bar_labels(ax, bars, "{:,.0f}")
        ax.set_xscale("log")
        ax.set_xlim(1, max(vals) * 6)
        ax.set_title(title, fontsize=10)
        ax.grid(axis="y", visible=False)
    fig.suptitle("Figure 2. News per country inside the season windows (log scale)",
                 x=0.01, y=1.04, ha="left", fontweight="bold")
    fig.text(0.01, -0.04, "BRA, KEN and IDN have almost no content, so the lead-time tests use "
             "USA, AUS and IND (22 seasons).", fontsize=8, color=s.TEXT_SOFT)
    s.source_note(fig, "flu_signal/output/tables_report.json")
    return s.save(fig, out, "fig02_country_coverage")


def _confusion_panel(ax, c: Confusion, title: str) -> None:
    grid = np.array([[c.tp, c.fn], [c.fp, c.tn]])
    row_share = grid / grid.sum(axis=1, keepdims=True)
    cmap = plt.matplotlib.colors.LinearSegmentedColormap.from_list("seq", s.SEQUENTIAL)
    ax.imshow(row_share, cmap=cmap, vmin=0, vmax=1)
    names = [["Hit (TP)", "Missed (FN)"], ["False alarm (FP)", "Correct reject (TN)"]]
    for i in range(2):
        for j in range(2):
            dark = row_share[i, j] > 0.55
            ax.text(j, i, f"{grid[i, j]:,}\n{row_share[i, j]:.1%} of row\n{names[i][j]}",
                    ha="center", va="center", fontsize=9, color="white" if dark else s.TEXT)
    ax.set_xticks([0, 1], ["Model: useful", "Model: not useful"])
    ax.set_yticks([0, 1], ["Gold: useful", "Gold: not useful"])
    ax.grid(False)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title(f"{title}\nP {c.precision:.1%}  R {c.recall:.1%}  F1 {c.f1:.1%}  "
                 f"Acc {c.accuracy:.1%}", fontsize=10)


def fig03_confusion(src: Sources, out: Path) -> Path:
    cp1, now = src.confusion_cp1(), src.confusion_now()
    fig, axes = plt.subplots(1, 2, figsize=(11, 5), gridspec_kw={"wspace": 0.45})
    _confusion_panel(axes[0], cp1, f"Checkpoint 1: v2.2, Nemotron 30B\n{cp1.total} dev articles, human labels")
    _confusion_panel(axes[1], now, f"Now: v5.2, DeepSeek V4.1 Flash\n{now.total:,} articles, v5.2 gold")
    fig.suptitle("Figure 3. Task 1, is the article useful? Confusion matrices",
                 x=0.01, y=1.06, ha="left", fontweight="bold")
    fig.text(0.01, -0.02, "Different gold set, prompt and model, so the change is not like for like. "
             "Shading = share of the gold row.", fontsize=8, color=s.TEXT_SOFT)
    s.source_note(fig, "row_results.csv (run_20261019_211120), article_metrics.csv (run_20261106_154751)")
    return s.save(fig, out, "fig03_confusion_useful")


def fig04_useful_metrics(src: Sources, out: Path) -> Path:
    cp1, now = src.confusion_cp1(), src.confusion_now()
    lo, hi = src.gold_summary()["populations"]["all_articles"]["intervals_of_the_mean"]["useful_f1"]
    names = ["Precision", "Recall", "F1", "Accuracy"]
    a = [cp1.precision, cp1.recall, cp1.f1, cp1.accuracy]
    b = [now.precision, now.recall, now.f1, now.accuracy]
    x = np.arange(len(names))
    w = 0.36
    fig, ax = plt.subplots(figsize=(8, 3.8))
    b1 = ax.bar(x - w / 2 - 0.01, a, w, color=s.NEUTRAL, label=f"Checkpoint 1 ({cp1.total} dev)")
    b2 = ax.bar(x + w / 2 + 0.01, b, w, color=s.CONTENT, label=f"Now ({now.total:,} gold)")
    ax.errorbar(x[2] + w / 2 + 0.01, now.f1, yerr=[[now.f1 - lo], [hi - now.f1]],
                color=s.TEXT, capsize=4, lw=1)
    for bars in (b1, b2):
        for r in bars:
            top = hi if bars is b2 and r is b2[2] else r.get_height()  # clear the error bar
            ax.annotate(f"{r.get_height():.1%}", (r.get_x() + r.get_width() / 2, top),
                        xytext=(0, 3), textcoords="offset points", ha="center", fontsize=9)
    ax.set_xticks(x, names)
    ax.set_ylim(0, 1.08)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper left", ncols=2)
    ax.set_title("Figure 4. Task 1 scores, Checkpoint 1 against now")
    fig.text(0.01, -0.03, f"Error bar: 95% bootstrap interval of F1 now ({lo:.1%} to {hi:.1%}). "
             "Not like for like: new gold set, prompt and model.", fontsize=8, color=s.TEXT_SOFT)
    s.source_note(fig, "same runs as Figure 3; evaluation_summary.json")
    return s.save(fig, out, "fig04_useful_metrics")


def fig05_items_by_kind(src: Sources, out: Path) -> Path:
    rows = src.kind_errors()
    order = ["cases", "deaths", "hospitalized", "trend"]
    rows = sorted(rows, key=lambda r: order.index(r["kind"]))
    kinds = [r["kind"] for r in rows]
    hits = np.array([int(r["matched"]) for r in rows])
    miss = np.array([int(r["missed"]) for r in rows])
    extra = np.array([int(r["additional"]) for r in rows])
    y = np.arange(len(kinds))[::-1]
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.barh(y, hits, 0.55, color=s.CONTENT, label="Found (hit)", edgecolor="white", linewidth=2)
    ax.barh(y, miss, 0.55, left=hits, color=s.NEUTRAL, label="Missed", edgecolor="white", linewidth=2)
    ax.barh(y, -extra, 0.55, color=s.FREQUENCY, label="Extra (model only)", edgecolor="white", linewidth=2)
    for yi, h, m, e in zip(y, hits, miss, extra):
        ax.text(h / 2, yi, f"{h}", ha="center", va="center", color="white", fontsize=9)
        ax.text(h + m + 4, yi, f"{m} missed of {h + m} gold ({m / (h + m):.0%})", va="center", fontsize=9)
        ax.text(-e - 4, yi, f"{e}", ha="right", va="center", fontsize=9)
    ax.axvline(0, color=s.TEXT_SOFT, lw=1)
    ax.set_yticks(y, kinds)
    ax.set_xlim(-200, 720)
    ax.xaxis.set_major_formatter(lambda v, _: f"{abs(v):.0f}")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncols=3, fontsize=8)
    ax.set_title("Figure 5. Task 2, items by kind: found, missed and extra", pad=26)
    fig.text(0.01, -0.03, "Gold items to the right of zero (found + missed), the model's extra items to "
             "the left. Trends cause most misses.", fontsize=8, color=s.TEXT_SOFT)
    s.source_note(fig, f"{GOLD_RUN.split('/')[-1]}/kind_error_summary.csv")
    return s.save(fig, out, "fig05_items_by_kind")


def fig06_field_accuracy(src: Sources, out: Path) -> Path:
    rows = sorted(src.field_errors(), key=lambda r: float(r["accuracy"]))
    names = [r["field"].replace("_", " ") for r in rows]
    acc = [float(r["accuracy"]) for r in rows]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    y = np.arange(len(rows))
    ax.hlines(y, 0.8, acc, color=s.GRID, lw=2)
    ax.scatter(acc, y, s=64, color=s.CONTENT, edgecolor="white", linewidth=2, zorder=3)
    for yi, a, r in zip(y, acc, rows):
        ax.text(a + 0.004, yi, f"{a:.1%}  ({r['right']} of {r['compared']})", va="center", fontsize=8.5)
    ax.set_yticks(y, names)
    ax.set_xlim(0.8, 1.07)
    ax.set_xticks([0.8, 0.85, 0.9, 0.95, 1.0])
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.grid(axis="y", visible=False)
    ax.set_title("Figure 6. Share of matched items with each field right")
    fig.text(0.01, -0.03, "Axis starts at 80%. Dates and trend words are the weak spots; country, kind "
             "and status are almost always right.", fontsize=8, color=s.TEXT_SOFT)
    s.source_note(fig, "field_error_summary.csv (pooled over the 628 matched items)")
    return s.save(fig, out, "fig06_field_accuracy")



def fig07_article_outcomes(src: Sources, out: Path) -> Path:
    c = src.article_outcomes()
    useful = [("All found, every detail right", c["all found, every detail right"], s.CONTENT),
              ("All found, some detail wrong", c["all found"], "#8dbdf2"),
              ("Some found (misses or extras)", c["some found"], s.FREQUENCY),
              ("Nothing found", c["nothing found"], s.NEUTRAL)]
    empty = [("Correctly wrote no items", c["empty, correct"], s.CONTENT),
             ("Wrote items anyway", c["empty, false items"], s.FREQUENCY)]
    fig, axes = plt.subplots(2, 1, figsize=(9.5, 3.6))
    for ax, parts, title in ((axes[0], useful, "Gold has items"), (axes[1], empty, "Gold has no items")):
        total = sum(n for _, n, _ in parts)
        left = 0
        for label, n, color in parts:
            ax.barh(0, n, left=left, color=color, edgecolor="white", linewidth=2, height=0.6)
            if n / total > 0.08:
                ax.text(left + n / 2, 0, f"{n}\n{n / total:.0%}", ha="center", va="center", fontsize=8.5,
                        color="white" if color in (s.CONTENT, s.FREQUENCY) else s.TEXT)
            left += n
        ax.set_xlim(0, total)
        ax.set_yticks([])
        ax.set_xticks([])
        ax.grid(False)
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.set_title(f"{title} ({total} articles)", fontsize=10)
        ax.legend([plt.Rectangle((0, 0), 1, 1, color=col) for _, _, col in parts],
                  [f"{lab} ({n})" for lab, n, _ in parts], loc="upper center",
                  bbox_to_anchor=(0.5, -0.05), ncols=len(parts), fontsize=8)
    fig.suptitle("Figure 7. Task 2, how each gold article came out", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout()
    s.source_note(fig, "article_metrics.csv, outcome column")
    return s.save(fig, out, "fig07_article_outcomes")


def fig08_provider_check(src: Sources, out: Path) -> Path:
    d = src.provider_check()
    names = list(d)
    metrics = [("Useful F1", "useful_f1"), ("Item F1, mean per article", "item_f1")]
    x = np.arange(len(metrics))
    w = 0.34
    fig, ax = plt.subplots(figsize=(7, 3.6))
    for i, (name, color) in enumerate(zip(names, (s.CONTENT, "#6a4ce2"))):
        vals = [d[name][k] for _, k in metrics]
        bars = ax.bar(x + (i - 0.5) * (w + 0.02), vals, w, color=color, label=name)
        for r in bars:
            ax.annotate(f"{r.get_height():.1%}", (r.get_x() + r.get_width() / 2, r.get_height()),
                        xytext=(0, 3), textcoords="offset points", ha="center", fontsize=9)
    ax.set_xticks(x, [m for m, _ in metrics])
    ax.set_ylim(0, 1.05)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper right")
    n = d[names[0]]["articles"]
    ax.set_title(f"Figure 8. Same model, two providers, same {n} gold articles")
    fig.text(0.01, -0.03, "The pool run was split between the two providers; their answers agree, "
             "so the results can be combined.", fontsize=8, color=s.TEXT_SOFT)
    s.source_note(fig, "fireworks_gold_sub200, run_20261106_205756 evaluation_summary.json")
    return s.save(fig, out, "fig08_provider_check")


ALL = [fig01_funnel, fig02_country_coverage, fig03_confusion, fig04_useful_metrics,
       fig05_items_by_kind, fig06_field_accuracy, fig07_article_outcomes, fig08_provider_check]
