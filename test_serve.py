"""Tests for serve.py with Flask's test client (no server).

Run:  python -m pytest
"""
import pytest

from serve import app


@pytest.fixture(scope="module")
def client():
    return app.test_client()


def test_api_insights_has_numbers(client):
    r = client.get("/api/insights")
    assert r.status_code == 200
    body = r.get_json()
    assert body["top_asset_class"] == "Equity"
    assert body["advisor_ratio"] > 1
    total = sum(body["asset_share_pct"].values())
    assert total == pytest.approx(100, abs=0.5)


def test_home_page_shows_the_report(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"accounts for" in r.data
    assert b"/charts/asset_class" in r.data


@pytest.mark.parametrize("name", ["asset_class", "weekly"])
def test_charts_are_png_images(client, name):
    r = client.get(f"/charts/{name}")
    assert r.status_code == 200
    assert r.mimetype == "image/png"


@pytest.mark.parametrize(
    "name", ["report.py", "..%2Freport.py", "trades.csv"])
def test_other_files_are_not_served(client, name):
    assert client.get(f"/charts/{name}").status_code == 404


def test_report_is_read_only(client):
    assert client.post("/api/insights").status_code == 405
