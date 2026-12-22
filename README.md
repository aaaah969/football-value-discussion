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

## Bonus requirements

| Requirement | Where it is |
|---|---|
| Skewness and kurtosis, with transformations | [`report/eda_report.html`](report/eda_report.html) section 2 and the app page **Data explorer**: every numeric column before and after square root, log and Yeo-Johnson. Market value goes from skewness 9.62 to 0.55 with the log |
| Pairplot, PCA, cluster visualization | report sections 4 and 5, and the views *Pairplot* and *PCA and groups* in the app |
| Automated EDA report or visual dashboard | both: `python scripts/build_eda_report.py` rebuilds the whole report with one command, and the app is the interactive dashboard |
| Online app or local run instructions | [Run the app](#run-the-app) for local use, and the Streamlit Cloud steps under it for publishing |

The EDA uses only the 2022–2025 development data. The locked 2026 test snapshot is not opened.

## What is in the repo

| Folder / file | Content |
|---|---|
| [`report/project_report.pdf`](report/project_report.pdf) | **the final project report** (29 pages): Tasks 1–4, iteration 3, the app and the true vs predicted table (section 5.6). Also as `project_report.html` and `project_report.ipynb`, with its tables and figures in `report/report_output/` |
| [`report/eda_report.html`](report/eda_report.html) | the automated EDA report (one self-contained file; download it and open it in a browser) |
| `app/` | the Streamlit app: `streamlit_app.py` (entry), `app_pages/fair_value_check.py`, `app_pages/value_predictor.py` and `app_pages/data_explorer.py` (the pages), `fair_value.py`, `fv_charts.py`, `predictor_view.py`, `eda_view.py` and `player_images.py` (tested logic), `assets/` (photo placeholder, `players/` photos and credits), `static/fonts/` (local fonts), `requirements.txt` (what the app needs) |
| `.streamlit/config.toml` | the app theme: Modern Analytics (black page, charcoal cards, purple accents), local fonts |
| `models/fv_*` | what the app reads: every 2026 player with Transfermarkt value, model value, 80% range, verdict, top-6 reasons and value history |
| `models/it3_lightgbm.txt` · `models/it3_spread.txt` | the trained LightGBM model and the spread model used for the 80% range |
| `models/it3_*.csv` · `models/it3_test_results.json` | validation comparison, tuning runs, range methods, error tables, the frozen 2026 test predictions and the test result |
| `data/processed/it3_dev.csv.gz` | development snapshots 2022–2025 (96,932 rows × 45 columns) |
| `data/processed/it3_test.csv.gz` | the 2026 test snapshot (19,364 rows × 45 columns); it was scored once and is locked |
| `ml_pipeline/iteration3/` | the pipeline record (`PIPELINE.md`: 16 steps, decisions, results), the six step scripts `it3_01` … `it3_06`, their JSON records, 17 figures and the test lock (`.guard_state.json`, `test_touches = 1`) |
| `ml_pipeline/guard.py` | the test-set guard: freezes a fingerprint of the test rows and refuses a second scoring |
| `src/` | shared code: `config.py`, `features_v2.py` and `features_v3.py` (snapshot features and their leakage rules), `ranges_v3.py` (80% range), `predictor.py` (scores feature rows with the saved model: value, 80% range, SHAP, input checks), `feature_inputs.py` (new-player and what-if features with the training formulas; club table) |
| `scripts/build_fair_value_data.py` | reloads the model, checks it reproduces the saved 2026 predictions, and writes `models/fv_*` |
| `scripts/build_eda_report.py` | builds the automated EDA report, its figures and the files behind the Data explorer page (`models/eda_*`) |
| `scripts/download_player_images.py` | one-time, online: freely licensed player photos from Wikimedia Commons, matched by player ID via Wikidata |
| `tests/` | tests for the app logic, the predictor, new-player features, photos and the feature leakage rules |
| [`discussion_guide/`](discussion_guide/Football_Value_ML_Discussion_Guide.pdf) | **the student discussion guide** (69 pages): every report-notebook cell and app file explained line by line (written before the Data explorer page, which `report/eda_report.html` explains), with What / Why / Output / Interpretation / Benefit / Limitations, plus viva questions. Rebuild with `python discussion_guide/build_guide.py` (needs Chrome or Edge) |

## Run the app

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app\streamlit_app.py
```

The app has three pages, all in the **Modern Analytics** design: pure black page (`#000000`), charcoal cards
(`#111111`) with a subtle purple glow, neon purple (`#A855F7`) and violet (`#7C3AED`) accents, white and soft-gray
text. Colors are set in `.streamlit/config.toml`; the card, glow and player-card styling is `app/ui_theme.py` (plain
CSS, no external requests). Chart colors were re-stepped for the dark surface and checked with a palette validator:
violet = the model, blue = below range, red = above range, amber = a hypothetical estimate.
Every league name carries its **country flag** (the league's country, not the club's; England and Scotland have their
own), in the league filter, the league dropdown, charts, tables and badges (`app/league_flags.py`). League IDs,
names and filtering are unchanged.


- **Fair value check** (three views: Market board, Player view, Can you trust it?) reads the saved 2026 results in
  `models/fv_*`. The Market board shows the first six players of the selected list as player cards (photo, value,
  model value, gap; **Open** shows the player). The Player view shows the player's card with photo and credit (or a
  placeholder) and a **Try a what-if** button.
