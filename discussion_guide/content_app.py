"""Explanations for the Streamlit app in app/ (line numbers are the files' own line numbers).

Each file has blocks; each block has "range" (first, last line), optional "show" (lines printed, for long chart
options), "lines" notes and the six answers. For files with every_line=True the build checks that every non-blank
line is inside a block and covered by a note.
"""

INTRO = """
The app is what we run in the discussion (`streamlit run app/streamlit_app.py`, then open http://localhost:8501).
It **never trains a model** and never scores the locked test again. It has three pages:

**1. Fair value check** reads the iteration-3 predictions that `scripts/build_fair_value_data.py` saved once for all
19,364 players valued in the year to 12 June 2026, and shows them in three views: **Market board**, **Player view** and
**Can you trust it?**. This page is explained line by line below.

**2. Value predictor** runs the saved model on inputs you change or type in. **3. Data explorer** shows the exploratory
data analysis. These two pages are summarised, not explained line by line, at the end of this part.

The code is split on purpose: `fair_value.py` (data and logic) and `fv_charts.py` (chart settings) contain no
Streamlit code, so `tests/test_fair_value.py` can test them; `app_pages/fair_value_check.py` only draws the page.
`streamlit_app.py` and the other two Python modules are explained line by line, in blocks. `fv_charts.py` is mostly
long chart-styling dictionaries, so each chart function is shown as an excerpt and explained as a whole.
"""

