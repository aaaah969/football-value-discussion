# Football player market value: discussion repo (iteration 3)

What is a football player worth on 12 June of a year, using only what was known then? This repo holds what we need to
discuss the project's **latest model (iteration 3)**: the final project report, the iteration-3 data, model and
results, the scripts that made them, and the **Fair value check** Streamlit app.

The full project (all four course tasks, iterations 1 and 2, the team handbook) is in
[aaaah969/football-player-value-ml](https://github.com/aaaah969/football-player-value-ml). Its live app, with both
pages, is https://football-player-value-ml.streamlit.app.

## Results in one table

| | Iteration 3 (this repo) |
|---|---|
| Data | yearly snapshots on 12 June 2022–2026: 116,296 player-rows |
| Split | by time: develop on 2022–2025 (96,932 rows), test = all of 2026 (19,364 players, scored once) |
| Model | LightGBM (absolute-error loss, 1,000 trees, 127 leaves), 41 features: value history at least one year old, match form, minutes by competition, club strength, profile |
| Test result (2026) | **median error 25.2%**, **R² 0.876** (log scale) |
| Baseline | copying last year's value: 33.3%, R² 0.737 |
| 80% range | **78.7%** of 2026 players inside their range; 77.9–78.8% for every player type |

For comparison, the graded iteration-1 model (random split, 26 features) reached a median error of 46.4% and R² 0.733.

## What is in the repo

| Folder / file | Content |
|---|---|
| [`report/project_report.pdf`](report/project_report.pdf) | **the final project report** (29 pages): Tasks 1–4, iteration 3, the app and the true vs predicted table (section 5.6). Also as `project_report.html` and `project_report.ipynb`, with its tables and figures in `report/report_output/` |
| `app/` | the Streamlit app: `streamlit_app.py` (entry), `app_pages/fair_value_check.py` (the page), `fair_value.py` and `fv_charts.py` (tested logic), `requirements.txt` (what the app needs) |
| `.streamlit/config.toml` | the app theme |
| `models/fv_*` | what the app reads: every 2026 player with Transfermarkt value, model value, 80% range, verdict, top-6 reasons and value history |
| `models/it3_lightgbm.txt` · `models/it3_spread.txt` | the trained LightGBM model and the spread model used for the 80% range |
| `models/it3_*.csv` · `models/it3_test_results.json` | validation comparison, tuning runs, range methods, error tables, the frozen 2026 test predictions and the test result |
| `data/processed/it3_dev.csv.gz` | development snapshots 2022–2025 (96,932 rows × 45 columns) |
| `data/processed/it3_test.csv.gz` | the 2026 test snapshot (19,364 rows × 45 columns); it was scored once and is locked |
| `ml_pipeline/iteration3/` | the pipeline record (`PIPELINE.md`: 16 steps, decisions, results), the six step scripts `it3_01` … `it3_06`, their JSON records, 17 figures and the test lock (`.guard_state.json`, `test_touches = 1`) |
| `ml_pipeline/guard.py` | the test-set guard: freezes a fingerprint of the test rows and refuses a second scoring |
| `src/` | shared code: `config.py`, `features_v2.py` and `features_v3.py` (snapshot features and their leakage rules), `ranges_v3.py` (80% range) |
| `scripts/build_fair_value_data.py` | reloads the model, checks it reproduces the saved 2026 predictions, and writes `models/fv_*` |
| `tests/` | tests for the app logic and the feature leakage rules |
| [`discussion_guide/`](discussion_guide/Football_Value_ML_Discussion_Guide.pdf) | **the student discussion guide** (69 pages): every report-notebook cell and app file explained line by line, with What / Why / Output / Interpretation / Benefit / Limitations, plus viva questions. Rebuild with `python discussion_guide/build_guide.py` (needs Chrome or Edge) |

## Run the app

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app\streamlit_app.py
```

The app only reads the saved files in `models/fv_*`; it does not load or run the model, so `app/requirements.txt`
(Streamlit, pandas, NumPy) is enough for the app alone.

**Deploy on Streamlit Community Cloud:** sign in at https://share.streamlit.io, choose *Create app → Deploy a public
app from GitHub*, pick this repository, branch `main` and main file path `app/streamlit_app.py`, and set Python 3.12
under *Advanced settings*. Streamlit Cloud installs `app/requirements.txt` and reads `.streamlit/config.toml`.

## Run the tests

```powershell
.\.venv\Scripts\python.exe -m pytest tests
```

## About the data and the scripts

- Source: Transfermarkt data via Kaggle [`davidcariboo/player-scores`](https://www.kaggle.com/datasets/davidcariboo/player-scores)
  (CC0), snapshot up to 2026-06-12. The raw files are too large for GitHub; see [`data/README.md`](data/README.md).
- The processed tables are shipped as compressed CSV. The pipeline scripts read and write `.pkl` copies of them, which
  they create themselves from the raw files.
- The scripts are the record of how every number was made. Re-running them needs the raw Kaggle files. `it3_02_prep.py`
  refuses to split again and `it3_06_final_test.py` refuses to score the 2026 test again, because the test is locked.
- Value-history rule: a past value is used only if it is dated **at least 365 days** before the snapshot date (a value
  dated on the snapshot date *is* the answer). `tests/test_features_v3.py` checks it.
- The report's notebook reads files of the full project (iteration 1 as well), so it is included to read, not to re-run
  here. Its PDF and HTML show every output.

## Licence and credits

MIT (see [`LICENSE`](LICENSE)). The project started from
[Anubhav1989/football-player-market-value-prediction](https://github.com/Anubhav1989/football-player-market-value-prediction)
(MIT); its notice is kept.
