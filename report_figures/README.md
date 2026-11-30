# Report figures

Written for: the four of us, to put charts in the final report and slides, and to show the code behind them.

Every number in these charts is read from an output file. None is typed in by hand. `test_figures.py` checks that the
code reads the same numbers the report doc states. Several inputs are gitignored (the extractor runs, the pool reports),
so the figures can only be redrawn on a machine that has them.

```bash
# from this folder; any Python 3.11-3.13 with matplotlib 3.10 (3.15 does not work with matplotlib 3.10)
python make_figures.py               # all 18 PNGs into figures/
python make_figures.py --only fig03  # one figure
python -m unittest test_figures      # 6 checks against the report's numbers
```

Colours follow the role, never the chart: content is blue, frequency is orange, the item signals are aqua and the
calendar is grey. Every chart designed after the results carries a red **POST HOC** stamp.

| File | Shows | Reading |
|---|---|---|
| `fig01_funnel` | Articles left after each step, 360,407 down to 9,360 useful | Most records fall outside a season window or a cohort country. One useful article in four of those sent to the LLM. |
| `fig02_country_coverage` | Frequency articles and articles with items per country (log scale) | USA dominates. BRA, KEN and IDN have almost no content, so the tests use USA, AUS and IND (22 seasons). |
| `fig03_confusion_useful` | Task 1 confusion matrices, Checkpoint 1 and now | Misses fell from 25% to 13% of useful articles, false alarms from 4.7% to 3.3%. Not like for like: new gold set, prompt and model. |
| `fig04_useful_metrics` | Precision, recall, F1 and accuracy, Checkpoint 1 and now | F1 79.0% to 89.3% (95% interval 86.5 to 91.5). The biggest gain is recall. |
| `fig05_items_by_kind` | Items found, missed and extra, per kind | Trends cause most misses (207 of 459) and most extras. Counts are found well. |
| `fig06_field_accuracy` | Share of matched items with each field right (pooled) | Dates and trend words are the weak spots. Start date 86.0% pooled; the doc's 85% is the per-article mean. |
| `fig07_article_outcomes` | How each gold article came out | 44% of useful articles have every item found; 17% have none found. 97% of not-useful articles get no items. |
| `fig08_provider_check` | Fireworks and DeepSeek on the same 200 articles | Same answers within 0.6 points, so the two halves of the pool run can be combined. |
| `fig09_weekly_signals_grid` | Weekly freq_articles and content_articles in all 22 seasons, with first alarms | Each line is scaled to its own peak, so the shapes compare, not the sizes. Markers show where each side first alarmed. |
| `fig10_loso_alarm_timeline` | First alarm week per season, content and frequency (LOSO) | Content alarms in the hit window in 12 seasons, frequency in 7. Score 11 vs 5, p = 0.61. |
| `fig11_scoreboard` | Hits and false alarms in every evaluation | A (pre-registered by-year): content 0, frequency 3. B (main, LOSO): 11 vs 5. C (post hoc item signals): 18 vs 5, calendar 5. Always show A next to B. |
| `fig12_early_limit` | Score against the early limit, LOSO and by-year (post hoc) | From −5 on, content wins most LOSO seasons (p = 0.004). Chosen after the results, so descriptive only. |
| `fig13_transform` | Score with Anscombe, log and raw counts (post hoc) | Log agrees with Anscombe; raw counts reverse LOSO. |
| `fig14_bird_flu_check` | Content signal locked, with and without bird flu (post hoc) | Without bird flu content still beats frequency at every limit from −4 on (10 vs 5 at −4). |
| `fig15_item_signals` | Each item series and the item onset alarm against frequency (post hoc) | item_onset scores 18 against 5. The calendar, with no news, also scores 5. |
| `fig16_item_alarm_timeline` | Item onset, frequency and calendar alarm per season (post hoc) | Every USA and AUS season is caught; IND holds both misses and the one false alarm. |
| `fig17_item_triggers` | Grade at the alarm and which series alarmed (post hoc) | A suspicion series is in 13 of the 20 alarms, so the result leans on suspected cases. |
| `fig18_progress` | Headline numbers in order: extractor F1, by-year, LOSO, item onset | The one-slide summary. Item onset is post hoc and the by-year test favours frequency; both are labelled. |

## Sources

| Figures | Files |
|---|---|
| 1 | `repo/output/pool/dedup_report.json`, `season_assignment_report.json`, `usefulness_filter/output/filter_decisions.csv`, `llm-extractor/results/pool_combined/summary.json` |
| 2 | `flu_signal/output/tables_report.json` |
| 3, 4 | `archive/repo-llm/.../run_20261019_211120/row_results.csv` (Checkpoint 1), `llm-extractor/results/run_20261106_154751/` (now) |
| 5 to 7 | `run_20261106_154751/kind_error_summary.csv`, `field_error_summary.csv`, `article_metrics.csv` |
| 8 | `fireworks_gold_sub200/` and `run_20261106_205756/` `evaluation_summary.json` |
| 9 to 14 | `flu_signal/output/`: `weekly_signals.csv`, `loso_results.csv`, `loso_summary.json`, `results_summary.json`, `post_hoc_early_limit.csv`, `post_hoc_transform.csv` |
| 15 to 18 | `flu_signal/output/loso_items_summary.json`, `loso_items_seasons.csv`, `loso_items_triggers.csv` (content-signals branch) |