- **Value predictor** runs the saved LightGBM model (`models/it3_lightgbm.txt`) on the fly:
  - **What-if for a player:** pick any of the 19,364 players of the 2026 snapshot, change his age or recent numbers
    (games, minutes, goals, assists, cards, European minutes, the year before), and compare the hypothetical model
    value with his Transfermarkt value and the model value as recorded (difference in euros and %). Value history,
    club and profile stay as recorded; per-90 rates, share of games played and career totals are recomputed with
    the training rules. The saved data are never changed.
  - **New player:** a form for a player who is not in the data. Age, position and league are required; match
    numbers, value history (only values dated on or before 12 June 2025, as in training) and the club are
    optional. The 41 features are derived with the same formulas as the pipeline (`src/feature_inputs.py`); every
    left-out input is handled the way training stored it and is listed under the estimate. Unseen categories and
    numbers outside the training range are flagged.
  - Both show the estimate, its 80% range (same spread model and range table as the 2026 test) and the six biggest
    SHAP reasons. They are **hypothetical estimates**, not market values.

- **Data explorer** is the interactive side of the EDA report: skewness and kurtosis of any numeric column before and
  after a transformation, a pairplot of the columns you pick, and PCA with the k-means player groups. It reads the
  saved `models/eda_*` files and has a button to download the full report.

`app/requirements.txt` (Streamlit, pandas, NumPy, LightGBM) is enough for the app alone.

**Limits of the Value predictor.** The model was trained on 2022–2025 snapshots and estimates values as of
12 June 2026; it cannot see injuries, contracts, potential or anything after its inputs. Players without value
history (about 55% median error in validation) and players aged 20 or under (about 50%) are hard cases, and the
range widens for them. Trees cannot extrapolate: inputs outside the training range are flagged, and the answer is
the one for the nearest training value. The club list is the 2026 snapshot's; club strength for a new player uses
the club's mean past value of its players, which can differ slightly from training (where the player himself was
excluded). A new season needs a new Transfermarkt download and the pipeline in `ml_pipeline/iteration3/`.

### Run fully offline

After the one-time setup below, the app needs no internet: data, model, photos and fonts are local files, and no
page calls an API.

