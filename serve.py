"""Serve the analytics report in a browser. Read-only.

Run:  python serve.py      then open http://127.0.0.1:5055
Reads the same extract file as report.py, never the live DB.
Four beats: build once, a JSON route, a chart route, a page.
"""

import contextlib
import io

from flask import Flask, abort, jsonify, render_template_string
from flask import send_from_directory

from report import OUT, build_charts, compute_insights, extract
from report import print_dashboard, transform

app = Flask(__name__)

# >>> BEAT 1 (serve): build the report once, at start-up
#     Same pipeline as the script: extract, transform, insights,
#     charts. print_dashboard prints, so catch its text rather
#     than write the wording twice. A page view reads no file.
df = transform(extract())
insights = compute_insights(df)
build_charts(df, insights)
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    print_dashboard(insights)
summary = buf.getvalue()


# >>> BEAT 2 (serve): a JSON route for other programs
#     jsonify cannot take a pandas Series or a Timestamp.
#     Convert first.
#     Only GET is allowed: a POST gets 405 for free.
@app.get("/api/insights")
def api_insights():
    return jsonify(
        top_asset_class=insights["top_asset_class"],
        asset_share_pct=insights["asset_share"].to_dict(),
        advisor_ratio=float(insights["advisor_ratio"]),
        weekly_value={f"{d:%Y-%m-%d}": float(v) for d, v in insights["weekly"].items()},
    )


# >>> BEAT 3 (serve): the charts, from a short list of names
#     OUT also holds report.py and your data. Never serve the
#     folder: /charts/report.py would hand out your code.
#     Look the name up instead.

CHARTS = {
    "asset_class": "dashboard_asset_class.png",
    "weekly": "dashboard_weekly_trend.png",
}

@app.get("/charts/<name>")
def chart(name):
    if name not in CHARTS:
        abort(404)
    return send_from_directory(OUT, CHARTS[name])


# >>> BEAT 4 (serve): a page for people
#     render_template_string escapes the values.
#     Open "/" in a browser.

PAGE = """<!doctype html>
<title>Trading Report - Dashboard</title><h1>Trading activity report</h1>
<pre>{{ summary }}</pre>
{% for key in charts %}<img src="/charts/{{ key }}" width=480>
{% endfor %}
"""

@app.get("/")
def home():
    return render_template_string(PAGE, summary=summary, charts=CHARTS)

if __name__ == "__main__":
    # debug reloads on save. Keep it on 127.0.0.1 (your machine
    # only), never on a shared network.
    app.run(host="127.0.0.1", port=5055, debug=True)
