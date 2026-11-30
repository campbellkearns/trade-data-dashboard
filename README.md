# Lab: serve your report in a browser

You have a report that prints three insights and saves two charts (`report.py`). In this lab you put it behind a small Flask server, so someone can open it in a browser without running Python.

**Use the tests to get started.** `test_serve.py` is already written and it already fails. You are done when `python -m pytest` says `8 passed`. Run it first, read what it asks for, and work from there.

**For:** a pair that has finished Tuesday's analytics slice, or anyone who wants to try this without their own project data. It uses the sample `data/trades.csv`.
**Time:** about 45 minutes. That is an estimate. 

## What is in this folder

| File | What it is |
|---|---|
| `report.py` | The finished report: `extract`, `transform`, `compute_insights`, `build_charts`, `print_dashboard`. **Read it, don't change it.** |
| `serve.py` | **Yours.** An empty Flask app with four commented parts. It runs, and every page is a 404. |
| `test_serve.py` | Eight tests, written for you. Don't change them. |
| `data/trades.csv` | The extract the report reads |

## Set up

Work from this folder, in Git Bash. Use your `.venv` from Monday if it is on (`(.venv)` in your prompt). It has pandas, matplotlib and pytest, so you only need Flask:

```
python -m pip install flask
```

No `.venv`? Make one here:

```
py -m venv .venv
source .venv/Scripts/activate
python -m pip install flask pandas matplotlib pytest
```

(Mac: `python3 -m venv .venv`, then `source .venv/bin/activate`. PowerShell: `.venv\Scripts\Activate.ps1`.)

## Step 0: run the tests and read them

```
python -m pytest
```

You should see `5 failed, 3 passed`. Open `test_serve.py` and read the five that fail. Each one is a sentence about your server:

| Test | What it wants |
|---|---|
| `test_api_insights_has_numbers` | `GET /api/insights` returns JSON with `top_asset_class`, `asset_share_pct` and `advisor_ratio` |
| `test_report_is_read_only` | A `POST` to that URL gets a 405 |
| `test_charts_are_png_images` | `/charts/asset_class` and `/charts/weekly` return PNG images |
| `test_home_page_shows_the_report` | `/` shows the report text and links to the chart |

The three that pass are `test_other_files_are_not_served`. They pass today only because the server has no routes. **Keep them green.** One of them will turn red if you take a shortcut in Part 3.

## The four parts

`serve.py` has four comments headed `BEAT 1` to `BEAT 4`. Each is one part. The imports you need are already at the top. Run `python -m pytest` after each part and check the line below.

**Part 1. Build the report once, when the server starts.**
Do the same four steps as the `__main__` block in `report.py`: extract, transform, insights, charts. `print_dashboard` prints its text instead of returning it, and you will want that text for Part 4. `contextlib.redirect_stdout` with an `io.StringIO` buffer catches it.
*Check:* `python serve.py` starts with no error and two `.png` files appear in the folder. Tests: still `5 failed, 3 passed`. Stop the server with Ctrl+C.

**Part 2. A JSON route.**
`@app.get("/api/insights")` and `jsonify`. `jsonify` only takes plain Python: it will not take a pandas Series, and it will not take a date as a key. Convert them (`Series.to_dict()`, `float(...)`, and `f"{d:%Y-%m-%d}"` for the weekly dates).
*Check:* `3 failed, 5 passed`.

**Part 3. The charts, from a short list.**
`report.py` saves `dashboard_asset_class.png` and `dashboard_weekly_trend.png` next to itself, in `OUT`. The tests ask for `/charts/asset_class` and `/charts/weekly`, which are not file names. Use a dict from the short name to the file name, `abort(404)` for any name that is not in it, and `send_from_directory(OUT, ...)` for the rest.
Try the shortcut first if you want to see why: serve `name` straight from `OUT`. Run the tests and read which ones fail.
*Check:* `1 failed, 7 passed`.

**Part 4. A page for people.**
`@app.get("/")` and `render_template_string`. The page needs the report text from Part 1 (in a `<pre>`), and one `<img>` for each chart, using the same `/charts/...` URLs. `render_template_string` escapes the values you give it, which is what you want.
*Check:* `8 passed`.

## Done when

- `python -m pytest` says `8 passed`.
- `python serve.py` runs, and `http://127.0.0.1:5055` shows the report text and both charts in your browser.
- `http://127.0.0.1:5055/charts/report.py` is a 404 in the browser, and `curl http://127.0.0.1:5055/api/insights` returns the JSON.

Post `serve-it done` in the class chat. Stuck for 5 minutes? Post what you tried.

## The tests can't see everything

Passing tests do not mean the page looks right. Open it and look. Then talk through these with your pair:

1. Equity is **57.0%** of value on the page. `trades.csv` has GBP and USD trades, and the report adds them together. In C9 we converted to GBP first and got 54%. Would you show this page to a stakeholder yet?
2. The server builds the report once, at start-up. What happens when `trades.csv` changes? When is that fine, and when is it not?
3. Only your own machine can open `http://127.0.0.1:5055`. Why is that what you want?

## Common mistakes

| You see | Likely cause |
|---|---|
| `No module named 'flask'` | Flask is not installed in the `.venv` that is on |
| `No module named 'report'`, or no tests found | You are not in this folder |
| `Object of type Series is not JSON serializable` | A pandas object went into `jsonify`. Convert it first |
| `keys must be str, int, float, bool or None, not Timestamp` | A date went in as a key. Format it as text |
| `The view function ... did not return a valid response` | A route is missing its `return` |
| A change does not show up | You did not save, or there is a syntax error. Look at the terminal |
| `Address already in use` | An earlier server is still running. Ctrl+C it |

## Stretch

1. **Test first.** Pick a number the page shows that `/api/insights` does not return, such as the busiest week. Write a failing test for it in `test_serve.py`, then make it pass.
2. **Your own project.** Copy `serve.py` into your team's `analytics/` folder, next to your `report.py`, and run the same tests. You will need to change `Equity` in the first test to match your data.