1. Install the requirements (above) while online.
2. Photos: the repository includes **812** freely licensed photos (6.1 MB, 160 px WebP), the most valuable players
   first. About 7,900 more players have a free photo on Wikimedia Commons (about 8,700 in all, 45% of the app's
   players). Wikimedia throttled the first bulk download, so run the downloader once while online to fetch the rest
   (it needs Pillow; the app does not). It resumes where it stopped, so it can run in several sessions:

   ```powershell
   .\.venv\Scripts\python.exe -m pip install pillow
   .\.venv\Scripts\python.exe scripts\download_player_images.py --all   # every player; resumable
   # on a slow or unreliable connection (timeouts such as WinError 10060):
   .\.venv\Scripts\python.exe scripts\download_player_images.py --all --pause 2 --timeout 60 --retries 6
   ```

   Photos are matched by the stable Transfermarkt player ID through Wikidata (property P2446) and come only from
   Wikimedia Commons with a CC0, public-domain, CC BY or CC BY-SA licence (country versions such as "CC BY-SA 3.0
   de" included). Commons' 250 px thumbnail is fetched and stored as `app/assets/players/<player_id>.webp`
   (160 px wide, about 7.5 KB) with its credit in `app/assets/players/attribution.csv`, shown under each photo.
   The run can be stopped and restarted at any time: a player is done when both the photo and its credit exist,
   and Wikidata/Commons look-ups are cached in `scripts/.photo_cache/` (not in Git). Rate limits (HTTP 429) are
   waited out as Wikimedia asks; timeouts and cut-off downloads are retried with growing back-off and then skipped
   (a re-run retries them, and their IDs are saved in `scripts/.photo_cache/failed_downloads.txt`). If 10 photos
   in a row fail, the script pauses 5 minutes and tests the connection with the usual retries; it stops cleanly
   only after 3 such rounds fail in a row (`--max-cooldowns`), and any photo or server answer resets the count. Transfermarkt's own photos are not used: they are not openly licensed. Players
   without a free photo (about 55%, mostly lower-value players) get `app/assets/placeholder_player.svg`.
3. Disconnect and run `streamlit run app\streamlit_app.py`. The Barlow fonts (SIL Open Font License) and the
   flag font are served from `app/static/fonts/` through `server.enableStaticServing` in `.streamlit/config.toml`. Usage statistics are
   turned off there too (`browser.gatherUsageStats = false`), so the server makes no outside connection.

**Windows: "Model format error, expect a tree here".** LightGBM reads each tree by its byte length, so the model
files must keep LF line endings. `.gitattributes` keeps Git from converting `models/*.txt`. A copy checked out before
that rule can be repaired without changing the model:

```powershell
git pull
Remove-Item models\it3_lightgbm.txt, models\it3_spread.txt
git checkout -- models/it3_lightgbm.txt models/it3_spread.txt
git ls-files --eol models/*.txt     # both lines should show w/lf
```

**Flags on Windows.** Windows has no flag emoji, so Chrome and Edge would show two letters ("ES") instead of a
flag. The app bundles the **Twemoji Country Flags** font (78 KB, `app/static/fonts/TwemojiCountryFlags.woff2`, code
MIT, flag art Twemoji by Twitter, Inc. and other contributors, CC BY 4.0; see
`app/static/fonts/LICENSE-TwemojiCountryFlags.md`). It is loaded only for flag characters (`unicodeRange`), so it
changes nothing else, and it is credited in the app footer.

**Deploy on Streamlit Community Cloud:** sign in at https://share.streamlit.io, choose *Create app → Deploy a public
app from GitHub*, pick this repository, branch `main` and main file path `app/streamlit_app.py`, and set Python 3.12
under *Advanced settings*. Streamlit Cloud installs `app/requirements.txt` and reads `.streamlit/config.toml`.

## Run the tests

```powershell
.\.venv\Scripts\python.exe -m pytest tests
```

109 tests: the EDA numbers (`test_eda.py`: saved skewness and kurtosis match the data, no 2026 rows used, PCA and groups add up, report is self-contained), the design and flags (`test_ui_theme.py`: theme colors, no external CSS; `test_league_flags.py`: every league has its country's flag, England and Scotland their own, names, IDs and filtering unchanged, flag font bundled locally), model files keep LF line endings (`test_model_files.py`), the test-set lock (`test_test_lock.py`: no PIPELINE.md line reopens a used test set, the 2026 set is used once), app logic and charts (`test_fair_value.py`, `test_predictor_view.py`), leakage rules
(`test_features_v2.py`, `test_features_v3.py`), the predictor (`test_predictor.py`: the reloaded model reproduces
all saved 2026 predictions and ranges exactly, SHAP sums to the prediction, unseen categories and out-of-range
inputs are reported), new-player features (`test_feature_inputs.py`: parity with the training pipeline, required
inputs, impossible inputs, what-if recomputation) and photos (`test_player_images.py`, no network: every shipped photo is a real WebP image named by an app player ID with exactly one free-licence credit; the downloader stores 160 px WebP, resumes correctly without re-downloading finished photos, waits out rate limits, retries timeouts and cut-off downloads with back-off, tests the connection with full retries and stops cleanly only after repeated failed rounds).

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