FILES = [
    # ====================================================================== entry point
    {
        "file": "app/streamlit_app.py",
        "about": "The entry point Streamlit starts. It only sets up the page and the navigation.",
        "blocks": [{
            "range": (1, 25), "title": "Page setup and navigation",
            "lines": {
                "1-8": "Docstring: what the file does, how to run it, the three pages and the modules that hold "
                       "their logic and design.",
                "9": "Import `Path` to build the paths to the page files.",
                "11": "Import Streamlit, which turns this Python script into a web page.",
                "13": "`PAGES`: the `app_pages` folder, found from this file's own location, so the app works from "
                      "any terminal folder.",
                "15": "Browser-tab icon (a football) and a wide layout that uses the full screen width.",
                "17-18": "Comments: Fair value check needs no model; Value predictor runs the saved LightGBM model.",
                "19-24": "`st.navigation` with three `st.Page` entries: page file, title and icon. `default=True` "
                         "opens Fair value check first; the menu is placed at the top.",
                "25": "Run the selected page.",
            },
            "six": {
                "what": "Configures the browser tab and registers the three pages.",
                "why": "Streamlit's multipage navigation keeps the entry file tiny; all logic stays in modules "
                       "that can be tested.",
                "output": "A wide page with a football tab icon and a top menu: Fair value check, Value predictor, "
                          "Data explorer.",
                "interpretation": "Whatever page is selected is executed by `page.run()`.",
                "benefit": "Adding a page is one more `st.Page` line.",
                "limitations": "It requires a recent Streamlit "
                               "(we pin 1.68.0 in `app/requirements.txt`).",
            },
        }],
    },
    # ====================================================================== fair_value.py
    {
        "file": "app/fair_value.py",
        "about": "All the data handling of the page, without any Streamlit code: loading the saved tables, "
                 "formatting, filters, summaries, rankings, search and the plain-words reasons.",
        "blocks": [
            {
                "range": (1, 25), "title": "Docstring, imports and dates",
                "lines": {
                    "1-12": "Docstring: where the tables come from (the iteration-3 LightGBM, trained on 2022–2025, "
                            "scored once on 2026) and the five words used on the page: Transfermarkt value, model "
                            "value, 80% range, verdict, gap.",
                    "13": "Allows modern type hints such as `float | None` on older Python versions.",
                    "15-17": "`json` for saved results, `dataclass` for small record classes, `Path` for files.",
                    "19-20": "`numpy` and `pandas` for maths and tables.",
                    "22-23": "`ROOT` is the repository folder (two levels up from this file); `MODELS` holds the "
                             "saved tables.",
                    "24": "`REF_DATE`: 12 June 2026, the date of the values being checked.",
                    "25": "`DATA_CUTOFF`: 12 June 2025. The model only saw value history up to one year before "
                          "the snapshot (a value dated on the reference date would be the answer itself).",
                },
                "six": {
                    "what": "Describes the module and sets the folders and the two key dates.",
                    "why": "The dates encode the anti-leakage rule of iteration 3: a past value may be used only if "
                           "it is at least 365 days old.",
                    "output": "Constants used by the rest of the app (no screen output).",
                    "interpretation": "Everything after 12 June 2025 is invisible to the model; the charts draw "
                                      "that date as a dashed line.",
                    "benefit": "One place to read the vocabulary and the time rule.",
                    "limitations": "Hard-coded dates: a new snapshot needs these two lines changed and the data "
                                   "rebuilt.",
                },
            },
            {
                "range": (28, 54), "title": "The three verdicts",
                "lines": {
                    "28-37": "`Verdict`: a frozen (read-only) record with a key, short label, one-line title, icon "
                             "name, badge colour, chart colour and a plain-words meaning.",
                    "40-52": "`VERDICTS`: the three verdicts. 'below' (blue, arrow down), 'within' (grey, check), "
                             "'above' (red, arrow up), each with a meaning that names what the data cannot see.",
                    "53": "`VERDICT_ORDER`: the fixed display order below → within → above.",
                    "54": "`POSITIONS`: the four positions offered as filters.",
                },
                "six": {
                    "what": "Defines what 'below', 'within' and 'above the range' mean, with fixed colours and texts.",
                    "why": "The verdict is the app's main message; defining it once keeps every chart, badge and "
                           "table consistent.",
                    "output": "Used everywhere: tile colours, legend labels, badges and the 'What the verdict "
                              "means' row.",
                    "interpretation": "Blue/grey/red is a diverging scheme around 'in line'; each verdict always "
                                      "has a text label, so colour is never the only signal.",
                    "benefit": "Users read the same words and colours in all three views.",
                    "limitations": "Three buckets hide how far outside the range a player is (the 'Outside range' "
                                   "factor covers that).",
                },
            },
            {
                "range": (57, 89), "title": "Loading the saved tables",
                "lines": {
                    "57": "Section marker comment.",
                    "58-62": "`load_players`: read the player table, make the id an integer, hide 'value a year "
                             "ago' for players without value history, and index by player id.",
                    "65-66": "`load_reasons`: the saved SHAP reasons per player (the `value` column kept as text "
                             "because it mixes numbers and categories).",
                    "69-70": "`load_history`: every dated Transfermarkt valuation, with dates parsed.",
                    "73-75": "`load_base_value`: the model's starting point (an average player) turned from log "
                             "back to euros with `expm1`.",
                    "78-84": "`load_honesty`: the 2026 test results, the validation comparison and the coverage by "
                             "league, renamed for the page.",
                    "87-89": "`load_league_names`: league codes → readable names (e.g. GB1 → Premier League), plus "
                             "'League unknown'.",
                },
                "six": {
                    "what": "Reads the saved result files into tables.",
                    "why": "The app shows saved predictions instead of running the model, so it is fast and can "
                           "never re-score the test set.",
                    "output": "Tables for 19,364 players, their reasons, their value history, the honesty numbers "
                              "and the league names.",
                    "interpretation": "Every number on screen traces back to one of these files, written once by "
                                      "`scripts/build_fair_value_data.py`.",
                    "benefit": "Speed, reproducibility and test-set safety.",
                    "limitations": "The app cannot value a player who is not in the saved 2026 table (new players "
                                   "need a data rebuild).",
                },
            },
            {
                "range": (92, 109), "title": "Formatting euros and gaps",
                "lines": {
                    "92": "Section marker comment.",
                    "93-95": "`fmt_eur`: a missing value is shown as '–'.",
                    "96-99": "Millions: €2.5M, €1M (a trailing '.0' is removed), €45M (no decimal from about €10M).",
                    "100-102": "Thousands as €600K; below €1,000 as plain euros.",
                    "105-109": "`gap_words`: a gap under 0.5% reads 'the same as the model value'; otherwise e.g. "
                               "'40% below the model value'.",
                },
                "six": {
                    "what": "Turns numbers into short, readable text.",
                    "why": "Scouts read '€12M', not '12000000.0'.",
                    "output": "Texts such as €200M, €600K and '25% above the model value'.",
                    "interpretation": "Rounding is for reading only; the calculations use the full numbers.",
                    "benefit": "Consistent money format in every tile, table, chart label and sentence.",
                    "limitations": "Rounding hides small differences (two values can both show as €1.2M).",
                },
            },
            {
                "range": (112, 148), "title": "Filters",
                "lines": {
                    "112": "Section marker comment.",
                    "113-119": "`Filters`: the chosen leagues, positions, verdicts, age range and Transfermarkt "
                               "value range.",
                    "121-129": "`describe`: writes the filter in words ('all leagues; all positions; age 15–46; "
                               "...') for the caption above the KPIs.",
                    "132-136": "`_pair`: a slider gives (low, high); a single value is treated as (value, value).",
                    "139-148": "`apply_filters`: keep players inside the age and value ranges, then (only if "
                               "something is selected) inside the chosen leagues, positions and verdicts. An empty "
                               "list means 'all'.",
                },
                "six": {
                    "what": "Represents the user's filter choices and applies them to the player table.",
                    "why": "The market board must answer questions like 'Premier League attackers under 25'.",
                    "output": "The caption 'Showing 19,364 of 19,364 players: all leagues; all positions; age "
                              "15–46; Transfermarkt value €10K–€250M.' and the filtered table.",
                    "interpretation": "Filters combine with AND; inside one filter, choices combine with OR.",
                    "benefit": "The same filtered table drives every tile, chart and list, so they always agree.",
                    "limitations": "No free-text conditions (e.g. 'minutes > 2,000'); value bounds come from fixed "
                                   "slider steps.",
                },
            },
            {
                "range": (151, 173), "title": "KPI tiles and league table",
                "lines": {
                    "151-158": "`kpis`: number of players, share and count per verdict (0 when nothing is shown), "
                               "median gap, and total Transfermarkt and model value.",
                    "161-165": "`league_table`: an empty selection returns an empty table with the right columns.",
                    "166-170": "Per league: the share below/within/above (`crosstab` normalised per row), number "
                               "of players, median gap and total Transfermarkt value.",
                    "171-173": "Keep leagues with enough players, add the readable name, biggest total value first.",
                },
                "six": {
                    "what": "Summarises the filtered players into the five KPI tiles and one row per league.",
                    "why": "A quick overall picture before looking at single players.",
                    "output": "With no filter: **19,364** players, **79%** inside their range, **2,267 (12%)** "
                              "below, **1,822 (9%)** above, typical gap **−1%**.",
                    "interpretation": "79% inside matches the 80% design (78.7% on the test). A typical gap near 0% "
                                      "means no overall lean between Transfermarkt and the model.",
                    "benefit": "Shows at once whether a selection is unusual (e.g. a league with many 'above').",
                    "limitations": "The median gap hides spread; shares in very small leagues are noisy.",
                },
            },
            {
                "range": (176, 196), "title": "Ranking discounts and premiums",
                "lines": {
                    "176": "`BOARD_MIN_EUR`: €1M, the minimum value for the discount and premium lists.",
                    "179-184": "`outside_factor`: how far Transfermarkt's value is past the nearest range edge, as a "
                               "factor (1.0 = inside, 2.0 = twice past the edge).",
                    "187-191": "`ranked` docstring: below = biggest discounts first, above = biggest premiums "
                               "first, all = most valuable first.",
                    "192-193": "'all': sort by Transfermarkt value.",
                    "194-196": "Otherwise keep players worth at least €1M on either number with that verdict, and "
                               "sort by the outside factor.",
                },
                "six": {
                    "what": "Builds the three player lists: biggest discounts, biggest premiums, most valuable.",
                    "why": "Ranking by the outside factor is fairer than the raw % gap, because the range is wider "
                           "for players the model is less sure about.",
                    "output": "The 'Players' table with an 'Outside range' column such as ×2.0.",
                    "interpretation": "×2.0 for a 'below' player: Transfermarkt's value is half the range's low edge.",
                    "benefit": "Surfaces the most surprising cases worth a scout's attention.",
                    "limitations": "The €1M floor hides cheap players, because Transfermarkt uses round floor "
                                   "values there and a big % gap means little.",
                },
            },
            {
                "range": (199, 215), "title": "Search",
                "lines": {
                    "199-203": "`search`: split the text into words (accents and case removed); no words → no result.",
                    "204-206": "Keep players whose name + club contains every word; most valuable first, at most 40.",
                    "209-211": "`_fold`: lower-case and remove accents, so 'angel' finds 'Ángel'.",
                    "214-215": "`player_label`: 'Name · Club · League' for the pick list.",
                },
                "six": {
                    "what": "Finds players by name or club.",
                    "why": "The player view starts from a name.",
                    "output": "A list such as '3 matches' with 'Name · Club · League' entries.",
                    "interpretation": "All words must match, in any order ('Napoli Lobotka' works).",
                    "benefit": "Accent-insensitive search makes names in many languages easy to find.",
                    "limitations": "No spelling tolerance: a typo finds nothing.",
                },
            },
            {
                "range": (218, 249), "title": "Feature labels for the reasons",
                "lines": {
                    "218-220": "Comment: each model feature gets a readable label and a 'kind' that says how to "
                               "show its value.",
                    "221-249": "`FEATURES`: the 41 iteration-3 inputs, e.g. `prev_log_value` → 'Transfermarkt "
                               "value a year earlier' (shown in euros), `minutes_share` → 'Share of club minutes "
                               "played' (shown in %), `club_ppg` → 'Club points per game'.",
                },
                "six": {
                    "what": "Maps technical feature names to plain words and display formats.",
                    "why": "Users should read 'Value two years earlier: €8M', not 'prev_log_value_1y_before = 15.9'.",
                    "output": "The labels in 'Why the model says €...' on the player view.",
                    "interpretation": "The groups show what iteration 3 learns from: value history, form over two "
                                      "years, career totals, minutes by competition, club strength, teammates and "
                                      "profile.",
                    "benefit": "Explanations a non-specialist can read.",
                    "limitations": "Hand-written: a new model feature needs a new line, otherwise its raw name is "
                                   "shown.",
                },
            },
            {
                "range": (252, 300), "title": "Reasons in plain words and the player story",
                "lines": {
                    "252-255": "`show_value`: find the feature's kind; missing values read 'unknown'.",
                    "256-257": "Categories are shown as text (league codes as league names).",
                    "258-269": "Numbers by kind: log values → euros, log changes → %, shares → %, flags → yes/no, "
                               "counts without decimals, others with two decimals.",
                    "272-275": "`reasons_for`: the player's saved reasons in rank order (biggest first).",
                    "276-277": "Add the readable label and the formatted value of each feature.",
                    "278-279": "`factor = exp(push)`: a SHAP push on the log scale becomes a multiplier, shown as "
                               "×1.50.",
                    "280-282": "One sentence per reason, e.g. 'Age: 31 lowers the value (×0.70)'.",
                    "285-291": "`_num_or_str`: turn saved text back into a number when possible.",
                    "294-300": "`player_story`: two sentences with the Transfermarkt value, the model value, the "
                               "80% range and the verdict.",
                },
                "six": {
                    "what": "Turns the saved SHAP pushes into readable reasons and writes the player's story.",
                    "why": "Explainable AI in the app: each estimate comes with its biggest reasons.",
                    "output": "Bars like 'Transfermarkt value a year earlier: €40M ×1.85' and the sentence "
                              "'Transfermarkt has him at €X. Players with his data are typically worth about €Y ...'.",
                    "interpretation": "The model starts from an average player (about €455K) and multiplies: "
                                      "×1.50 = +50%, ×0.70 = −30%. Only the six biggest effects are shown.",
                    "benefit": "A user can check whether the reasons make football sense.",
                    "limitations": "Smaller effects are left out, so the shown factors do not multiply exactly to "
                                   "the estimate. SHAP explains the model, not the real world.",
                },
            },
        ],
    },
    # ====================================================================== the page
    {
        "file": "app/app_pages/fair_value_check.py",
        "about": "The page itself: cached data, page state, the header and the three views.",
        "blocks": [
            {
                "range": (1, 26), "title": "Imports and page constants",
                "lines": {
                    "1-5": "Docstring: the page compares Transfermarkt's 2026 values with the model; it scores "
                           "nothing; the logic lives in the tested modules.",
                    "6-10": "Imports: `sys`, `Path`, `pandas`, `streamlit`.",
                    "12": "Add the `app/` folder to the import path, so the app's own modules can be imported.",
                    "13-14": "Import the logic (`FV`) and chart (`FC`) modules (`noqa` tells the linter the late "
                             "import is intended).",
                    "15-17": "Import the league flags (`LF`), the local player photos (`PI`) and the shared look (`UI`).",
                    "19-20": "`VIEWS`: the three views with their icons.",
                    "21-22": "`BOARDS`: the three player lists.",
                    "23": "`VALUE_STEPS`: the value slider's steps from €10K to €250M.",
                    "24-25": "Full age range (15–46) and value range, used as defaults and by Reset.",
                    "26": "Short verdict texts for the table: '↓ below range', '= within range', '↑ above range'.",
                },
                "six": {
                    "what": "Imports the modules and defines the page's fixed options.",
                    "why": "Keeping options in constants makes the widgets and the Reset button use the same values.",
                    "output": "No screen output; these feed the controls.",
                    "interpretation": "Value steps are uneven on purpose (×2.5 / ×2 steps), matching a log scale.",
                    "benefit": "Easy to change a range in one place.",
                    "limitations": "The value steps are fixed; a user cannot type an exact value.",
                },
            },
            {
                "range": (29, 62), "title": "Cached data",
                "lines": {
                    "29": "Section marker comment.",
                    "30-52": "Five loaders wrapped in `@st.cache_data`: each file is read once per server and then "
                             "reused for every visitor and every click.",
                    "55-57": "`photo_credits`: the photographer and licence of each player photo, also cached.",
                    "60": "`P`: the player table; `NAMES`: the league names.",
                    "61": "`FLAGS`: league names with the country's flag, for display only; filters use the codes.",
                    "62": "`LEAGUES_BY_SIZE`: league codes sorted by total value, for the league filter list.",
                },
                "six": {
                    "what": "Loads the saved tables once and keeps them in memory.",
                    "why": "Streamlit re-runs the whole script on every click; caching avoids re-reading the files "
                           "each time.",
                    "output": "A fast page after the first load.",
                    "interpretation": "The cache is keyed by the function; the data never changes while the server "
                                      "runs.",
                    "benefit": "Responsive filtering on 19,364 players.",
                    "limitations": "If the files are rebuilt, the server must be restarted (or the cache cleared) "
                                   "to see them.",
                },
            },
            {
                "range": (65, 126), "title": "Page state and callbacks",
                "lines": {
                    "65": "Section marker comment.",
                    "66-70": "`init_state`: on first load, open the player given in the URL (`?player=123`) if it "
                             "is a valid id; otherwise no player.",
                    "71-73": "Start with no league, position or verdict filter.",
                    "76-82": "`open_player`: remember the player, switch to the player view and put the id in the "
                             "URL (so the link can be shared).",
                    "85-89": "`on_scatter_select`: when a dot is clicked, find which player it is and open him.",
                    "92-100": "`on_league_select`: clicking a league bar filters on that league; clicking it again "
                             "removes the filter.",
                    "103-106": "`on_table_click`: the 'Open' button of a table row opens that player.",
                    "109-110": "`on_pick`: choosing a search result opens that player.",
                    "113-115": "`reset_filters`: clear all filters and reset the age and value sliders.",
                    "118-126": "`card_header`: a bold title with an optional caption on the left and a slot for "
                               "controls on the right.",
                },
                "six": {
                    "what": "Keeps track of what the user selected and reacts to clicks.",
                    "why": "Clicking a chart should do something useful: open a player or filter a league.",
                    "output": "Clicking a dot opens the Player view; clicking a league bar filters the board; the "
                              "URL changes to `?player=<id>`.",
                    "interpretation": "`st.session_state` is the page's memory between re-runs; callbacks run "
                                      "before the page is redrawn.",
                    "benefit": "Charts become navigation, and a player's page can be shared as a link.",
                    "limitations": "Clicking a dot depends on the chart's selection event mapping back to the "
                                   "right row (tested in `tests/test_fair_value.py`).",
                },
            },
            {
                "range": (129, 139), "title": "Header and view switch",
                "lines": {
                    "129": "Initialise the state before drawing anything.",
                    "131": "Section marker comment.",
                    "132-133": "Apply the shared dark design and draw the page title.",
                    "134-137": "Intro sentence with the number of players, the reference date and the 80% range.",
                    "138-139": "The three-way view switch, kept in the URL (`bind='query-params'`) so a link opens "
                               "the same view.",
                },
                "six": {
                    "what": "Draws the title, the one-sentence explanation and the view switch.",
                    "why": "A newcomer should understand the page's question in one sentence.",
                    "output": "'Is a player's Transfermarkt value in line with what his data says? For all **19,364 "
                              "players** valued in the year to **12 June 2026** ...' and the buttons Market board / "
                              "Player view / Can you trust it?",
                    "interpretation": "The sentence states the training years (2022–2025) to make the time-based "
                                      "test clear.",
                    "benefit": "Sets the right expectation before any number is shown.",
                    "limitations": "The player count is fixed by the saved data.",
                },
            },
            {
                "range": (142, 177), "title": "Market board: filters and KPI tiles",
                "lines": {
                    "142-143": "Section marker comment and the start of the `market_board` view.",
                    "144-154": "One row of controls: league list, position and verdict pills, an 'Age and value' "
                               "pop-over with two sliders, and a Reset button.",
                    "156-159": "Build the `Filters` object from the widgets, filter the players and write the "
                               "caption in words.",
                    "160-163": "If nothing matches, explain how to fix it and stop this view.",
                    "165-177": "Five KPI tiles (players, inside range, below, above, typical gap), each with a help "
                               "tooltip.",
                },
                "six": {
                    "what": "Lets the user narrow down the players and shows the five headline numbers.",
                    "why": "To compare any group of players with the whole market.",
                    "output": "All players: Players 19,364; Inside their range 79%; Below range 2,267 (12%); Above "
                              "range 1,822 (9%); Typical gap −1%.",
                    "interpretation": "The tooltips explain each tile, e.g. 'By design about 8 in 10 players sit "
                                      "inside their 80% range; the 2026 test gave 78.7%.'",
                    "benefit": "Instant summary for any selection; the empty state says how to recover.",
                    "limitations": "Percentages are rounded to whole numbers.",
                },
            },
            {
                "range": (179, 196), "title": "Market board: scatter and league bars",
                "lines": {
                    "179": "Two columns: a wider one for the scatter, a narrower one for the leagues.",
                    "180-182": "Card title and caption for the scatter.",
                    "183-184": "Build the scatter options and keep the source table to map clicks back to players.",
                    "185-187": "Draw the interactive chart; `alt` gives a text description for screen readers.",
                    "188-193": "League card: the league table, its top 25 leagues, and the order used to map clicks.",
                    "194-196": "Draw the stacked league bars, with a height that grows with the number of leagues.",
                },
                "six": {
                    "what": "Shows every player as a dot (model value vs Transfermarkt value) and the verdict mix of "
                            "each league.",
                    "why": "The scatter shows agreement at a glance; the league bars show where the market leans.",
                    "output": "A log-log scatter with a dashed 'Transfermarkt = model' diagonal, blue dots below, "
                              "red above, grey within; 100% stacked bars for the 25 biggest leagues.",
                    "interpretation": "Dots on the diagonal agree; the further a coloured dot is from it, the bigger "
                                      "the disagreement. Log axes give cheap and expensive players equal room.",
                    "benefit": "Click a dot to open the player; click a league to filter.",
                    "limitations": "Thousands of overlapping dots: the 'within' dots are drawn small and faint so "
                                   "that outliers stay visible.",
                },
            },
            {
                "range": (198, 252), "title": "Market board: player lists",
                "lines": {
                    "198-201": "Card title and caption explaining the €1M floor and the gap.",
                    "202-203": "Switch between Biggest discounts / Biggest premiums / Most valuable.",
                    "204-207": "Rank the filtered players (top 100); if none, say so and stop.",
                    "208": "Remember the player ids in table order, for the 'Open' buttons.",
                    "209": "Show the first six players of the list as photo cards.",
                    "210-216": "Build the table: open button, player, club, league, position, age, Transfermarkt "
                               "value, model value, range low/high, gap and verdict.",
                    "217-218": "For discounts and premiums, add the 'Outside range' factor.",
                    "219-236": "Show the table with formats (compact euros, %, ×factor), pinned name columns and a "
                               "clickable 'Open' button per row.",
                    "239-252": "`featured_cards`: six cards with photo, club, market value, model value and gap; "
                               "'Open' shows that player.",
                },
                "six": {
                    "what": "Lists the players worth a closer look.",
                    "why": "A scout wants names, not only charts.",
                    "output": "Six player cards, then a sortable table of up to 100 players with values, range, gap, outside factor and "
                              "verdict.",
                    "interpretation": "The top of the discounts list is not 'the best bargain' but 'the value the "
                                      "data finds most surprising'.",
                    "benefit": "Turns the model into a shortlist that can be opened player by player.",
                    "limitations": "The list reflects Transfermarkt vs model only; injuries, contracts and potential "
                                   "are not in the data.",
                },
            },
            {
                "range": (255, 303), "title": "Player view: search, examples and header",
                "lines": {
                    "255-256": "Section marker comment and the start of the `player_view` view.",
                    "257-266": "A live search box; matches appear in a pick list; no match → a short message.",
                    "268-277": "No player selected yet: a hint and seven example players (3 most valuable, 2 "
                               "biggest discounts and 2 biggest premiums worth €5M+).",
                    "279-280": "The selected player's row and verdict.",
                    "281-287": "Left column: the player card with photo (or a placeholder), role, age, both values and "
                               "the photo credit.",
                    "288-303": "Right column: name, badges (verdict, club, league, role and age, nationality), the "
                               "two-sentence story, and a 'Try a what-if' button that opens this player in the "
                               "Value predictor.",
                },
                "six": {
                    "what": "Finds a player and introduces him.",
                    "why": "The discussion often starts from a famous name.",
                    "output": "A photo card and a header with the name, coloured verdict badge and grey fact badges, then the story "
                              "sentence.",
                    "interpretation": "The verdict badge colour matches the board (blue/grey/red).",
                    "benefit": "Examples make the page usable without typing.",
                    "limitations": "Only players in the 2026 snapshot can be found.",
                },
            },
            {
                "range": (305, 339), "title": "Player view: range rail, numbers, reasons and history",
                "lines": {
                    "305-311": "'Where his value sits': the range rail chart (the model's 80% band, the model value, "
                               "and Transfermarkt's value as a pin, on a log scale).",
                    "313-319": "Four tiles: Transfermarkt value, model value, 80% range, gap.",
                    "321": "Two columns of equal width.",
                    "322-329": "'Why the model says €...': the six biggest reasons as bars, starting from a typical "
                               "player's value.",
                    "330-339": "'Transfermarkt value over time': the valuation history with the dashed line where "
                               "the model's knowledge stops, or a note if there is no history.",
                },
                "six": {
                    "what": "Shows where Transfermarkt's value sits against the model's range, why the model says "
                            "what it says, and how the value moved over time.",
                    "why": "A verdict needs evidence: the range, the reasons and the history.",
                    "output": "A rail chart (pin inside or outside the shaded band), four tiles, a reasons bar chart "
                              "(×factors) and a step-line history chart.",
                    "interpretation": "If the pin is between the dashed lines, the value is within range. A jump in "
                                      "the history after the dashed line is something the model could not see.",
                    "benefit": "The user can judge the verdict instead of trusting it blindly.",
                    "limitations": "Six reasons only; the history covers valuations in the data since 2018.",
                },
            },
            {
                "range": (341, 356), "title": "Player view: the data behind it",
                "lines": {
                    "341-342": "A card titled 'The data behind it'.",
                    "343-353": "A small table: last-12-month games, minutes, goals and assists; the value a year "
                               "earlier (or 'none'); the range group (experienced, no history, young); and the "
                               "meaning of his verdict.",
                    "354-356": "A caption reminding that a gap is a question, not an answer, and that about 2 in 10 "
                               "players fall outside their range by design.",
                },
                "six": {
                    "what": "Lists the key facts the model used for this player and a caution.",
                    "why": "To keep the user honest about what the model knows and does not know.",
                    "output": "Four rows of facts and the closing caption.",
                    "interpretation": "The range group explains why some ranges are wider (young players and players "
                                      "without history are harder to value).",
                    "benefit": "Prevents over-reading a single verdict.",
                    "limitations": "Only a few of the 41 inputs are listed.",
                },
            },
            {
                "range": (359, 403), "title": "'Can you trust it?' view",
                "lines": {
                    "359-360": "Section marker comment and the start of the `trust_view` view.",
                    "361-364": "Load the honesty numbers and explain how the model was trained and tested once.",
                    "365-373": "Four tiles: typical error 2026, copying last year's value, R² (log), share inside "
                               "the 80% range.",
                    "375-384": "Left card: error bars (old model, copy last year, validation, 2026 test) and "
                               "coverage per player type.",
                    "385-392": "Right card: coverage per league (200+ players), with how many land in 75–85%.",
                    "394-403": "'Limits': four honest bullet points (1 in 6 off by more than 2×, a gap is not a "
                               "mispricing, per-league ranges not promised, the old model is in the report).",
                },
                "six": {
                    "what": "Shows the model's test results and its limits inside the app.",
                    "why": "Users should see how good the model is before trusting a verdict.",
                    "output": "Typical error **25%** (2026) vs **33%** for copying last year; R² **0.88**; **78.7%** "
                              "inside the range; per type 78.8% / 77.9% / 78.6%; **16 of 33** leagues in 75–85%; "
                              "16% of players off by more than 2×.",
                    "interpretation": "The model is clearly better than the simple rule, and its range is honest "
                                      "overall and per player type, but not in every league.",
                    "benefit": "Transparency builds trust and helps answer examiner questions from the live app.",
                    "limitations": "The numbers describe one test year (2026).",
                },
            },
            {
                "range": (406, 407), "title": "Show the selected view",
                "lines": {
                    "406": "Pick the function of the selected view from a dictionary and run it.",
                    "407": "Draw the footer with the photo and flag credits.",
                },
                "six": {
                    "what": "Draws the view chosen with the switch.",
                    "why": "Only one view is drawn per run, which keeps the page fast.",
                    "output": "The Market board, the Player view or the trust view.",
                    "interpretation": "A dictionary is a compact replacement for an if/elif chain.",
                    "benefit": "Adding a view means adding one function and one entry.",
                    "limitations": "An unknown view key would raise an error (the switch only offers the three "
                                   "known keys).",
                },
            },
        ],
    },
    # ====================================================================== charts
    {
        "file": "app/fv_charts.py",
        "every_line": False,
        "about": "Chart settings for Apache ECharts, written as plain Python dictionaries (no Streamlit), so they "
                 "can be tested. Most lines are styling, so each chart is shown as an excerpt.",
        "blocks": [
            {
                "range": (1, 35), "title": "Colours and shared helpers",
                "lines": {
                    "1-7": "Docstring: one meaning per colour: verdict blue/grey/red, model violet, Transfermarkt "
                           "grey.",
                    "9-15": "Imports; `fair_value` is reused for verdicts and formatting.",
                    "17-27": "Colour constants and shared grid, legend and grid-line styles.",
                    "31-34": "`_log_bounds`: axis limits for a log axis: round down/up to whole powers of ten "
                             "around the data, with some padding.",
                },
                "six": {
                    "what": "Sets the colour rules and a helper for log-scale axes.",
                    "why": "Market values span €10K to €200M; only a log axis shows them all readably.",
                    "output": "Consistent colours and axes in all charts.",
                    "interpretation": "Purple always means 'the model', grey 'Transfermarkt history', amber 'a hypothetical "
                                      "estimate'. The steps were chosen for the dark page.",
                    "benefit": "Users learn the colour code once.",
                    "limitations": "Log axes need explaining to a non-technical audience.",
                },
            },
            {
                "range": (37, 100), "show": (41, 50), "title": "range_rail: the player's range",
                "lines": {
                    "37-38": "Section comment and the names of the two lanes: 'Transfermarkt' and 'Model range'.",
                    "41-50": "Read the range, model value and Transfermarkt value (and last year's value), then set "
                             "log limits around them.",
                    "51-99": "Draw the 80% band as a thick violet line with dashed edges, the model value as a "
                             "bar mark, Transfermarkt's value as a pin coloured by verdict, and (if known) a dotted "
                             "arrow from last year's value.",
                },
                "six": {
                    "what": "Builds the 'Where his value sits' chart.",
                    "why": "The question 'is the pin inside the lines?' should be answered at a glance.",
                    "output": "Two lanes on one log euro axis: model range on top, Transfermarkt below.",
                    "interpretation": "Pin between the dashed lines = within range; the arrow shows the move since a "
                                      "year earlier.",
                    "benefit": "One picture explains the verdict.",
                    "limitations": "Log distances look smaller than euro distances for expensive players.",
                },
            },
            {
                "range": (102, 160), "show": (103, 116), "title": "market_scatter and selected_player",
                "lines": {
                    "103-113": "Build a source table (model value, Transfermarkt value, name, club, gap, verdict, id).",
                    "114-133": "One scatter series per verdict (within drawn small and faint) plus the dashed "
                               "diagonal 'Transfermarkt = model'.",
                    "134-147": "Log axes, tooltips, zoom with the mouse wheel; return the option and the source.",
                    "150-160": "`selected_player`: turn a clicked dot (series name + position) back into a player id.",
                },
                "six": {
                    "what": "Builds the market scatter and maps clicks back to players.",
                    "why": "Agreement between two numbers is best shown as distance from a diagonal.",
                    "output": "The interactive scatter on the Market board.",
                    "interpretation": "Above the diagonal = Transfermarkt higher than the model; below = lower.",
                    "benefit": "Exploration by clicking; the click mapping is unit-tested.",
                    "limitations": "Many overlapping dots in the middle of the cloud.",
                },
            },
            {
                "range": (163, 214), "show": (164, 173), "title": "league_bars and reason_bars",
                "lines": {
                    "164-187": "100% stacked bars per league (biggest league on top); height grows 22 px per league.",
                    "191-214": "Reason bars: the push of each reason on the log scale, labelled with its ×factor, "
                               "darker when it raises the value and lighter when it lowers it.",
                },
                "six": {
                    "what": "Builds the league verdict-mix bars and the reasons chart.",
                    "why": "Shares are compared best on a common 0–100% scale; pushes left/right of zero show "
                           "direction.",
                    "output": "The league card on the Market board and 'Why the model says €...' on the Player view.",
                    "interpretation": "A longer bar to the right = a stronger push up.",
                    "benefit": "Readable explanations without formulas.",
                    "limitations": "Only the leagues and reasons that fit on screen are shown.",
                },
            },
            {
                "range": (217, 299), "show": (218, 224), "title": "history_chart, error_bars and coverage_bars",
                "lines": {
                    "218-249": "Value history as a step line, a dashed line at 12 June 2025 ('model's value history "
                               "ends'), and the 2026 model value with its range.",
                    "253-274": "Error bars: old model 46.4%, copy last year, validation and 2026 test errors.",
                    "277-299": "Coverage per league as dots (the axis starts at 50%, so bars would mislead) with the "
                               "75–85% target zone and an 80% line.",
                },
                "six": {
                    "what": "Builds the history chart and the two charts of the trust view.",
                    "why": "To show what the model could see, and how honest it was on the test.",
                    "output": "The history card and the error and coverage cards.",
                    "interpretation": "Dots outside the grey zone are leagues where the range was too narrow or too "
                                      "wide in 2026.",
                    "benefit": "Good chart choices (dots, not bars, on a cut axis) avoid misleading pictures.",
                    "limitations": "The iteration-1 error (46.4%) is typed in as a fixed number.",
                },
            },
            {
                "range": (302, 345), "show": (307, 314), "title": "estimate_rail: used by the Value predictor",
                "lines": {
                    "302-304": "Amber marks a hypothetical estimate, so it is never mistaken for a real value.",
                    "307-340": "`estimate_rail`: one lane per estimate with its 80% range on one log euro axis, plus "
                               "an optional Transfermarkt pin.",
                    "343-345": "`estimate_height`: the chart grows with the number of lanes.",
                },
                "six": {
                    "what": "Draws a what-if estimate next to the recorded model value.",
                    "why": "The effect of a change is easiest to see on one shared axis.",
                    "output": "Up to three lanes: What-if (amber), Model as recorded (purple), Transfermarkt (pin).",
                    "interpretation": "The distance between the amber and purple marks is the effect of the change.",
                    "benefit": "Real and hypothetical numbers stay clearly apart.",
                    "limitations": "It shows the model's answer, not what would really happen to the player.",
                },
            },
        ],
    },
]

