"""report.py: the team's copy of the repo's dashboard_demo.py, with the
three edits from the Tuesday handout (data path and column map, extract(),
and a print_dashboard that works with one week of data).

For this demo the column names already match, so COLUMN_MAP is empty.
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA_PATH = Path(__file__).resolve().parent / "data" / "trades.csv"
COLUMN_MAP = {}           # your column: the name the report uses
OUT = Path(__file__).resolve().parent


def extract():
    df = pd.read_csv(DATA_PATH).rename(columns=COLUMN_MAP)
    df["trade_date"] = pd.to_datetime(df["trade_date"])
    return df

def transform(df):
    # This dataset is already clean (Module 6's messy twin is what needed real cleaning);
    # transform() still exists as its own stage so a future dirtier source slots in here.
    return df

def load(df, out_path):
    df.to_csv(out_path, index=False)
    return out_path

def compute_insights(df):
    asset_share = (df.groupby("asset_class")["value"].sum() / df["value"].sum() * 100).round(1)
    top_asset_class = asset_share.idxmax()

    mean_by_advisor = df.groupby("advisor")["value"].mean().round(2)
    top_advisor = mean_by_advisor.idxmax()
    bottom_advisor = mean_by_advisor.idxmin()
    ratio = round(mean_by_advisor[top_advisor] / mean_by_advisor[bottom_advisor], 1)

    weekly = df.set_index("trade_date")["value"].resample("W").sum()

    return {
        "asset_share": asset_share,
        "top_asset_class": top_asset_class,
        "mean_by_advisor": mean_by_advisor,
        "top_advisor": top_advisor,
        "bottom_advisor": bottom_advisor,
        "advisor_ratio": ratio,
        "weekly": weekly,
    }

def build_charts(df, insights):
    totals = df.groupby("asset_class")["value"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(totals.index, totals.values, color="#1E6FA8")
    ax.set_title("Total Trade Value by Asset Class ($)")
    ax.set_ylabel("Total Value ($)")
    ax.set_ylim(bottom=0)
    fig.tight_layout()
    fig.savefig(OUT / "dashboard_asset_class.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(insights["weekly"].index, insights["weekly"].values, marker="o", color="#1E6FA8")
    ax.set_title("Total Trade Value by Week ($)")
    ax.set_ylabel("Total Value ($)")
    ax.set_xticks(insights["weekly"].index)
    ax.set_xticklabels([d.strftime("%Y-%m-%d") for d in insights["weekly"].index])
    fig.tight_layout()
    fig.savefig(OUT / "dashboard_weekly_trend.png")
    plt.close(fig)

def print_dashboard(insights):
    print("=== Mission Dataset: Weekly Analytics Dashboard ===\n")
    print(f"1. {insights['top_asset_class']} accounts for "
          f"{insights['asset_share'][insights['top_asset_class']]}% of total trade value.")
    print(f"2. {insights['top_advisor']}'s average trade "
          f"(${insights['mean_by_advisor'][insights['top_advisor']]:,.2f}) is "
          f"{insights['advisor_ratio']}x {insights['bottom_advisor']}'s "
          f"(${insights['mean_by_advisor'][insights['bottom_advisor']]:,.2f}).")
    busiest = insights["weekly"].idxmax()
    print(f"3. The busiest week ended {busiest:%d %b}: ${insights['weekly'].max():,.2f}.")
    print("\nCharts saved: dashboard_asset_class.png, dashboard_weekly_trend.png")

if __name__ == "__main__":
    raw = extract()
    clean = transform(raw)
    load(clean, OUT / "dashboard_data_loaded.csv")
    insights = compute_insights(clean)
    build_charts(clean, insights)
    print_dashboard(insights)
