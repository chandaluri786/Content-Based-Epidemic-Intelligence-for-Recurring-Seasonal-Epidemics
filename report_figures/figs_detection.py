"""Figures 9 to 18: weekly signals, onset detection, and the post-hoc checks.

Rules kept on every chart:
- the pre-registered by-year test is shown next to leave one season out (LOSO);
- anything designed after the results is stamped POST HOC.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

import style as s
from sources import Sources, week_or_none

WEEKS = list(range(-10, 2))       # a season: weeks -10 .. +1, onset = week 0
HIT_LO, HIT_HI = -4, 1            # pre-set hit window
NO_ALARM_X = 3                    # where "no alarm" is drawn on a week axis
MARK = {"content": ("o", s.CONTENT), "frequency": ("s", s.FREQUENCY),
        "items": ("D", s.ITEMS), "calendar": ("^", s.CALENDAR)}


def _shade_hit_window(ax, lo: int = HIT_LO) -> None:
    ax.axvspan(lo - 0.5, HIT_HI + 0.5, color=s.HIT_WINDOW, zorder=0)
    ax.axvline(0, color=s.TEXT_SOFT, lw=1, ls=(0, (2, 2)), zorder=1)


def _loso_rows(src: Sources) -> list[dict]:
    return sorted(src.signal_csv("loso_results.csv"), key=lambda r: r["season_id"])


# ---- Part 2: signals and the main test ------------------------------------------
def fig09_weekly_grid(src: Sources, out: Path) -> Path:
    weekly = src.signal_csv("weekly_signals.csv")
    loso = {r["season_id"]: r for r in _loso_rows(src)}
    seasons = list(loso)
    fig, axes = plt.subplots(3, 8, figsize=(16, 6.4), sharex=True)
    by_country = {c: [x for x in seasons if x.startswith(c)] for c in ("AUS", "IND", "USA")}
    for row, (country, ids) in enumerate(by_country.items()):
        for col in range(8):
            ax = axes[row][col]
            if col >= len(ids):
                ax.set_visible(False)
                continue
            sid = ids[col]
            rows = sorted((r for r in weekly if r["season_id"] == sid), key=lambda r: int(r["week"]))
            wk = [int(r["week"]) for r in rows]
            for key, color in (("freq_articles", s.FREQUENCY), ("content_articles", s.CONTENT)):
                v = np.array([int(r[key]) for r in rows], dtype=float)
                ax.plot(wk, 100 * v / max(v.max(), 1), color=color, lw=1.8)
            _shade_hit_window(ax)
            r = loso[sid]
            for side, y in (("content", 108), ("frequency", 118)):
                w = week_or_none(r[f"{side}_alarm_week"])
                if w is not None:
                    m, c = MARK[side]
                    ax.scatter([w], [y], marker=m, s=36, color=c, edgecolor="white", lw=1.5, zorder=4,
                               clip_on=False)
            ax.set_ylim(0, 125)
            ax.set_yticks([0, 50, 100] if col == 0 else [])
            ax.set_title(f"{sid}  ·  {r['winner']}", fontsize=8.5, fontweight="normal")
    for ax in axes[-1]:
        ax.set_xticks([-10, -4, 0, 1])
    fig.supxlabel("Week against the FluNet onset (0). Shaded: hit window, weeks −4 to +1", fontsize=9,
                  color=s.TEXT_SOFT)
    fig.supylabel("% of the season's peak week", fontsize=9, color=s.TEXT_SOFT)
    handles = [Line2D([], [], color=s.FREQUENCY, label="freq_articles (weekly count)"),
               Line2D([], [], color=s.CONTENT, label="content_articles (weekly count)"),
               Line2D([], [], marker="o", ls="", color=s.CONTENT, label="content alarm (LOSO)"),
               Line2D([], [], marker="s", ls="", color=s.FREQUENCY, label="frequency alarm (LOSO)")]
    fig.legend(handles=handles, loc="upper left", ncols=4, fontsize=8.5, bbox_to_anchor=(0.005, 0.965))
    fig.suptitle("Figure 9. Weekly signals and first alarms in the 22 seasons (each line scaled to its own "
                 "peak)", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout(rect=(0, 0.01, 1, 0.93))
    s.source_note(fig, "flu_signal/output/weekly_signals.csv, loso_results.csv")
    return s.save(fig, out, "fig09_weekly_signals_grid")


def _timeline(ax, seasons: list[str], series: list[tuple[str, str, dict]], lo: int = HIT_LO) -> None:
    """Dot plot: one row per season, the first alarm week of each detector."""
    _shade_hit_window(ax, lo)
    ax.axvspan(NO_ALARM_X - 0.6, NO_ALARM_X + 0.6, color="#f6f6f6", zorder=0)
    n = len(series)
    for k, (kind, label, weeks) in enumerate(series):
        m, c = MARK[kind]
        off = (k - (n - 1) / 2) * 0.22
        xs = [weeks[sid] if weeks[sid] is not None else NO_ALARM_X for sid in seasons]
        ax.scatter(xs, np.arange(len(seasons)) + off, marker=m, s=46, color=c, edgecolor="white",
                   lw=1.5, zorder=3, label=label)
    ax.set_yticks(np.arange(len(seasons)), seasons, fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xticks(list(range(-10, 2)) + [NO_ALARM_X], [str(w) for w in range(-10, 2)] + ["none"])
    ax.set_xlim(-10.6, NO_ALARM_X + 0.7)
    ax.set_xlabel("First alarm week (0 = FluNet onset). Shaded = hit; left of it = false alarm")
    ax.grid(axis="y", visible=False)


def fig10_loso_timeline(src: Sources, out: Path) -> Path:
    rows = _loso_rows(src)
    seasons = [r["season_id"] for r in rows]
    summ = src.signal_json("loso_summary.json")["overall"]
    c, f = summ["content"], summ["frequency"]
    series = [("content", f"content_articles: {c['hits']} hits, {c['false_alarms']} false, {c['misses']} missed",
               {r["season_id"]: week_or_none(r["content_alarm_week"]) for r in rows}),
              ("frequency", f"freq_articles: {f['hits']} hits, {f['false_alarms']} false, {f['misses']} missed",
               {r["season_id"]: week_or_none(r["frequency_alarm_week"]) for r in rows})]
    fig, ax = plt.subplots(figsize=(9, 7.5))
    _timeline(ax, seasons, series)
    ax.legend(loc="lower left", fontsize=8.5, bbox_to_anchor=(0, 1.0), ncols=1)
    ax.set_title(f"Figure 10. Leave one season out: first alarm per season (score {c['score']} vs "
                 f"{f['score']}, p = {summ['sign_test_p']:.2f})", pad=44)
    s.source_note(fig, "flu_signal/output/loso_results.csv, loso_summary.json")
    return s.save(fig, out, "fig10_loso_alarm_timeline")


def _scorebars(ax, rows: list[tuple[str, str, dict]], title: str) -> None:
    """Hits to the right, false alarms to the left, score and misses as text."""
    y = np.arange(len(rows))[::-1]
    for yi, (kind, label, d) in zip(y, rows):
        _, color = MARK[kind]
        ax.barh(yi, d["hits"], 0.55, color=color)
        ax.barh(yi, -d["false_alarms"], 0.55, color=color, alpha=0.45, hatch="////", edgecolor="white")
        ax.text(max(d["hits"], 0) + 0.4, yi, f"score {d['score']}  ({d['hits']} hit, "
                f"{d['false_alarms']} false, {d['misses']} miss)", va="center", fontsize=8.5)
    ax.axvline(0, color=s.TEXT_SOFT, lw=1)
    ax.set_yticks(y, [lab for _, lab, _ in rows], fontsize=9)
    ax.set_xlim(-6, 34)
    ax.xaxis.set_major_formatter(lambda v, _: f"{abs(v):.0f}")
    ax.grid(axis="y", visible=False)
    ax.set_title(title, fontsize=10)


def fig11_scoreboard(src: Sources, out: Path) -> Path:
    by_year = src.signal_json("results_summary.json")["headline_held_out"]
    loso = src.signal_json("loso_summary.json")["overall"]
    items = src.signal_json("loso_items_summary.json")
    onset = next(c for c in items["comparisons"] if c["candidate"] == "item_onset" and c["early_limit_week"] == -4)
    cal = items["calendar_reference"]["by_early_limit"]["-4"]
    fig, axes = plt.subplots(3, 1, figsize=(9.5, 6.4), sharex=True)
    _scorebars(axes[0], [("content", "content (rising_articles)", by_year["content"]),
                         ("frequency", "frequency (freq_articles)", by_year["frequency"])],
               f"A. Pre-registered by-year test: tune 2015–21, test once on {by_year['seasons']} seasons "
               f"of 2022–24 (p = {by_year['sign_test_p']:.2f})")
    _scorebars(axes[1], [("content", "content (content_articles)", loso["content"]),
                         ("frequency", "frequency (freq_articles)", loso["frequency"])],
               f"B. Main evaluation, leave one season out, {loso['seasons']} seasons "
               f"(p = {loso['sign_test_p']:.2f})")
    _scorebars(axes[2], [("items", "item_onset (5 item series)", onset["content"]),
                         ("frequency", "frequency (freq_articles)", onset["frequency"]),
                         ("calendar", "calendar, no news", cal)],
               f"C. POST HOC, item signals (Part 3), leave one season out, 22 seasons "
               f"(p = {onset['sign_test_p']:.3f})")
    axes[2].set_xlabel("False alarms (left, hatched)   |   Hits (right).  Score = hits − false alarms")
    fig.suptitle("Figure 11. Every evaluation at the pre-set hit window (−4 to +1)", x=0.01, ha="left",
                 fontweight="bold")
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    s.tag_post_hoc(fig, "Panel C is POST HOC (designed after A and B were seen). A is the pre-registered test; B the main one.")
    s.source_note(fig, "results_summary.json, loso_summary.json, loso_items_summary.json")
    return s.save(fig, out, "fig11_scoreboard")


# ---- Part 2, section 9: post-hoc checks ------------------------------------------
def _limit_rows(src: Sources, evaluation: str) -> list[dict]:
    rows = [r for r in src.signal_csv("post_hoc_early_limit.csv") if r["evaluation"] == evaluation]
    return sorted(rows, key=lambda r: -int(r["early_limit"]))


def fig12_early_limit(src: Sources, out: Path) -> Path:
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    for ax, ev, title in ((axes[0], "loso", "Leave one season out (22 seasons)"),
                          (axes[1], "by_year", "By-year split (9 seasons of 2022–24)")):
        rows = _limit_rows(src, ev)
        lim = [int(r["early_limit"]) for r in rows]
        for side, kind in (("content", "content"), ("frequency", "frequency")):
            m, c = MARK[kind]
            v = [int(r[f"{side}_score"]) for r in rows]
            ax.plot(lim, v, color=c, marker=m, ms=7, mec="white", mew=1.5, label=side)
            ax.annotate(f"{v[-1]}", (lim[-1], v[-1]), xytext=(6, 0), textcoords="offset points",
                        va="center", fontsize=8.5)
        for r in rows:
            ax.text(int(r["early_limit"]), -7.2, f"{r['content_wins']}–{r['frequency_wins']}–{r['ties']}\n"
                    f"p {float(r['sign_test_p']):.3g}", ha="center", fontsize=7.5, color=s.TEXT_SOFT)
        ax.axvline(-4, ymin=0.12, color=s.TEXT_SOFT, lw=1, ls=(0, (2, 2)))
        ax.text(-4, 19.5, " pre-set −4", fontsize=8, color=s.TEXT_SOFT)
        ax.axhline(0, color=s.TEXT_SOFT, lw=0.8)
        ax.set_xticks(lim)
        ax.invert_xaxis()
        ax.set_ylim(-8, 21)
        ax.set_xlabel("Early limit: earliest week that still counts as a hit")
        ax.set_title(title, fontsize=10)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("Score (hits − false alarms)")
    axes[0].legend(loc="upper left")
    fig.suptitle("Figure 12. Score against the early limit, each limit retuned and retested",
                 x=0.01, ha="left", fontweight="bold")
    fig.text(0.01, 0.04, "Along the bottom: content wins–losses–ties and sign-test p at each limit. Only the −4 point "
             "was set in advance; the −4 by-year point is the pre-registered test.", fontsize=8,
             color=s.TEXT_SOFT)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    s.tag_post_hoc(fig)
    s.source_note(fig, "flu_signal/output/post_hoc_early_limit.csv")
    return s.save(fig, out, "fig12_early_limit")


def fig13_transform(src: Sources, out: Path) -> Path:
    rows = src.signal_csv("post_hoc_transform.csv")
    order = ["anscombe", "log", "raw"]
    names = {"anscombe": "Anscombe\n(the method)", "log": "log(x + 1)", "raw": "raw counts"}
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for ax, ev, title in ((axes[0], "loso", "Leave one season out (22)"), (axes[1], "by_year", "By-year (9)")):
        sel = {r["transform"]: r for r in rows if r["evaluation"] == ev}
        x = np.arange(len(order))
        for i, side in enumerate(("content", "frequency")):
            m, c = MARK[side]
            v = [int(sel[t][f"{side}_score"]) for t in order]
            bars = ax.bar(x + (i - 0.5) * 0.38, v, 0.36, color=c, label=side)
            for b, val in zip(bars, v):
                ax.annotate(str(val), (b.get_x() + b.get_width() / 2, max(val, 0)), xytext=(0, 3),
                            textcoords="offset points", ha="center", fontsize=9)
        ax.axhline(0, color=s.TEXT_SOFT, lw=0.8)
        ax.set_xticks(x, [names[t] for t in order])
        ax.set_title(title, fontsize=10)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("Score at the −4 limit")
    axes[0].set_ylim(-2, 13)
    axes[0].legend(loc="upper center", ncols=2)
    fig.suptitle("Figure 13. Does the count transform matter? Log agrees with Anscombe; raw counts reverse "
                 "LOSO", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    s.tag_post_hoc(fig)
    s.source_note(fig, "flu_signal/output/post_hoc_transform.csv")
    return s.save(fig, out, "fig13_transform")


def fig14_bird_flu(src: Sources, out: Path) -> Path:
    rows = src.signal_csv("post_hoc_early_limit.csv")
    fig, ax = plt.subplots(figsize=(8, 4))
    styles = (("loso_only_content_articles", "content_articles (bird flu included)", s.CONTENT, "o", "-"),
              ("loso_only_seasonal_articles", "seasonal_articles (no bird flu)", s.CONTENT, "o", (0, (3, 2))))
    for ev, label, color, m, ls in styles:
        sel = sorted((r for r in rows if r["evaluation"] == ev), key=lambda r: -int(r["early_limit"]))
        lim = [int(r["early_limit"]) for r in sel]
        ax.plot(lim, [int(r["content_score"]) for r in sel], color=color, marker=m, ls=ls, ms=7,
                mfc=color if ls == "-" else "white", mec=color, label=label)
    freq = sorted((r for r in rows if r["evaluation"] == "loso"), key=lambda r: -int(r["early_limit"]))
    ax.plot([int(r["early_limit"]) for r in freq], [int(r["frequency_score"]) for r in freq],
            color=s.FREQUENCY, marker="s", ms=7, mec="white", label="freq_articles")
    ax.axvline(-4, color=s.TEXT_SOFT, lw=1, ls=(0, (2, 2)))
    ax.axhline(0, color=s.TEXT_SOFT, lw=0.8)
    ax.invert_xaxis()
    ax.set_xlabel("Early limit")
    ax.set_ylabel("LOSO score (22 seasons)")
    ax.yaxis.set_major_locator(plt.MaxNLocator(integer=True))
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper left", fontsize=8.5)
    ax.set_title("Figure 14. Bird-flu check: content signal locked, with and without bird flu")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    s.tag_post_hoc(fig)
    s.source_note(fig, "post_hoc_early_limit.csv (loso_only_* rows)")
    return s.save(fig, out, "fig14_bird_flu_check")


# ---- Part 3: item signals (post hoc) ----------------------------------------------
def _items_at(src: Sources, limit: int) -> list[dict]:
    comps = src.signal_json("loso_items_summary.json")["comparisons"]
    return [c for c in comps if c["early_limit_week"] == limit]


def fig15_item_signals(src: Sources, out: Path) -> Path:
    comps = sorted(_items_at(src, -4), key=lambda c: c["content"]["score"])
    freq = comps[0]["frequency"]["score"]
    cal = src.signal_json("loso_items_summary.json")["calendar_reference"]["by_early_limit"]["-4"]["score"]
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    y = np.arange(len(comps))
    for yi, c in zip(y, comps):
        name = c["candidate"]
        color = s.CONTENT if name == "content_articles" else s.ITEMS
        d = c["content"]
        ax.barh(yi, d["score"], 0.6, color=color, alpha=1 if name.startswith("item_onset") else 0.75)
        ax.text(d["score"] + 0.3, yi, f"{d['score']}   ({d['hits']}/{d['false_alarms']}/{d['misses']}, "
                f"W–L–T {c['content_wins']}–{c['frequency_wins']}–{c['ties']}, p {c['sign_test_p']:.3g})",
                va="center", fontsize=8.5)
    ax.axvline(freq, color=s.FREQUENCY, lw=2)
    ax.text(freq, -0.75, f" frequency = {freq} (calendar, no news, also = {cal})", color=s.TEXT,
            fontsize=8.5, va="center")
    ax.set_ylim(-1.1, len(comps) - 0.4)
    ax.set_yticks(y, [c["candidate"] for c in comps])
    ax.set_xlim(0, 30)
    ax.set_xlabel("LOSO score at the −4 limit (hits/false/misses in brackets)")
    ax.grid(axis="y", visible=False)
    ax.set_title("Figure 15. Item count signals against frequency, 22 seasons")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    s.tag_post_hoc(fig)
    s.source_note(fig, "flu_signal/output/loso_items_summary.json (content-signals branch)")
    return s.save(fig, out, "fig15_item_signals")


def fig16_item_timeline(src: Sources, out: Path) -> Path:
    rows = [r for r in src.signal_csv("loso_items_seasons.csv")
            if r["candidate"] == "item_onset" and r["early_limit_week"] == "-4"]
    rows.sort(key=lambda r: r["season_id"])
    seasons = [r["season_id"] for r in rows]
    cal = src.signal_json("loso_items_summary.json")["calendar_reference"]["by_early_limit"]["-4"]["seasons"]
    series = [("items", "item_onset", {r["season_id"]: week_or_none(r["content_alarm_week"]) for r in rows}),
              ("frequency", "freq_articles", {r["season_id"]: week_or_none(r["frequency_alarm_week"]) for r in rows}),
              ("calendar", "calendar (usual onset week, no news)",
               {sid: (None if cal[sid]["alarm_week"] is None else max(cal[sid]["alarm_week"], -10))
                for sid in seasons})]
    fig, ax = plt.subplots(figsize=(9, 7.8))
    _timeline(ax, seasons, series)
    ax.legend(loc="lower left", fontsize=8.5, bbox_to_anchor=(0, 1.0), ncols=3)
    ax.set_title("Figure 16. Item onset alarm against frequency and the calendar, per season", pad=30)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    s.tag_post_hoc(fig)
    s.source_note(fig, "loso_items_seasons.csv, loso_items_summary.json")
    fig.text(0.01, 0.03, "Calendar at −10: its usual date fell before the window (a false alarm).", fontsize=8,
             color=s.TEXT_SOFT)
    return s.save(fig, out, "fig16_item_alarm_timeline")


def fig17_item_triggers(src: Sources, out: Path) -> Path:
    rows = [r for r in src.signal_csv("loso_items_triggers.csv") if r["early_limit_week"] == "-4"]
    alarms = [r for r in rows if r["outcome"] in ("hit", "false_alarm")]
    grades = {"1": "suspicion", "2": "confirmed cases", "3": "hospitalisations", "4": "deaths"}
    g_counts = [sum(r["grade_at_alarm"] == g for r in alarms) for g in grades]
    series = ["cases_suspected", "hospitalized_suspected", "cases_confirmed", "hospitalized_confirmed",
              "deaths_confirmed"]
    s_counts = [sum(name in r["triggered_by"].split(";") for r in alarms) for name in series]
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
    for ax, labels, vals, title in (
        (axes[0], list(grades.values()), g_counts, f"Grade at the alarm ({len(alarms)} alarms)"),
        (axes[1], series, s_counts, "Series that alarmed in that week (an alarm can have two)"),
    ):
        yy = np.arange(len(labels))[::-1]
        bars = ax.barh(yy, vals, 0.6, color=s.ITEMS)
        for b in bars:
            ax.annotate(f"{b.get_width():.0f}", (b.get_width(), b.get_y() + b.get_height() / 2),
                        xytext=(3, 0), textcoords="offset points", va="center", fontsize=9)
        ax.set_yticks(yy, labels)
        ax.set_xlim(0, max(vals) * 1.2)
        ax.grid(axis="y", visible=False)
        ax.set_title(title, fontsize=10)
    suspected = sum(any(x.endswith("_suspected") for x in r["triggered_by"].split(";")) for r in alarms)
    fig.suptitle(f"Figure 17. What triggers the item onset alarm: a suspicion series in {suspected} of "
                 f"{len(alarms)} alarms", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    s.tag_post_hoc(fig)
    s.source_note(fig, "flu_signal/output/loso_items_triggers.csv")
    return s.save(fig, out, "fig17_item_triggers")


def fig18_progress(src: Sources, out: Path) -> Path:
    """The project's path in one view: each stage's headline number, with its status."""
    cp1, now = src.confusion_cp1(), src.confusion_now()
    by_year = src.signal_json("results_summary.json")["headline_held_out"]
    loso = src.signal_json("loso_summary.json")["overall"]
    onset = next(c for c in _items_at(src, -4) if c["candidate"] == "item_onset")
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8), gridspec_kw={"width_ratios": [1, 1.6]})
    ax = axes[0]
    bars = ax.bar(["Checkpoint 1\n(dev, v2.2)", "Check-in 2\n(gold, v5.2)"], [cp1.f1, now.f1], 0.5,
                  color=[s.NEUTRAL, s.CONTENT])
    for b in bars:
        ax.annotate(f"{b.get_height():.1%}", (b.get_x() + b.get_width() / 2, b.get_height()),
                    xytext=(0, 3), textcoords="offset points", ha="center", fontsize=10)
    ax.set_ylim(0, 1.05)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.grid(axis="x", visible=False)
    ax.set_title("Extractor: useful F1 (not like for like)", fontsize=10)
    ax = axes[1]
    stages = [("By-year test\n(pre-registered, 9)", by_year["content"]["score"], by_year["frequency"]["score"],
               s.CONTENT, "content"),
              ("LOSO, main\n(22)", loso["content"]["score"], loso["frequency"]["score"], s.CONTENT, "content"),
              ("Item onset\n(post hoc, 22)", onset["content"]["score"], onset["frequency"]["score"], s.ITEMS,
               "item_onset")]
    x = np.arange(len(stages))
    for i, (label, a, b, color, name) in enumerate(stages):
        ba = ax.bar(i - 0.2, a, 0.38, color=color)
        bb = ax.bar(i + 0.2, b, 0.38, color=s.FREQUENCY)
        for bar, txt in ((ba, f"{name} {a}"), (bb, f"freq {b}")):
            h = bar[0].get_height()
            ax.annotate(txt, (bar[0].get_x() + bar[0].get_width() / 2, max(h, 0)), xytext=(0, 3),
                        textcoords="offset points", ha="center", fontsize=8.5)
    ax.set_xticks(x, [st[0] for st in stages])
    ax.axhline(0, color=s.TEXT_SOFT, lw=0.8)
    ax.set_ylim(-1, 21)
    ax.set_ylabel("Score (hits − false alarms)")
    ax.grid(axis="x", visible=False)
    ax.set_title("Onset detection: candidate against frequency, at the −4 limit", fontsize=10)
    fig.suptitle("Figure 18. Progress at a glance", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    s.tag_post_hoc(fig, "Item onset is POST HOC. The by-year test is the pre-registered one; LOSO is the main one.")
    s.source_note(fig, "run reports, results_summary.json, loso_summary.json, loso_items_summary.json")
    return s.save(fig, out, "fig18_progress")


ALL = [fig09_weekly_grid, fig10_loso_timeline, fig11_scoreboard, fig12_early_limit, fig13_transform,
       fig14_bird_flu, fig15_item_signals, fig16_item_timeline, fig17_item_triggers, fig18_progress]
