"""Cover, Part I (foundations) and Part IV (viva preparation) of the discussion guide.

Every number is copied from the saved project files (report notebook outputs, models/it3_test_results.json,
ml_pipeline/iteration3/PIPELINE.md and *.json). Functions return HTML strings.
"""
import html
import re


def _fmt(text: str) -> str:
    t = html.escape(text)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", t)


def _md(text: str) -> str:
    return "".join(f"<p>{_fmt(p).replace(chr(10), ' ')}</p>" for p in text.strip().split("\n\n"))


def _table(head: list[str], rows: list[list[str]], cls: str = "") -> str:
    th = "".join(f"<th>{_fmt(h)}</th>" for h in head)
    body = "".join("<tr>" + "".join(f"<td>{_fmt(str(c))}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>'


# =========================================================================== cover
def cover() -> str:
    return """
<section class="cover">
  <div>
    <div class="kicker">MACHINE LEARNING PROJECT  /  STUDENT DISCUSSION GUIDE</div>
    <h1>Football player<br>market value</h1>
    <div class="sub">What is a player worth on 12 June, using only what was known then?</div>
    <div class="lede"><p>A study guide for the project discussion. It explains the report notebook and the
    Streamlit app line by line and answers six questions for every step: <b>What</b> does it do, <b>Why</b> did we
    use it, what <b>Output</b> did we get, how do we <b>interpret</b> it, what was the <b>Benefit</b>, and what are
    its <b>Limitations</b>.</p></div>
  </div>
  <dl>
    <dt>Data</dt><dd>Transfermarkt player, valuation and appearance tables (public Kaggle dataset), snapshot dates
      12 June 2022–2026</dd>
    <dt>Iteration 1</dt><dd>18,404 active players, random 80/20 split, HistGradientBoosting, 26 features.
      Test: R² 0.733 (log), median error 46.4%</dd>
    <dt>Iteration 3</dt><dd>116,296 player-snapshots; trained on 2022–2025, tested once on 2026 (19,364 players).
      LightGBM, 41 features. Test: R² 0.876, median error 25.2%, 80% range coverage 78.7%</dd>
    <dt>App</dt><dd>Streamlit, three pages: Fair value check, Value predictor, Data explorer</dd>
    <dt>Code covered</dt><dd><code>report/project_report.ipynb</code> (27 code cells) and the
      "Fair value check" page of <code>app/</code> (4 Python files); the two newer pages in summary</dd>
  </dl>
  <div class="foot">All outputs in this guide are copied from saved runs; nothing was retrained or re-scored to
    write it. Built by <code>discussion_guide/build_guide.py</code>, which fails if any line of that code is
    left unexplained.</div>
</section>
"""


# =========================================================================== how to use
def how_to_use(six) -> str:
    rows = "".join(
        f'<tr><td><b>{en}</b></td><td lang="ar" dir="rtl" style="text-align:right">{ar}</td><td>{d}</td></tr>'
        for (_, en, ar), d in zip(six, [
            "the action of the code: the step it performs, in plain words",
            "the reason for choosing this step or method instead of another",
            "the real result, copied from the saved run (numbers, table, figure)",
            "what the result means for the project, and how to read the figure",
            "the value it added: a decision it supported, a risk it removed",
            "what the method cannot do, its assumptions, and where it may mislead",
        ]))
    return f"""
<h1 class="part" id="howto">How to use this guide</h1>
<p>Each code step below follows the same pattern, matching the six discussion questions:</p>
<table><thead><tr><th>Question</th><th>In Arabic</th><th>What a good answer contains</th></tr></thead>
<tbody>{rows}</tbody></table>
<div class="box"><p><b>Line notes.</b> Every code block is printed with line numbers (01, 02, ...). Under it,
<code>L05</code> or <code>L05–08</code> explains that line or group of lines. Blank lines need no note; every
other line has one (the build checks this). For the chart file <code>fv_charts.py</code>, long styling
dictionaries are shown as an excerpt and explained as a whole.</p>
<p><b>Saved output.</b> The dashed box under a cell is the output saved in the notebook. It is not a new run.</p></div>
<h2 class="chapter">Contents</h2>
<ol class="toc">
<li><b>Part I. Foundations</b>: problem, data, pipeline, algorithms, validation, metrics, ranges, explanations,
leakage controls.</li>
<li><b>Part II. Notebook walkthrough</b>: the 27 code cells of <code>report/project_report.ipynb</code>.</li>
<li><b>Part III. App walkthrough</b>: <code>streamlit_app.py</code>, <code>fair_value.py</code>,
<code>app_pages/fair_value_check.py</code>, <code>fv_charts.py</code>; then the Value predictor and Data explorer
pages in summary.</li>
<li><b>Part IV. Viva preparation</b>: {len(QA)} questions with answers, demo script, requirement map,
limitations, references.</li>
</ol>
<h2 class="chapter">The project in 60 seconds</h2>
{_md('''
**Question.** Transfermarkt publishes a market value for every player. Can a model estimate that value from facts
about the player (age, position, league, minutes, goals, contract, value history), and give an honest range?

**Iteration 1 (the graded course tasks).** One snapshot (12 June 2026), 18,404 active players, random 80/20 split,
log target, HistGradientBoosting with 26 features. Test R² 0.733 but a median error of 46.4%: the 40% goal was missed.

**Iteration 3 (the improved model).** Yearly snapshots 2022–2026. Value history may only come from valuations at
least one year old, and form from the 12 months before the snapshot. Trained on 2022–2025 and scored **once** on
2026: median error 25.2% (copying last year's value: 33.3%), R² 0.876, 80% range coverage 78.7%.

**App.** "Fair value check" compares Transfermarkt's 2026 value with the model's value and range for 19,364 players
and labels each one below, within or above the range. "Value predictor" runs the saved model on changed or new inputs,
and "Data explorer" shows the data analysis.
''')}
"""


# =========================================================================== part I
def foundations() -> str:
    out = ['<h1 class="part" id="part1">I. Foundations</h1>']

    out.append('<h2 class="chapter">1. The problem</h2>')
    out.append(_md('''
**Type of task:** supervised **regression**: the target is a number (euros).

**Users:** scouts and analysts who want a second opinion on a player's value, with a range instead of one number.

**Target:** `market_value_in_eur`, modelled as `log1p(value)` and turned back with `expm1`. Values run from €10K
to €200M, so the log turns ratios into differences: a 50% error counts the same for a cheap and an expensive player.

**Prediction unit:** one player on one snapshot date (12 June). **Population:** players active in the season before
the snapshot who have a Transfermarkt value.
'''))
    out.append(_table(["", "Iteration 1", "Iteration 3"], [
        ["Snapshot", "one: 12 June 2026", "five: 12 June 2022, 2023, 2024, 2025, 2026"],
        ["Rows", "18,404 players", "116,296 player-snapshots (development 96,932; test 19,364)"],
        ["Split", "random 80/20 (14,723 / 3,681)", "by time: train 2022–2025, test 2026"],
        ["Model", "HistGradientBoosting (scikit-learn)", "LightGBM, absolute-error (L1) loss"],
        ["Features", "26 (16 numeric, 5 flags, 5 categorical) → 133 columns",
         "41 (33 numeric, 3 flags, 5 categorical)"],
        ["Range", "split-conformal ±1.0159 on log scale (×/÷ 2.76)",
         "spread model + league × player type, shrunk (k = 300)"],
        ["Test result", "R² 0.733, median APE 46.4%", "R² 0.876, median APE 25.2%, coverage 78.7%"],
    ], "grid"))

    out.append('<h2 class="chapter">2. Data</h2>')
    out.append(_md('''
**Source:** the public Transfermarkt dataset on Kaggle (tables `players`, `player_valuations`, `appearances`,
`games`, `clubs`, `competitions`). The raw `players.csv` has 50,149 players × 26 columns.

**Main cleaning (iteration 1):** keep players active in 2025 with a value (18,404); drop the career-peak value
`highest_market_value_in_eur` (leakage); drop IDs, URLs and free text; set impossible heights (< 150 cm) to missing;
keep outliers (real stars) and use the log instead. Missing cells 44,966 → 4,147.
'''))
    out.append(_table(["Feature group (iteration 3)", "Examples", "Rule that prevents leakage"], [
        ["Value history", "`prev_log_value`, `prev_peak_log_value`, `prev_trend_1y`, `prev_n_valuations`",
         "only valuations dated **at least 365 days** before the snapshot"],
        ["Recent form", "games, minutes, goals, assists, yellow cards, per-90 rates, minutes share",
         "matches in the 12 months before the snapshot"],
        ["Older form and career", "`games_y2` … `assists_y2`, `career_games`, `career_years`",
         "12–24 months before; career totals up to the snapshot"],
        ["Minutes by competition", "league, domestic cup, European cup, national-team tournaments, other",
         "12 months before the snapshot"],
        ["Club strength", "`club_ppg`, `club_gd_pg`, `club_last_pos`", "the club's results before the snapshot"],
        ["Teammates", "`teammates_mean_log_value_1y`, `teammates_n_valued`", "teammates' values at least a year old"],
        ["Profile", "age, height, position, role, foot, league, nationality", "known on the snapshot date"],
        ["Flags", "`no_league`, `has_prev_value`, `has_club_results`", "say *why* a value is missing"],
    ]))
    out.append(_md('''
Removed on purpose in iteration 3: international caps and contract end date, because the dataset only stores
their **current** value, which would leak future information into older snapshots.
'''))

    out.append('<h2 class="chapter">3. Pipeline (16 steps, with four approval checkpoints)</h2>')
    out.append(_table(["Phase", "Steps", "Checkpoint before moving on"], [
        ["Understand", "1 inspect data · 2 exploratory analysis · 3 problem contract (target, metric, goals)",
         "A. contract agreed"],
        ["Prepare", "4 cleaning · 5 data engineering (snapshots) · 6 split · 7 features · 8 preprocessing",
         "B. model plan agreed"],
        ["Model", "9 baselines (dummy, copy last year, Ridge) · 10 training · 11 tuning · 12 evaluation",
         "C. choice frozen before the test"],
        ["Prove", "13 error analysis · 14 final test (once) · 15 deployment (app) · 16 monitoring plan",
         "D. wrap-up report"],
    ]))
    out.append(_md('''
The test set is frozen by `ml_pipeline/guard.py`: it stores a fingerprint of the test rows and a counter
`test_touches`. A second scoring is refused. Counters today: **iteration 1 = 3** (incident E11: two automatic test
runs re-scored the same frozen model after the one real scoring; same result, nothing chosen from it) and
**iteration 3 = 1**.
'''))

    out.append('<h2 class="chapter">4. Algorithms</h2>')
    out.append(_table(["Model", "Idea", "Why we tried it", "Weakness"], [
        ["Dummy (median)", "always predicts the training median", "the floor: every model must beat it",
         "ignores all features"],
        ["Copy last year (it. 3)", "this year's value = the value a year earlier", "the honest real-world baseline",
         "no value for new players; ignores form"],
        ["Ridge", "linear regression with an L2 penalty on coefficients", "simple, explainable reference",
         "only straight-line effects (we add `age_sq`)"],
        ["Random Forest", "average of many deep trees on bootstrap samples (bagging)", "robust, little tuning",
         "overfits here (train−CV gap 0.23); large; cannot extrapolate"],
        ["HistGradientBoosting", "trees added one by one, each fixing the previous errors; binned features",
         "usually best on tables; fast; early stopping", "more settings; can overfit"],
        ["LightGBM (chosen, it. 3)", "gradient boosting with leaf-wise growth and native categories",
         "fast on 97K rows; L1 loss is robust to extreme values", "many settings; needs a careful validation design"],
        ["XGBoost, CatBoost", "other gradient-boosting libraries", "checks that the choice is not library luck",
         "26.0–26.1%: close, not better"],
    ]))
    out.append(_table(["Setting", "Iteration 1: HistGB", "Iteration 3: LightGBM", "Meaning"], [
        ["trees", "`max_iter` 800", "`n_estimators` 1,000", "number of boosting rounds"],
        ["learning rate", "0.0688", "0.0149", "step size of each tree (smaller = slower, smoother)"],
        ["tree size", "`max_leaf_nodes` 31", "`num_leaves` 127", "how complex one tree can be"],
        ["min. leaf size", "`min_samples_leaf` 40", "`min_child_samples` 10", "stops leaves for very few players"],
        ["regularisation", "`l2_regularization` 1", "`reg_lambda` 1.0", "shrinks leaf values"],
        ["randomness", "–", "`subsample` 0.85, `colsample_bytree` 0.9", "rows / columns sampled per tree"],
        ["loss", "squared error", "absolute error (`regression_l1`)", "L1 targets the median, robust to outliers"],
        ["categories", "one-hot", "native; `cat_smooth` 30, `min_data_per_group` 100", "how leagues etc. are split"],
    ]))

    out.append('<h2 class="chapter">5. Validation design</h2>')
    out.append(_md('''
**Iteration 1:** 5-fold cross-validation on the 14,723 training players for every choice (model, settings, range
method). The 3,681 test players were scored once at the end.

**Iteration 3:** a random split would leak, because the same player appears in several snapshots (his 2025 row
would sit in training while his 2024 row is in validation). So validation is **forward in time**:
fold 1 = train 2022–2023 → validate 2024; fold 2 = train 2022–2024 → validate 2025. Then refit on 2022–2025 and
score 2026 once. This copies real use: learn from the past, value players today.

**Goals were written before testing.** Iteration 3: median error ≤ 30%, R² ≥ 0.85, clearly better than copying last
year, and range coverage 75–85% overall and for every player type. All met on 2026.
'''))

    out.append('<h2 class="chapter">6. Metrics</h2>')
    out.append(_table(["Metric", "Formula (simple)", "How to read it"], [
        ["R² (log)", "1 − Σ(y − ŷ)² ÷ Σ(y − ȳ)²",
         "share of the differences in log value the model explains; 1 = perfect, 0 = no better than the mean"],
        ["MAE (log)", "mean |y − ŷ| on log values",
         "typical error factor ≈ e^MAE: 0.63 → ×1.9 (it. 1 test); 0.38 → ×1.46 (it. 3 test)"],
        ["RMSE (log)", "√ mean (y − ŷ)²", "like MAE but punishes big misses more"],
        ["MAE (€)", "mean |value − estimate| in euros", "dominated by expensive players"],
        ["Median APE", "median of |estimate − value| ÷ value", "**main metric**: half the players are closer than this"],
        ["Coverage", "share of players with low ≤ value ≤ high", "should be ≈ 80% for an 80% range"],
        ["Off by > 2×", "share with estimate > 2 × value or < value ÷ 2", "15.5% on the 2026 test"],
    ]))

    out.append('<h2 class="chapter">7. Ranges (uncertainty)</h2>')
    out.append(_md('''
**Iteration 1: split-conformal.** Take the out-of-fold errors on the log scale; q = the 80th percentile of their
absolute size = **1.0159**. Range = [estimate − q, estimate + q] on the log scale = estimate ÷ 2.76 to × 2.76.
Coverage 80.0% overall; the same width for everyone. Compared with quantile models (73.8%, collapses to 29.6% for
stars) and CQR (80.0% but wider).

**Iteration 3: spread model + league × player type.** A second LightGBM (`it3_spread.txt`) predicts how big each
player's error is likely to be; the edges are then set from earlier years' errors for each league × player-type cell
(young ≤ 21, no value history, rest), shrunk toward the player-type value when a cell has few players (k = 300).
Chosen on development years: 78.6% overall, player types within 1.5 points of 80%, 19 of 33 leagues in 75–85%,
median high ÷ low ≈ 2.7. On 2026: **78.7%**, player types 77.9–78.8%, 16 of 33 leagues in 75–85%.
'''))

    out.append('<h2 class="chapter">8. Explaining the model (XAI)</h2>')
    out.append(_md('''
**Permutation importance (global):** shuffle one feature and measure how much CV R² drops. Iteration 1: league 0.179,
age 0.161, contract 0.081.

**SHAP (global and per player):** splits each prediction into a starting value (average player) plus one push per
feature. On the log scale a push is a multiplier: +0.69 ≈ ×2. The app shows the six biggest pushes per player
(computed with LightGBM's `pred_contrib`).

**Limits:** both explain **the model**, not football; related features share credit; neither proves cause and
effect.
'''))

    out.append('<h2 class="chapter">9. Leakage controls (say these clearly)</h2>')
    out.append(_table(["Risk", "Control"], [
        ["Target in the features", "removed the career-peak value; value history must be ≥ 365 days old"],
        ["Future information", "form windows end on the snapshot date; caps and contract dropped in iteration 3 "
         "(only today's values exist)"],
        ["Test set used for choices", "all choices on CV / forward folds; guard counter; goals fixed before testing"],
        ["Preprocessing fitted on test", "pipeline fitted on training data only, then `transform` everywhere"],
        ["Same player in train and validation", "iteration 3 validates forward in time"],
        ["Report changing results", "SHA-256 fingerprints of 58 files before and after (notebook section 6.1)"],
    ]))
    return "\n".join(out)


# =========================================================================== part IV
QA = [
    ("What problem does the project solve?",
     "It estimates a football player's Transfermarkt market value from his data and gives an honest 80% range, so "
     "a scout can see whether a published value is in line with what similar players are worth."),
    ("Why regression and not classification?",
     "The target is a continuous amount in euros. Value bands would throw away information and make errors at band "
     "edges look huge or tiny."),
    ("Why predict log1p(value)?",
     "Values are extremely skewed (skewness 8.07; mean €2.96M vs median €0.6M). On the log scale skewness is 0.41, "
     "errors become relative, and stars do not dominate training. `log1p` also handles 0 safely."),
    ("What is the downside of the log target?",
     "Turning a log prediction back with expm1 gives a median-like value, not a mean; euro MAE is not what the model "
     "optimised; and percentage errors stay large for cheap players with round floor values (€10K, €25K)."),
    ("Why did you keep the outliers?",
     "They are real stars, not mistakes. Deleting them would make the model useless for the players scouts care about "
     "most. The log scale reduced IQR outliers in the target from 2,387 to 176."),
    ("What is data leakage and where could it happen here?",
     "Using information at training time that would not be available when predicting. Here: the career-peak value "
     "(contains the answer), current caps and contract in old snapshots, a valuation dated on the snapshot day, and a "
     "random split with the same player in several years."),
    ("Why was iteration 1 a random split but iteration 3 a time split?",
     "Iteration 1 had one snapshot, so each player appeared once and a random split was fair. Iteration 3 has five "
     "snapshots; the same player appears in several, so only a forward-in-time split is honest and matches real use."),
    ("Why did the test counter of iteration 1 reach 3?",
     "Incident E11: after the one real scoring, two automatic test runs re-scored the same frozen model by mistake. "
     "The result was identical (R² 0.7335) and no decision was taken from it. It is documented, not hidden."),
    ("How did you choose HistGradientBoosting in iteration 1?",
     "By 5-fold CV on training data: HistGB 0.7256 ± 0.0046, Random Forest 0.6862 (gap 0.23 = overfit), Ridge 0.6861, "
     "dummy −0.0118. The test set played no part."),
    ("Why LightGBM in iteration 3?",
     "Best mean median error on the two forward folds (25.66%), slightly ahead of HistGB (25.91%), XGBoost (26.03%) "
     "and CatBoost (26.12%). The blend of the top models was not better on both folds, so the pre-set rule kept the "
     "single model."),
    ("What does R² 0.876 mean?",
     "The model explains about 88% of the variation in log value across the 2026 players. It is on the log scale; it "
     "does not mean 88% of euros are right."),
    ("Why is median absolute % error your main metric?",
     "It is in a unit a scout understands (\"half the players are within 25%\"), it is not driven by a few stars, and "
     "it treats cheap and expensive players alike."),
    ("Why is the copy-last-year baseline important?",
     "It is the simplest realistic rule. A model that cannot beat it adds no value. Iteration 3 beats it by 8 points "
     "(25.2% vs 33.3%); iteration 1, without value history, scored worse than it (46.4%)."),
    ("How does the 80% range work?",
     "Iteration 1: estimate ×/÷ 2.76, from the 80th percentile of out-of-fold log errors (split-conformal). Iteration "
     "3: a spread model predicts each player's uncertainty, and the edges are calibrated per league × player type "
     "from earlier years' errors."),
    ("Is the range correct for every player?",
     "No. 80% is a rate over many players: about 1 in 5 falls outside by design. It holds overall (78.7%) and per "
     "player type, but only 16 of 33 leagues landed in 75–85% in 2026."),
    ("Why does coverage differ by league?",
     "Transfermarkt revalues each league at its own time, so a league's error moves as a block from year to year "
     "(correlation of league bias 2024 vs 2025 only 0.22). That timing cannot be known without today's value."),
    ("Which features matter most?",
     "Iteration 1: league, age, contract months, games, nationality. Iteration 3: value history first (last year's "
     "log value correlates 0.90 with this year's), then form, age, league and club strength."),
    ("How do you explain one player's estimate?",
     "With SHAP: start from an average player's value and multiply by each feature's effect, e.g. \"value a year "
     "earlier ×1.85\", \"age ×0.70\". The app shows the six biggest."),
    ("Is SHAP proof that a feature causes the value?",
     "No. It explains how the model uses the feature. Correlated features share credit, and the model can learn "
     "patterns that are not causal."),
    ("Where is the confusion matrix (truth table)?",
     "A confusion matrix is for classification, and this project is regression: it predicts euros, not a class. "
     "Section 5.6 gives the closest thing: players sorted into four value groups, true against predicted. 89.8% are "
     "in the right group (always guessing 'under €1M' gives 63.0%). The groups were made for reading only, not for training."),
    ("Where does the model fail?",
     "Young breakouts and players without value history (~50% error on 2025 validation), and some leagues (C1, ARG1 "
     "~43%). 15.5% of 2026 players are off by more than 2×; the worst cases are mostly under-valued young players "
     "without match data."),
    ("Is the model biased against a league or nationality?",
     "Iteration 1 checked 33 leagues and 38 nationalities: none flagged; leans stay within about ±15% (PO1 +15.1%, "
     "MEX1 −11.3%). Smaller groups were not checked."),
    ("What do 'below', 'within' and 'above' mean in the app?",
     "Whether Transfermarkt's value is below the range's low edge, inside the range, or above its high edge. In 2026: "
     "15,275 within, 2,267 below, 1,822 above."),
    ("Does 'below range' mean a bargain?",
     "Not necessarily. Transfermarkt may know about an injury, a contract or form after June 2025 that the data "
     "cannot see. A gap is a question for a scout, not an answer."),
    ("Does the app run the model?",
     "It depends on the page. Fair value check does not: it reads the `models/fv_*` tables that "
     "`scripts/build_fair_value_data.py` wrote once. Value predictor does: it runs the saved LightGBM model on inputs "
     "you change or type in. No page trains a model or computes a score on the 2026 test, so the test stays used once."),
    ("How did you make sure the app and the report agree?",
     "The report's section 5.5 runs the app's own code; the app's logic lives in modules covered by `tests/`; and the "
     "verdict counts (15,275 / 2,267 / 1,822) match between the report and the app."),
    ("What would you do with more time?",
     "Add data the model cannot see now (injuries, contract length at each date, transfer fees), model young "
     "players separately, and re-calibrate the range each year from the latest errors."),
    ("Why not a neural network?",
     "For tens of thousands of rows of mixed tabular data, gradient-boosted trees are usually more accurate, need "
     "less tuning and are easier to explain."),
    ("How did you tune hyperparameters?",
     "Iteration 1: a search scored by 5-fold CV. Iteration 3: a search scored on the two forward folds "
     "(`it3_search.csv`); the test year was never used."),
    ("What is the difference between validation and test?",
     "Validation is used many times to choose models and settings. The test is a locked final exam, used once, so "
     "its result is an unbiased estimate of performance on new data."),
    ("What is the remaining weakness in the iteration-3 test design?",
     "Iteration 2 had already looked at 2026 values when LightGBM and the per-league range idea were first chosen, so "
     "a small selection bias remains. Settings were re-tuned on 2024/2025 only to limit it."),
    ("How would you monitor the model in production?",
     "With each new download: score the frozen model once on the new snapshot, compare to copying last year, check "
     "coverage per player type, and watch input drift (share without matches, league unknown, no value history). "
     "Retrain or investigate if the error is above 30% or the gap to the baseline falls below 5 points."),
    ("What is the single most important lesson?",
     "Better information beat a better algorithm: adding value history and a forward-in-time design cut the "
     "typical error from 46% to 25%, while switching between boosting libraries changed it by less than half a point."),
]


def viva() -> str:
    out = ['<h1 class="part" id="part4">IV. Viva preparation</h1>',
           f'<h2 class="chapter">{len(QA)} likely questions with answers</h2>']
    for i, (q, a) in enumerate(QA, 1):
        out.append(f'<div class="qa"><div class="q">Q{i}. {html.escape(q)}</div>{_md(a)}</div>')

    out.append('<h2 class="chapter">Live demo script (5 minutes)</h2>')
    out.append(_table(["Step", "Action", "What to say"], [
        ["1", "In a terminal at the repository folder: `.\\.venv\\Scripts\\python.exe -m streamlit run "
              "app\\streamlit_app.py` (or VS Code: Run and Debug ▶). Open http://localhost:8501.",
         "Fair value check reads saved 2026 predictions; the app never trains a model."],
        ["2", "Market board with no filter.",
         "19,364 players, 79% inside their range, 2,267 (12%) below, 1,822 (9%) above, typical gap −1%."],
        ["3", "Filter League = Premier League; click a dot far from the diagonal.",
         "The dot's distance from the diagonal is the disagreement; the click opens the player."],
        ["4", "Player view: rail, tiles, reasons, history.",
         "Pin inside the dashed lines = within range. Reasons are SHAP pushes shown as ×factors. The dashed line in "
         "the history is where the model's knowledge stops (12 June 2025)."],
        ["5", "'Can you trust it?'", "25% typical error vs 33% for copying last year, R² 0.88, 78.7% inside the range; "
                                     "16 of 33 leagues in 75–85%; about 1 in 6 off by more than 2×."],
        ["6", "Player view → 'Try a what-if'; change his minutes or goals.",
         "This page runs the saved model. The amber value is hypothetical, not a market value."],
        ["7", "Open `report/project_report.pdf`, sections 5.4 and 5.6.",
         "Iteration 1 → 3: 46.4% → 25.2% median error; 89.8% of players in their true value group."],
    ]))
    out.append(_md('''
Stop the app with Ctrl+C in the terminal (or Shift+F5 in VS Code). Run the tests with
`.\\.venv\\Scripts\\python.exe -m pytest tests`.
'''))
    return "\n".join(out)


def checklist() -> str:
    out = ['<h2 class="chapter">Requirement map</h2>']
    out.append(_table(["Requirement", "Where it is answered", "Key evidence"], [
        ["Task 1: data understanding and cleaning", "notebook 1.1–1.5; Part II cells 02–06 (01 = setup)",
         "50,149 → 18,404 rows; 5 cleaning checks True; skewness 8.07 → 0.41"],
        ["Task 2: feature engineering and preprocessing", "notebook 2.1–2.4; cells 07–10",
         "19 added / 12 removed / 7 kept; 26 → 133 columns; 0 missing"],
        ["Task 3: models, tuning, evaluation", "notebook 3.1–3.5; cells 11–15",
         "CV HistGB 0.7256; test R² 0.7335; permutation importance"],
        ["Task 4: uncertainty, explanation, fairness", "notebook 4.1–4.4; cells 16–19",
         "conformal 80.0%; calibration gap 0.05; SHAP; 0 groups flagged"],
        ["Iteration 3: improved, time-based model", "notebook 5.1–5.4; cells 20–23",
         "validation 25.66%; test 25.2%, R² 0.876, coverage 78.7%; all 5 goals met"],
        ["Deployment / app", "notebook 5.5 (cell 24); Part III", "three pages; 109 tests"],
        ["Bonus: skewness, pairplot, PCA, clusters", "`report/eda_report.html`; page Data explorer",
         "market value skewness 9.62 → 0.55 with the log"],
        ["True vs predicted table", "notebook 5.6 (cell 25)", "89.8% in the true value group; always guessing 'under €1M': 63.0%"],
        ["Integrity", "notebook 6.1–6.2 (cells 26–27); Part I §9", "58 files unchanged; counters 3 and 1"],
    ]))
    out.append('<h2 class="chapter">Limitations to state in the discussion</h2>')
    out.append(_md('''
The target is **Transfermarkt's opinion**, not a real transfer fee, so the model learns to imitate expert
estimates. The data cannot see injuries, contract length at each date, potential or hype, which explains most big
misses (young breakouts). Iteration 1's random split does not test the future; iteration 3 tests one future year
only. The 80% range holds overall and per player type, but not in every league. Explanations (permutation
importance, SHAP) describe the model, not causes. A small selection bias remains because iteration 2 looked at 2026
values before iteration 3 was designed.
'''))
    out.append('<h2 class="chapter">References</h2>')
    out.append('<ol>' + "".join(f"<li>{_fmt(r)}</li>" for r in [
        "Transfermarkt football data, public dataset on Kaggle (tables players, player_valuations, appearances, games, "
        "clubs, competitions).",
        "Pedregosa et al. (2011). Scikit-learn: Machine Learning in Python. JMLR 12. (Ridge, Random Forest, "
        "HistGradientBoosting, pipelines, permutation importance.)",
        "Ke et al. (2017). LightGBM: A Highly Efficient Gradient Boosting Decision Tree. NeurIPS.",
        "Lundberg & Lee (2017). A Unified Approach to Interpreting Model Predictions (SHAP). NeurIPS.",
        "Angelopoulos & Bates (2023). Conformal Prediction: A Gentle Introduction. Foundations and Trends in ML.",
        "Romano, Patterson & Candès (2019). Conformalized Quantile Regression. NeurIPS.",
        "Project files: `report/project_report.pdf`, `ml_pipeline/iteration3/PIPELINE.md`, "
        "`models/it3_test_results.json`.",
    ]) + "</ol>")
    return "\n".join(out)
