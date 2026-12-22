"""Explanations for every code cell of report/project_report.ipynb (keys = notebook cell index).

"lines": {"a" or "a-b": text}. Every non-blank code line must be covered (build_guide.py checks this).
"six":   the six discussion questions: what, why, output, interpretation, benefit, limitations.
All numbers are copied from the notebook's saved outputs.
"""

INTRO = """
The report notebook reads the final data, saved models and result tables of the whole project and checks that they
agree. It **does not retrain or re-score any model**. Each code cell below is shown exactly as written, followed by a
note for every line (L01, L02, ...), the output saved in the notebook, and the six discussion answers.

Note for this discussion repository: some files the report reads (the raw `players.csv`, the Task 2 tables and
`app/predictor.py`) live only in the main project repository. The saved outputs shown here come from the run in that
repository; you can read them here, but re-running the notebook needs the main repository.
"""

CELLS = {
    # ------------------------------------------------------------------ 0.1 setup
    2: {
        "summary": "Setup: libraries, folders, one plot style, helper functions and a 'before' fingerprint.",
        "lines": {
            "1": "`hashlib` makes SHA-256 fingerprints of files (used to prove no file was changed).",
            "2": "`json` reads the saved model cards and result files (`.json`).",
            "3": "`sys` lets section 5.5 add the project folder to Python's import path.",
            "4": "`Path` builds file paths that work on Windows, Mac and Linux.",
            "6": "`joblib` loads saved scikit-learn pipelines (`.joblib` files).",
            "7": "`matplotlib.pyplot` draws the report's charts.",
            "8": "`numpy` gives fast maths: `log1p`, `expm1`, `sqrt`, `isnan`, `inf`.",
            "9": "`pandas` holds tables (DataFrames) and reads CSV files.",
            "10": "`Image` and `display` show saved PNG figures and tables nicely inside Jupyter.",
            "12": "`ROOT` is the project root seen from the `report/` folder (one level up).",
            "13-15": "Folders for the data, the processed (model-ready) data and the saved models.",
            "16": "`NB_OUT`: tables and figures saved by the four course notebooks (Tasks 1–4).",
            "17-18": "The two guard files. Each one stores the fingerprint of a locked test set and counts how "
                     "often it was scored (`test_touches`).",
            "20-22": "`OUT` and `FIG` are where this report saves its own tables and figures; `mkdir(parents=True, "
                     "exist_ok=True)` creates them if missing and does nothing if they exist.",
            "24": "`SEED = 42`: the fixed random seed used by the project (kept here for reference).",
            "25-26": "Value bands for the target: < €0.5M, €0.5–2M, €2–10M, €10–50M, > €50M (`np.inf` = no upper "
                     "limit) and their labels.",
            "28-32": "One colour per model, the same as in the course notebooks, so a model always has the same "
                     "colour; `IT3_COLOR` (violet) marks iteration 3.",
            "33-34": "One chart style: no top/right frame, a light grid, bold titles.",
            "35-38": "Pandas display options: up to 30 columns, wide tables, full text in cells (never '...'), and "
                     "numbers with thousands separators and 4 decimals.",
            "41-42": "`sha256(path)`: reads a file's bytes and returns its fingerprint. Changing a single byte "
                     "changes the fingerprint.",
            "45-47": "`tracked_files()`: every file in `data/processed/` and `models/` (sorted, so the order is "
                     "always the same) plus the two guard files.",
            "50-52": "`save_fig()`: saves a figure to `report_output/figures/` at 120 dpi with tight borders, then "
                     "shows it.",
            "55-56": "`show_saved()`: shows a PNG that a course notebook already saved, without redrawing it.",
            "59": "`HASHES_BEFORE`: the fingerprint of every protected file, taken **before** the report does "
                  "anything. Section 6.1 compares against it.",
            "60-61": "Print how many files are protected and where the report writes.",
        },
        "six": {
            "what": "Imports the libraries, defines all folders, sets one plot style and display format, defines "
                    "four helper functions, and fingerprints the 58 protected files.",
            "why": "Putting paths and style in one place keeps every section consistent. The fingerprint is taken "
                   "first so that section 6.1 can prove the report changed no data, no model and no test-set lock.",
            "output": "`Files fingerprinted: 58` and `Report outputs go to: report_output`.",
            "interpretation": "58 files (processed data, saved models and the two guard files) are now watched. The "
                              "report only writes inside `report_output/`.",
            "benefit": "A reproducible, read-only report: anyone can check that the numbers were read, not "
                       "re-tuned. Fixed colours make the charts easy to compare across sections.",
            "limitations": "A fingerprint proves a file did not change; it does not prove the file is correct. The "
                           "relative paths assume the notebook is run from the `report/` folder.",
        },
    },
    # ------------------------------------------------------------------ 1.1 load
    4: {
        "lines": {
            "1": "Read the raw Transfermarkt file `players.csv` into the table `raw` (the header row becomes the "
                 "column names).",
            "2": "Read the cleaned file written by Task 1 into `clean`.",
            "4-5": "Print the shape (rows, columns) of both tables.",
        },
        "six": {
            "what": "Loads the raw dataset and the cleaned dataset and prints their sizes.",
            "why": "A first sanity check: the files exist and have the expected size before any analysis.",
            "output": "Raw `players.csv`: **(50,149, 26)**. Task 1 clean file: **(18,404, 15)**.",
            "interpretation": "The raw file has 50,149 players and 26 columns. After choosing the scope and cleaning, "
                              "18,404 players (about 37%) and 15 columns remain: 11 columns were removed.",
            "benefit": "Confirms that the rest of the report works on the right files.",
            "limitations": "A shape does not check the content. The data is one source (Transfermarkt, via Kaggle, "
                           "snapshot up to 12 June 2026); its values are expert estimates, not real transfer fees.",
        },
    },
    # ------------------------------------------------------------------ 1.2 features and target
    6: {
        "lines": {
            "1-6": "Build a profile table with one row per raw column: its data type (as text), number of missing "
                   "cells, % missing (rounded to 1 decimal) and number of distinct values.",
            "7": "Show the profile table.",
            "9": "`pd.cut` puts each player's value into one band. `right=False` means each band includes its lower "
                 "edge but not its upper edge, e.g. [€0.5M, €2M).",
            "10": "Count players per band, keep the bands in their natural order (`reindex`) and make a table.",
            "11": "Add each band's share of all players in %, rounded to 1 decimal.",
            "12-13": "Print a heading and show the band table.",
            "14-15": "Print the median and the mean market value with thousands separators.",
        },
        "six": {
            "what": "Profiles every raw column (type, missing values, distinct values) and shows how the target is "
                    "spread across value bands.",
            "why": "Cleaning needs to know each column's type and gaps; the shape of the target decides the "
                   "transformation and the metric.",
            "output": "Missing values are concentrated in a few columns: `international_caps` and "
                      "`international_goals` 61.4%, `current_national_team_id` 93.5%, `agent_name` 46.5%, "
                      "`contract_expiration_date` 37.0%, the target `market_value_in_eur` 17.2% (8,621 players). "
                      "Target bands: < €0.5M **8,077 (43.9%)**, €0.5–2M 5,532 (30.1%), €2–10M 3,469 (18.8%), "
                      "€10–50M 1,197 (6.5%), > €50M **129 (0.7%)**. Median **€600,000**, mean **€2,964,028**.",
            "interpretation": "74% of players are worth under €2M, and the mean is about 5× the median: the target "
                              "is extremely right-skewed. Missing values carry meaning (missing caps usually means "
                              "the player was never capped).",
            "benefit": "Justifies three later decisions: model the log of the value, judge the model by the median "
                       "% error, and add 'missing' flags instead of deleting rows.",
            "limitations": "Descriptive only. The missing-% is measured on all 50,149 raw players, including players "
                           "outside the scope. The band edges are our choice.",
        },
    },
    # ------------------------------------------------------------------ 1.3 scope and cleaning
    8: {
        "lines": {
            "1": "Scope filter: keep players whose last season is 2025 (active) **and** who have a market value.",
            "2-5": "Print how many players are left after each step and how many rows the clean file has.",
            "6": "Compare the sets of `player_id`: `True` means the clean file contains exactly the in-scope players.",
            "8-16": "Five cleaning rules, each turned into True/False: the leakage column is gone, no height is "
                    "below 150 cm, no `player_id` is duplicated, the target is never missing, caps are never missing.",
            "17-18": "Print a heading and show the five checks.",
            "20-21": "Show the before/after quality table that Task 1 saved.",
        },
        "six": {
            "what": "Repeats the scope rule on the raw file and checks the saved clean file against the cleaning "
                    "rules.",
            "why": "To prove the cleaning decisions were really applied, especially the removal of "
                   "`highest_market_value_in_eur` (the career-peak value, which contains the answer).",
            "output": "50,149 raw → 22,292 active → **18,404** active with a value = 18,404 clean rows; "
                      "`Same players: True`; all five checks `True`. Quality: columns 26 → 15, missing cells "
                      "44,966 → 4,147, heights < 150 cm 8 → 0, leakage columns 1 → 0, duplicates 0 → 0.",
            "interpretation": "Cleaning removed no in-scope player, only columns and impossible values. 3,888 active "
                              "players (22,292 − 18,404) have no market value, so they are out of scope: a missing "
                              "target cannot be filled in.",
            "benefit": "No target leakage, and 91% fewer missing cells. Every rule is checked by code, not just "
                       "described.",
            "limitations": "The checks only cover the rules we chose. The 150 cm limit is a judgement. The model "
                           "cannot say anything about players without a value. The remaining 4,147 missing cells "
                           "are filled later by the preprocessing pipeline.",
        },
    },
    # ------------------------------------------------------------------ 1.4 outliers and log
    10: {
        "lines": {
            "1": "`value`: the market value column of the clean file.",
            "2-3": "Print the skewness of the raw value and of `log1p(value)` (= log(1 + value)). Skewness 0 means "
                   "symmetric; large positive means a long right tail.",
            "5": "Create one figure with two side-by-side panels.",
            "6-7": "Left panel: histogram of the raw value in millions of euros, 60 bins.",
            "8-9": "Right panel: histogram of `log1p(value)`.",
            "10-11": "Tidy the layout and save the figure as `1_4_target_raw_vs_log.png`.",
            "13-14": "Show the outlier summary saved by Task 1 (IQR rule and |z| > 3 rule per column).",
        },
        "six": {
            "what": "Measures how skewed the target is, before and after the log, draws both histograms and shows "
                    "how many values each outlier rule would flag.",
            "why": "To choose between keeping, capping, removing or transforming extreme values.",
            "output": "Skewness **8.07** raw → **0.41** after log1p. Outlier summary: raw value 2,387 IQR outliers "
                      "and 350 with |z| > 3; on the log scale only 176 and 31. Caps: 2,119 IQR outliers; "
                      "height 41; age 55. The figure shows a raw histogram squeezed against zero with a long tail "
                      "to €200M, and a log histogram that is close to bell-shaped.",
            "interpretation": "The 'outliers' are real stars, not errors. On the log scale most of them disappear "
                              "because the log turns big differences into ratios.",
            "benefit": "Every player is kept (the stars are the players scouts care most about) and the model "
                       "learns relative errors: being €1M wrong matters more for a €2M player than for a €100M one.",
            "limitations": "A model trained on log values predicts a typical (median-like) value; turning it back "
                           "with `expm1` gives no mean in euros. The IQR and z-score rules are conventions, not proof "
                           "that a value is wrong.",
        },
    },
    # ------------------------------------------------------------------ 1.5 EDA findings
    12: {
        "lines": {
            "1-2": "Print a heading and show the 8 leagues with the highest median value (saved by Task 1).",
            "4-5": "Show the Spearman correlation of each numeric feature with the log value.",
            "7": "Show the saved Task 1 figure 'median market value by age band and position'.",
        },
        "six": {
            "what": "Reviews the three main findings of the exploratory analysis: league, correlations, and age by "
                    "position.",
            "why": "These findings explain which features were built in Task 2.",
            "output": "Premier League (GB1) median **€12.0M** (692 players); FR1, L1 and IT1 €4.0M; ES1 €3.0M; MEX1 and "
                      "BRA1 €1.5M. Correlations: contract months left **0.451**, caps 0.250, no league −0.226, "
                      "international goals 0.213, caps missing −0.207, age −0.047, height 0.015. Figure: value rises "
                      "to a peak at **27–29** for outfield players, drops sharply after 32, and goalkeepers sit far "
                      "below the other positions at every age.",
            "interpretation": "The Premier League is three times the next leagues. Age has almost zero correlation "
                              "(−0.047) although it matters a lot: Spearman only measures a steady up or down link, "
                              "and age has an inverted-U shape.",
            "benefit": "Led to `age_sq` (lets a linear model bend at the peak), `contract_months_left`, the "
                       "missing-information flags and league as a category.",
            "limitations": "Correlation is not causation: a long contract may be given *because* a player is "
                           "valuable. The tables and figure come from Task 1 and are not recomputed here.",
        },
    },
    # ------------------------------------------------------------------ 2.1 features
    14: {
        "lines": {
            "1": "Read the model-ready training file written by Task 2.",
            "2": "Read the feature information saved by Task 2 (feature names by type, reference date, target).",
            "3": "`FEATURES`: the list of the 26 model inputs.",
            "5-7": "Print the training shape, the reference date and the target definition.",
            "8-10": "For each of the four feature types, print how many there are and their names.",
            "11-12": "Print the number of input features and the number of model columns after preprocessing.",
        },
        "six": {
            "what": "Loads the training table and the list of inputs, grouped by type.",
            "why": "Each type gets different preprocessing; the list is the single source of truth used by the "
                   "report and the app.",
            "output": "Training shape **(14,723, 29)**; reference date 2026-06-12; target `log_value = "
                      "log1p(market_value_in_eur)`, inverted with `expm1`. Numeric 16, binary 5, low-cardinality "
                      "categorical 3 (position, sub_position, foot), high-cardinality categorical 2 (league_id, "
                      "country_of_citizenship). **26** inputs become **133** model columns.",
            "interpretation": "The 29 columns are the 26 inputs plus the target and two display columns (`player_id`, "
                              "`name`). The jump from 26 to 133 comes from one-hot encoding the categories.",
            "benefit": "Clear, checkable inputs; the same list feeds the app, so the app cannot ask for different "
                       "features.",
            "limitations": "Everything is measured on one reference date. The feature file and the saved pipeline "
                           "must be kept in sync.",
        },
    },
    # ------------------------------------------------------------------ 2.2 feature review
    16: {
        "lines": {
            "1-21": "`added`: the 19 new or renamed features, each with the reason it was created.",
            "22-35": "`removed`: the dropped columns (some rows group several columns), each with the reason.",
            "36": "`kept`: the saved features that are not in `added`: the original columns that were retained.",
            "38-42": "Combine the three lists into one table with the columns Feature, Action, Reason.",
            "43": "Show the table.",
            "45": "`model_inputs`: every feature whose action is not 'Removed'.",
            "46-47": "Print how many there are and whether they are exactly the 26 saved features.",
            "48-49": "Save the table to `report_output/feature_review.csv` and print the path.",
        },
        "six": {
            "what": "Documents every feature decision (added, removed, retained, each with a reason) and checks the "
                    "documentation against the real model inputs.",
            "why": "The course asks for documented feature engineering, and a written list can drift away from the "
                   "code; line 47 catches that.",
            "output": "A table of 19 added, 12 removed (rows) and 7 retained features; `Added + retained features: "
                      "26`; `Same set as the 26 saved features: True`; the CSV is saved.",
            "interpretation": "The documentation matches what the model really uses. Every new feature can be "
                              "computed from information known on the reference date, and form only counts matches "
                              "in the 365 days before it.",
            "benefit": "Transparency and protection from leakage: the career-peak value and the club identity "
                       "(whose value would leak the target) are explicitly removed.",
            "limitations": "Reasons are written by us. Form uses only competitions in `appearances.csv`. Per-90 "
                           "rates are set to 0 below 270 minutes, which is a choice.",
        },
    },
    # ------------------------------------------------------------------ 2.3 X, y and split
    18: {
        "lines": {
            "1-2": "`X_train`: the 26 inputs; `y_train`: the target `log_value`.",
            "3": "Load the **frozen** test predictions written when the test set was scored once in Task 3 (the "
                 "locked test file itself is not opened).",
            "4": "Read the guard record of the iteration-1 test set.",
            "6-8": "Print the shapes of X and y and the number of test players.",
            "9-14": "Print the guard record: split method, date created, test rows, the first 16 characters of the "
                    "fingerprint and the counter.",
            "16-17": "Count players that appear in both train and test (must be 0).",
            "18": "Check that train + test together are all in-scope players.",
            "20-22": "Compare the target's statistics (count, mean, std, quartiles) in train and test.",
        },
        "six": {
            "what": "Separates inputs from the target, loads the frozen test predictions and audits the 80/20 split.",
            "why": "A test result is only honest if no test player was seen in training and the test set was "
                   "used once.",
            "output": "X_train **(14,723, 26)**, y_train (14,723,), test **3,681**. Guard: random split, created "
                      "2026-12-04, 3,681 rows, fingerprint `cb5358cd5589b030...`, counter **3**. Overlap **0**; "
                      "train + test = all players `True`. Target mean 13.476 (train) vs 13.450 (test), std 1.591 vs "
                      "1.608.",
            "interpretation": "The split is clean and the two sets look alike. The counter is 3, not 1: after the one "
                              "final scoring, two automatic test runs re-scored the same frozen model by mistake "
                              "(incident E11). The result was identical (R² 0.7335) and nothing was chosen from it.",
            "benefit": "A leakage-free evaluation with an audit trail that shows even the mistake.",
            "limitations": "A random split mixes players of the same season in train and test, so it does not test "
                           "the future (iteration 3 fixes this). A guard can show the file was not changed, but it "
                           "cannot stop every kind of peeking.",
        },
    },
    # ------------------------------------------------------------------ 2.4 preprocessing
    20: {
        "lines": {
            "1": "Comment: `joblib` uses pickle, which can run code; it is safe here only because the project "
                 "created these files itself.",
            "2": "Load the preprocessing pipeline (a `ColumnTransformer`) that Task 2 fitted on the training set.",
            "3-5": "List its parts (name, transformer type, number of input features), skipping the 'remainder'.",
            "7": "Apply the pipeline with `transform` only: nothing is re-learned.",
            "8": "Convert the result to a plain numeric (float) array.",
            "9-12": "Print the result's shape, the expected number of columns, and the count of missing and "
                    "infinite values.",
        },
        "six": {
            "what": "Loads the saved preprocessing pipeline and applies it to the training inputs.",
            "why": "Models need numbers without gaps. The pipeline was fitted on the training set only, so applying "
                   "it never leaks test information.",
            "output": "`num` Pipeline 16 features, `bin` FunctionTransformer 5, `cat` Pipeline 3, `cat_high` "
                      "OneHotEncoder 2. Processed shape **(14,723, 133)** = expected 133; missing **0**; "
                      "infinite **0**.",
            "interpretation": "Numbers: median imputation + standardisation. Flags: passed through. Position, "
                              "sub-position, foot: one-hot. League and nationality: one-hot with categories under 50 "
                              "training players grouped as 'infrequent'. The result is fully numeric with no gaps.",
            "benefit": "One object does the same preprocessing in training, on the test set and in the app.",
            "limitations": "Tree models do not need scaling (it is kept for Ridge). Rare or unseen categories lose "
                           "their identity. Median imputation hides why a value was missing (the flags partly fix "
                           "this). Pickle files must only be loaded from trusted sources.",
        },
    },
    # ------------------------------------------------------------------ 3.1 candidates
    22: {
        "lines": {
            "1": "Read the model research summary saved by Task 3.",
            "2": "Show five columns: model, family, reason, strengths, limitations.",
        },
        "six": {
            "what": "Shows the three model families compared and why each was chosen.",
            "why": "The course asks to research and justify algorithms before training them.",
            "output": "**Ridge** (linear, L2): simple explainable reference; fast and readable; straight-line "
                      "effects only. **Random Forest** (bagging): robust, little tuning; large and cannot "
                      "extrapolate. **HistGB** (boosting): usually strongest on tables, fast, early stopping; more "
                      "settings and can overfit.",
            "interpretation": "The three cover simple to complex. A dummy model that always predicts the median is "
                              "the floor every model must beat.",
            "benefit": "A fair comparison between models with different strengths and weaknesses.",
            "limitations": "Only three families. No neural network: for ~15,000 rows of tabular data, tree "
                           "ensembles are usually better and easier to explain. The summary is qualitative.",
        },
    },
    # ------------------------------------------------------------------ 3.2 CV results
    24: {
        "lines": {
            "1": "Read the cross-validation comparison saved by Task 3.",
            "2": "Show, per model and stage (default/tuned): mean CV R², its spread (std), the train−validation gap "
                 "and the median % error.",
            "4-5": "Keep the best row per model and sort from worst to best for the chart.",
            "6": "Create the figure.",
            "7-8": "Horizontal bars of mean CV R²; the error bars show ± one standard deviation across folds.",
            "9-10": "Write each value next to its bar.",
            "11": "A vertical line at R² = 0 (the level of a useless model).",
            "12": "Title, axis label and axis range.",
            "13-14": "Tidy the layout and save `3_2_cv_r2_by_model.png`.",
        },
        "six": {
            "what": "Compares every model by 5-fold cross-validation on the training set, with default and tuned "
                    "settings.",
            "why": "To choose a model with evidence from the training data only; the test set plays no part.",
            "output": "HistGB tuned **0.7256 ± 0.0046** (gap 0.0612, median APE 47.84%); HistGB default 0.7235; "
                      "Random Forest tuned 0.6862 (gap **0.2344**); Ridge 0.6861 (gap 0.0058); Random Forest default "
                      "0.6826 (gap 0.2735); Dummy −0.0118 (median APE 82.86%).",
            "interpretation": "Every real model is far above the dummy. HistGB is best and stable. Random Forest "
                              "learns the training data much better than new data (large gap = overfitting). Ridge "
                              "barely overfits but has a lower ceiling. Tuning added only +0.002 for HistGB.",
            "benefit": "The model choice is justified, reproducible and made before the test set was used.",
            "limitations": "R² is on the log scale. The median error (~48%) is still high. Ridge and Random Forest "
                           "are almost tied. The std shows fold-to-fold variation, not a confidence interval.",
        },
    },
    # ------------------------------------------------------------------ 3.3 selected model
    26: {
        "lines": {
            "1": "Read the model card (a JSON 'identity card' of the chosen model).",
            "2-4": "Print the model, the number of train and test rows and the number of model columns.",
            "5-7": "Print the tuned settings; decimals are shown with 4 significant digits.",
            "8-9": "Show the 5-fold CV metrics as a one-column table.",
        },
        "six": {
            "what": "Shows the selected model, its tuned settings and its cross-validation scores.",
            "why": "Records exactly what was chosen so it can be reproduced, explained and loaded by the app.",
            "output": "HistGradientBoostingRegressor; 14,723 train / 3,681 test rows; 133 columns. Settings: "
                      "`l2_regularization` 1, `learning_rate` 0.06877, `max_iter` 800, `max_leaf_nodes` 31, "
                      "`min_samples_leaf` 40. CV: R² **0.7256**, MAE (log) 0.6406, RMSE (log) 0.8333, MAE "
                      "€1,409,892, median APE 47.84%, R² std 0.0046.",
            "interpretation": "Each tree corrects the errors of the previous ones: `learning_rate` sets the step "
                              "size, `max_iter` the maximum number of trees, `max_leaf_nodes` how complex one tree "
                              "can be, `min_samples_leaf` stops leaves for fewer than 40 players, and "
                              "`l2_regularization` shrinks leaf values. MAE 0.64 on the log scale means a typical "
                              "error factor of about e^0.64 ≈ 1.9×.",
            "benefit": "The model card is reused by the report, the app and the handbook: one source of truth.",
            "limitations": "The settings come from a search on CV; other settings might be as good. MAE in euros is "
                           "dominated by a few expensive players.",
        },
    },
    # ------------------------------------------------------------------ 3.4 test once
    28: {
        "lines": {
            "1": "Take the actual and predicted log values from the frozen test predictions.",
            "2": "Turn both back into euros with `expm1` (the inverse of `log1p`).",
            "3-9": "Recompute the five metrics by their formulas: R² = 1 − (sum of squared errors ÷ total sum of "
                   "squares), MAE and RMSE on the log scale, MAE in euros, and median absolute % error.",
            "10-11": "Put the recomputed values next to the model card and check they are equal (relative tolerance "
                     "one in a million).",
            "12": "Show the comparison table.",
            "14-15": "Print CV R² against test R².",
            "16-18": "Print each success criterion set before modelling and whether it was met.",
            "20-27": "Scatter plot of actual vs predicted log values, with the diagonal 'perfect prediction' line; "
                     "save `3_4_test_actual_vs_predicted.png`.",
        },
        "six": {
            "what": "Recomputes the one-time test result from the frozen predictions, checks it against the model "
                    "card and the goals, and plots actual against predicted.",
            "why": "The test set is the final exam. Recomputing from saved predictions proves the reported numbers "
                   "without scoring the test set again.",
            "output": "R² **0.7335**, MAE (log) 0.6263, RMSE (log) 0.8303, MAE €1,366,706, median APE **46.37%**; all "
                      "`equal = True`. CV 0.726 vs test 0.733. Goal R² ≥ 0.70 **met**; goal median APE ≤ 40% **NOT "
                      "met**.",
            "interpretation": "Test ≈ CV, so the model did not overfit. But half of the players are off by more "
                              "than 46%. In the scatter, the points follow the diagonal; vertical stripes on the left "
                              "are Transfermarkt's round floor values (€10k, €25k, €50k ...), cheap players tend to "
                              "be over-estimated (above the line) and the most expensive players under-estimated "
                              "(below the line): predictions are pulled toward the middle.",
            "benefit": "An honest result that reports a missed goal. That miss is the reason for iteration 3.",
            "limitations": "One random split. Percentage errors are harsh for very cheap players. The pull toward "
                           "the middle means stars are systematically under-valued.",
        },
    },
    # ------------------------------------------------------------------ 3.5 permutation importance
    30: {
        "lines": {
            "1-3": "Read the permutation importance saved by Task 3, sort by the mean drop in R² and show the top 10.",
            "5": "Take the top 10 and reverse the order so the largest bar is drawn at the top.",
            "6-8": "Horizontal bars of the mean R² drop with error bars (standard deviation over repeats), plus "
                   "title and axis label.",
            "9-10": "Tidy the layout and save `3_5_permutation_importance.png`.",
        },
        "six": {
            "what": "Ranks the features by how much the cross-validated R² drops when one feature is randomly "
                    "shuffled.",
            "why": "A global explanation: which inputs the model really relies on.",
            "output": "`league_id` **0.1788**, `age` **0.1613**, `contract_months_left` 0.0810, `games` 0.0793, "
                      "`country_of_citizenship` 0.0706, `minutes` 0.0653, `international_caps` 0.0486, "
                      "`caps_missing` 0.0279, `minutes_share` 0.0205, `has_contract_info` 0.0180.",
            "interpretation": "League and age dominate: shuffling either costs about 0.16–0.18 of R². Recent playing "
                              "time and the contract come next. The small error bars mean the ranking is stable.",
            "benefit": "Confirms the exploratory findings and shows that no suspicious (leaky) feature dominates.",
            "limitations": "Related features (games, minutes, minutes share) share the credit. Importance says how "
                           "much, not in which direction (SHAP does). It is not causal.",
        },
    },
    # ------------------------------------------------------------------ 4.1 intervals
    32: {
        "lines": {
            "1-4": "Read the interval card and print the method, q, the factor and the out-of-fold coverage.",
            "6-7": "Show the three range methods compared in Task 4.",
            "9-10": "Read and show the coverage of each method by value band.",
            "12": "Create the figure.",
            "13-17": "For each method, draw one bar per value band, shifted left/middle/right so the three methods "
                     "sit side by side.",
            "18": "A dashed line at the 80% target.",
            "19-21": "Band names on the x-axis, title, y-axis 0–100%, legend under the chart.",
            "22-23": "Tidy the layout and save `4_1_coverage_by_band.png`.",
        },
        "six": {
            "what": "Explains how the 80% range is built and checks how often it contains the real value, overall "
                    "and per value band.",
            "why": "One number hides uncertainty; a scout needs 'between X and Y'. The method was chosen on "
                   "out-of-fold errors of the training set, never on the test set.",
            "output": "Method: split-conformal, [prediction − q, prediction + q] on the log scale, **q = 1.0159**, "
                      "factor **×/÷ 2.762**, out-of-fold coverage **80.0%**. A (quantile models) 73.77%; B "
                      "(conformal) 80.01%; C (CQR) 80.02% but wider (median €1.54M vs €1.31M). By band, B: 80.6, "
                      "84.4, **72.9**, 79.5, 83.7%; A falls to **29.6%** for players over €50M.",
            "interpretation": "B hits 80% overall and stays near 80% even for stars, while quantile models become "
                              "far too narrow for expensive players. B gives everyone the same ×7.6 width "
                              "(high ÷ low). The €2–10M band is under-covered.",
            "benefit": "An honest, simple range in the app: low = estimate ÷ 2.76, high = estimate × 2.76.",
            "limitations": "The same width for everyone: too wide for easy players, too narrow for hard ones. 80% "
                           "is an average, not a promise for each player, and it assumes future errors look like "
                           "past errors.",
        },
    },
    # ------------------------------------------------------------------ 4.2 calibration
    34: {
        "lines": {
            "1-2": "Read and show the calibration table: players sorted into 10 groups (deciles) by predicted value.",
            "3-4": "Print the largest gap between mean prediction and mean actual value.",
        },
        "six": {
            "what": "Compares the mean predicted and mean actual (log) value inside 10 groups of players sorted by "
                    "prediction.",
            "why": "To detect a systematic lean: a model that is always too high (or too low) for cheap or for "
                   "expensive players.",
            "output": "About 1,472 players per decile; gaps between −0.05 and +0.04; largest gap **0.050** (log "
                      "scale). Top decile: median prediction €10.4M vs median actual €13.0M.",
            "interpretation": "A gap of 0.05 on the log scale is about 5%: no group is biased by more than ~5% on "
                              "average, so the model is well calibrated across the whole value range.",
            "benefit": "Users can trust that the estimate does not lean up or down for one price level.",
            "limitations": "Averages hide individual errors (see 3.4). Computed on out-of-fold training "
                           "predictions. Medians in the top decile still differ, because means and medians behave "
                           "differently in a long tail.",
        },
    },
    # ------------------------------------------------------------------ 4.3 SHAP
    36: {
        "lines": {
            "1-2": "Read the global SHAP table (share of all pushes per feature) and show the top 10.",
            "3": "Print the share carried by the top 5 features.",
            "4": "Show the saved SHAP beeswarm figure from Task 4.",
        },
        "six": {
            "what": "Shows which features push predictions most, globally (table) and player by player (beeswarm).",
            "why": "Explainable AI: the app must say *why* a player gets his estimate, and the direction of each "
                   "effect must make football sense.",
            "output": "`league_id` **14.14%**, `age` 11.93%, `minutes` 11.51%, `contract_months_left` 10.83%, `games` "
                      "10.18%, caps 7.26%, citizenship 7.13%, minutes share 5.32%, caps missing 5.28%, contract "
                      "info 3.45%. Top 5 = **58.6%**. Beeswarm: high age (red) pushes the value down strongly "
                      "(to about −2); high minutes, games, caps and a long contract push up; Premier League "
                      "(`league_id_GB1`) pushes +0.5 to +1.2; goalkeepers and missing caps push down.",
            "interpretation": "A push is on the log scale, so it acts as a multiplier: +0.69 ≈ ×2, −0.69 ≈ ÷2. The "
                              "directions match football knowledge, which is a sanity check of the model.",
            "benefit": "Per-player reasons in the app ('×1.50 = +50%') and a check that the model learned sensible "
                       "patterns.",
            "limitations": "SHAP explains the model, not the real world. Correlated features split the credit. "
                           "Computed on a sample of 3,000 training players. One-hot columns appear separately.",
        },
    },
    # ------------------------------------------------------------------ 4.4 bias
    38: {
        "lines": {
            "1-2": "Read the bias tables by league and by nationality saved by Task 4.",
            "3-4": "Print how many groups were checked and how many were flagged.",
            "6-8": "Show the 6 leagues with the largest median error (sorted by its absolute size), without the "
                   "flag column.",
        },
        "six": {
            "what": "Checks whether the errors lean one way for any league or nationality with enough players.",
            "why": "Fairness: no group should be systematically over- or under-valued.",
            "output": "33 leagues, **0** flagged; 38 nationalities, **0** flagged. Largest median errors: PO1 "
                      "+15.1%, RU1 +12.2%, PL1 +12.0%, MEX1 −11.3%, FR1 −10.9%, NL1 +10.65%.",
            "interpretation": "Positive = the model is above the real value. Estimates lean 10–15% high in "
                              "Portugal, Russia, Poland and the Netherlands and ~11% low in Mexico and France, but "
                              "none crosses the flag rule of Task 4.",
            "benefit": "Bias was measured, not assumed, and users know where to be careful.",
            "limitations": "Only groups with enough players are checked; small groups may hide bias. A 10–15% lean "
                           "is not zero. Other groups (age, position) are not shown here.",
        },
    },
    # ------------------------------------------------------------------ 5.1 iteration 3 validation
    40: {
        "lines": {
            "1-2": "Read the iteration-3 model comparison and show each model's error on the two forward folds, "
                   "the mean median % error and R².",
        },
        "six": {
            "what": "Shows how the iteration-3 models scored on two time-based validation folds.",
            "why": "Time-based validation copies real use: learn from past years, predict the next year "
                   "(2022–23 → 2024 and 2022–24 → 2025).",
            "output": "LightGBM tuned **25.66%** (26.15 / 25.17), R² 0.866; blend of top 3 25.69%; HistGB 25.91%; "
                      "XGBoost 26.03%; CatBoost 26.12% (R² 0.870); Ridge 31.34%; **copy last year's value 33.33%** "
                      "(R² 0.729); dummy 75.0%.",
            "interpretation": "All boosting models are within 0.5 points of each other and all beat copying last "
                              "year's value by about 7–8 points. The blend did not beat the best single model on "
                              "both folds, so the rule chose single LightGBM.",
            "benefit": "A clear choice without touching the 2026 test, and a strong, simple baseline that proves "
                       "the model adds value.",
            "limitations": "Only two folds, and the gaps between models are small, so another year could change "
                           "the order. The metric priority (median % error over R²) is our decision.",
        },
    },
    # ------------------------------------------------------------------ 5.2 iteration 3 test
    42: {
        "lines": {
            "1-2": "Read the saved 2026 test results and the frozen test predictions.",
            "3": "Turn actual and predicted log values back into euros.",
            "4": "`inside`: True when the actual value lies between the range's low and high edge.",
            "5-6": "Sum of squared errors and total sum of squares, the two parts of R².",
            "8-14": "Table: recomputed test rows, median % error, R² and range coverage next to the saved result.",
            "15-16": "Check that both columns are equal and show the table.",
            "18-19": "Print the 'copy last year's value' baseline.",
            "20-21": "Range coverage for each player type (young, no value history, the rest).",
            "22-24": "Print each goal set before testing and whether it was met.",
        },
        "six": {
            "what": "Recomputes the 2026 test result of iteration 3 from its frozen predictions.",
            "why": "The final, honest check on players and a year the model never saw, without scoring again.",
            "output": "19,364 players; median APE **25.23%**; R² **0.8757**; coverage **78.74%**; all `equal = "
                      "True`. Copy last year: 33.3%, R² 0.737. Coverage by type: age ≤ 21 78.64%, no history "
                      "77.89%, rest 78.83%. All **5 goals met**.",
            "interpretation": "The typical error drops from 46% (iteration 1) to 25%, 8 points better than copying "
                              "last year. The range is slightly under 80% but inside 75–85% for every player type.",
            "benefit": "Goals were fixed before testing and all were met on future data: the improvement is real.",
            "limitations": "One future year. 15.5% of players are still off by more than 2×. The model learns "
                           "Transfermarkt's opinion, not real transfer fees. Coverage varies by league (next cell).",
        },
    },
    # ------------------------------------------------------------------ 5.3 coverage by league
    44: {
        "lines": {
            "1-2": "Read the 2026 coverage per league and rename its two columns.",
            "3": "Keep leagues with at least 200 players, sorted by coverage.",
            "4-5": "Mark which leagues are inside the 75–85% goal band and print the count.",
            "7-8": "Create the figure and shade the goal band.",
            "9-10": "One bar per league (green inside the band, grey outside) and a dashed 80% line.",
            "11-13": "Title, axis range and vertical league codes.",
            "14": "Legend at the top left.",
            "15-16": "Tidy the layout and save `5_3_it3_coverage_by_league.png`.",
        },
        "six": {
            "what": "Checks the 80% range on the 2026 test league by league.",
            "why": "A range can be honest on average but not for one league.",
            "output": "33 leagues with ≥ 200 players; **16** inside 75–85%. Lowest: SC1 and COL1 about 60%, TS1 "
                      "about 65%. Highest: SE1 about 89%, ES1 about 86%.",
            "interpretation": "In the low leagues the range is too narrow (more values fall outside); in the high "
                              "ones it is too wide. Transfermarkt revalues each league at its own time, so a "
                              "league's lean moves from year to year.",
            "benefit": "Reported openly in the app ('Can you trust it?'), so users know where the range is less "
                       "reliable.",
            "limitations": "One year only. Even on the development years the best range method reached only 19 of 33 "
                           "leagues, so this was reported, not set as a goal (decided before the 2026 test). With "
                           "200–700 players per league, a few leagues miss the band by chance alone. Leagues under "
                           "200 players are not checked.",
        },
    },
    # ------------------------------------------------------------------ 5.4 compare
    46: {
        "lines": {
            "1-9": "Build a table with one row per approach: median % error, R², range coverage and number of test "
                   "players; `.T` turns it so that approaches are rows.",
            "11": "Colours: iteration 1 green, baseline grey, iteration 3 violet.",
            "12": "Create two side-by-side panels.",
            "13-16": "Left: median % error bars with the dashed 40% goal of iteration 1 and its legend.",
            "17-19": "Right: R² bars from 0 to 1, without repeating the row labels.",
            "20-21": "Tidy the layout and save `5_4_model_comparison.png`.",
        },
        "six": {
            "what": "Puts iteration 1, the 'copy last year' baseline and iteration 3 side by side.",
            "why": "To show the size of the improvement in one view.",
            "output": "Iteration 1: **46.374%**, R² 0.733, coverage 80.01% (out-of-fold), 3,681 players. Copy last "
                      "year (2026): 33.333%, R² 0.737, no range, 19,364. Iteration 3: **25.233%**, R² **0.876**, "
                      "coverage 78.744%, 19,364.",
            "interpretation": "Iteration 3 almost halves the typical error. On the 2026 players, simply copying last "
                              "year's value (33.3%) already beats iteration 1's own result (46.4%): value history "
                              "was the missing information.",
            "benefit": "A clear, honest argument for iteration 3.",
            "limitations": "Different players and different questions: this shows the size of the improvement, not "
                           "a contest on the same rows. Iteration 1's coverage is out-of-fold, not on its test set.",
        },
    },
    # ------------------------------------------------------------------ 5.5 app end to end
    48: {
        "lines": {
            "1-2": "Add the project root to the import path and import the app's own prediction module "
                   "(`app/predictor.py`, iteration 1; it exists in the main repository only).",
            "4": "Load the saved pipeline, range and feature information exactly as the app does.",
            "5-6": "Sort training players by value and pick the most valuable, the middle and the least valuable.",
            "8": "An empty list for the result rows.",
            "9-12": "For each player: build the raw inputs, turn them into the 26 features with the Task 2 rules, "
                    "and predict the value and its 80% range.",
            "13-16": "Store name, league, age, Transfermarkt value, model estimate and range (formatted like the app).",
            "17": "Show the three examples.",
            "19": "Read the saved 'Fair value check' table (iteration-3 predictions for all 2026 players).",
            "20-21": "Print the number of players and how many are below, within or above their range.",
        },
        "six": {
            "what": "Runs the app's own prediction code for three players and summarises the fair-value verdicts.",
            "why": "To prove the app uses exactly the same pipeline as the report (no notebook-vs-app drift).",
            "output": "Lamine Yamal (ES1, 18.9): Transfermarkt **€200.0M**, model €124.8M, range €45.2M–€344.6M. "
                      "Ángel Rico (MEX1, 21.4): €600k, model €783k, range €284k–€2.2M. Pappu Hossain (UNKNOWN, "
                      "27.2): €10k, model €137k, range €49k–€377k. Fair value check: 19,364 players: within "
                      "**15,275**, below **2,267**, above **1,822**.",
            "interpretation": "The star is estimated lower and the €10k player higher than Transfermarkt: the same "
                              "pull toward the middle seen in 3.4. Verdicts: 79% within, 12% below, 9% above, the "
                              "same numbers the app's tiles show.",
            "benefit": "An end-to-end demo for the discussion, from raw inputs to the value on screen.",
            "limitations": "These three are training players, so they are easy cases. The 'Estimate a value' page "
                           "and `predictor.py` are not in this discussion repository. The ranges are wide.",
        },
    },
    # ------------------------------------------------------------------ 5.6 true vs predicted table
    50: {
        "summary": "The closest thing to a truth table (confusion matrix) for a model that predicts a number.",
        "lines": {
            "1-2": "The edges and names of the four value groups.",
            "3-4": "Put each player in a group twice: by Transfermarkt's value (true) and by the model's value "
                   "(predicted). `round()` fixes tiny decimals, so exactly €1M counts as €1–10M; `right=False` "
                   "puts a value on an edge into the higher group.",
            "6": "`pd.crosstab` counts the players in every true × predicted pair.",
            "7": "The same counts as a percentage of each true group (each row adds up to 100%).",
            "8": "How many groups apart the true and predicted groups are (0 = right group).",
            "9": "The share of players in the right group.",
            "11-14": "Copy the counts and add the row total and the share placed right; name rows and columns.",
            "15-16": "`assert`: stop if a player is missing from the table; then show it.",
            "18-20": "Print the share in the right group, one group away, and the number two or more away.",
            "21": "Print the simple comparison: always guessing the biggest group.",
            "23-24": "Start the picture: darker purple = a larger share of the row.",
            "25-28": "Write the count and the row percentage in every square; the diagonal is bold.",
            "29-30": "Group names on both axes.",
            "31-32": "Title and axis labels.",
            "33-35": "Remove the grid, tidy the layout, save and show the figure.",
        },
        "six": {
            "what": "Sorts the 19,364 test players into four value groups and counts true group against predicted group.",
            "why": "The model is **regression**, so it has no truth table of its own. Groups let us read it like a "
                   "classification result, which is easier to explain.",
            "output": "**89.8%** in the right group, 10.1% one group away, **6 players** two or more away. Right per "
                      "group: under €1M 96.9%, €1–10M 79.0%, €10–50M 73.2%, €50M or more 65.9% (85 of 129).",
            "interpretation": "Rows are the truth, columns the model, and the diagonal is correct. Misses are almost "
                              "always one group away, and usually too **low**: 1,147 players of €1–10M were placed "
                              "under €1M, but only 380 went the other way.",
            "benefit": "Shows in one picture where the model is strong (cheap players) and weak (stars).",
            "limitations": "89.8% sounds better than it is: 63.0% of players are under €1M, so always guessing that "
                           "group is already right 63.0% of the time. The group edges are our choice, and a player "
                           "near an edge can change group after a tiny error. The main metric stays the 25.2% median error.",
        },
    },
    # ------------------------------------------------------------------ 6.1 final checks
    52: {
        "lines": {
            "1": "Fingerprint every protected file again.",
            "2-3": "List files whose fingerprint changed and files that are new.",
            "4-6": "Print the number of files checked and both lists.",
            "8-11": "Read both guard counters and print them.",
            "12-13": "`assert`: stop the notebook with an error if any file changed, if a file appeared, or if a "
                     "counter moved.",
            "14": "Print the success message (reached only when both asserts pass).",
        },
        "six": {
            "what": "Proves that the report changed no data or model file and scored neither test set.",
            "why": "Integrity: each test set is used once, and the report must be read-only.",
            "output": "`Files checked: 58`, `Changed files: []`, `New files: []`, counters `{'iteration 1': 3, "
                      "'iteration 3': 1}`, and the success message.",
            "interpretation": "Every number in the report was read, not re-computed by a new scoring. The counters "
                              "are unchanged (3 is explained by incident E11; 1 for iteration 3).",
            "benefit": "An examiner can trust that nothing was tuned on a test set while writing the report.",
            "limitations": "Only the watched folders are covered. It cannot prove that earlier steps were honest; "
                           "for that we rely on the guard logs written at the time.",
        },
    },
    # ------------------------------------------------------------------ 6.2 save outputs
    54: {
        "lines": {
            "1-25": "`summary`: the key numbers of each task, iteration 3 and the checks, in one dictionary.",
            "26": "Save it as `report_summary.json` (indented, UTF-8 so € and accents survive).",
            "27-30": "Save the comparison, metric and true-vs-predicted tables as CSV files.",
            "32-35": "List every file in `report_output/`.",
        },
        "six": {
            "what": "Saves the key numbers and tables of the report.",
            "why": "One machine-readable summary for slides, the handbook and the discussion.",
            "output": "14 files: `feature_review.csv`, 8 figures, 4 result tables and `report_summary.json`.",
            "interpretation": "Everything the report shows is saved and traceable to a file.",
            "benefit": "Numbers can be reused without retyping them, so fewer copy mistakes.",
            "limitations": "A snapshot: if a model changes, the report must be re-run. Some JSON values are "
                           "rounded.",
        },
    },
}