# Pages added later: summarised, not explained line by line.
NEW_PAGES = [
    {
        "title": "Value predictor (app/app_pages/value_predictor.py)",
        "about": "Two modes: **What-if for a player** and **New player**. The scoring is in `src/predictor.py`, the 41 "
                 "features are built by `src/feature_inputs.py`, and the wording is in `app/predictor_view.py`.",
        "six": {
            "what": "Runs the saved LightGBM model on a player's numbers after you change them, or on a player you "
                    "describe in a form.",
            "why": "To answer 'what would the model say if he had played more?' and to value a player who is not in the "
                   "data.",
            "output": "A hypothetical value, its 80% range and the six biggest SHAP reasons, next to the recorded "
                      "model value and Transfermarkt's value.",
            "interpretation": "Compare the what-if with the **recorded model value**: the difference is the effect of "
                              "the change on the model, not on the real market.",
            "benefit": "Makes the model testable by hand. `tests/test_predictor.py` checks that the reloaded model "
                       "gives exactly the saved 2026 predictions; no score is computed, so the test stays used once.",
            "limitations": "Trees cannot extrapolate: numbers outside the training range are flagged and answered as "
                           "the nearest edge. Players without value history have about 55% median error in validation.",
        },
    },
    {
        "title": "Data explorer (app/app_pages/data_explorer.py)",
        "about": "The interactive side of `report/eda_report.html`, built by `scripts/build_eda_report.py` from the "
                 "2022–2025 data only (96,932 rows). The chart logic is in `app/eda_view.py`.",
        "six": {
            "what": "Shows skewness and kurtosis before and after a transformation, a pairplot, and PCA with player "
                    "groups.",
            "why": "To see the shape of the data and to show why the value is modelled on a log scale.",
            "output": "Market value: skewness **9.62** raw, **0.55** after `log(1 + x)`; kurtosis 145.7 → 0.4.",
            "interpretation": "Raw values have a very long right tail (a few stars). After the log the shape is close "
                              "to symmetric. The 8.07 in the report is iteration 1's single 2026 table; 9.62 is the "
                              "2022–2025 rows.",
            "benefit": "Covers the bonus requirements (skewness, pairplot, PCA, clusters) and opens offline.",
            "limitations": "It describes the data and does not change the model. The dots are a random sample of 1,500 "
                           "players from 2025.",
        },
    },
]
