# Data

## In this repo

| File | Rows × columns | Content |
|---|---|---|
| `processed/it3_dev.csv.gz` | 96,932 × 45 | development snapshots (12 June 2022, 2023, 2024, 2025): one row per player per snapshot, the 41 features, `log_value` (target) and IDs |
| `processed/it3_test.csv.gz` | 19,364 × 45 | the 2026 test snapshot. Scored once (`ml_pipeline/iteration3/.guard_state.json`, `test_touches = 1`); its predictions are in `models/it3_test_predictions.csv` |

Read them with `pd.read_csv("data/processed/it3_dev.csv.gz", parse_dates=["ref_date"])`.

## Not in this repo: the raw Kaggle files

Download the Transfermarkt dataset from Kaggle, [`davidcariboo/player-scores`](https://www.kaggle.com/datasets/davidcariboo/player-scores)
(CC0), and put these files directly in `data/`:

| File | Size |
|---|---|
| `players.csv` | 19 MB |
| `player_valuations.csv` | 38 MB |
| `appearances.csv` | 190 MB |
| `games.csv` | 28 MB |
| `clubs.csv` | 0.2 MB |

They are git-ignored. The iteration-3 scripts in `ml_pipeline/iteration3/` build the snapshots from them
(`it3_01_eda.py`, `it3_02_prep.py`). The download must be the snapshot up to 2026-06-12 to reproduce the same rows.
