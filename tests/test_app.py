import pytest

import app as application


@pytest.fixture
def client():

    application.app.config["TESTING"] = True

    with application.app.test_client() as client:
        yield client


# ==================================
# HOMEPAGE TEST
# ==================================

def test_homepage(client):

    response = client.get("/")

    assert response.status_code == 200


# ==================================
# EMPTY URL TEST
# ==================================

def test_empty_url(client):

    response = client.post(
        "/analyze",
        json={"url": ""}
    )

    assert response.status_code == 400


# ==================================
# INVALID URL TEST
# ==================================

@pytest.mark.parametrize("url", [
    "hello world",
    "javascript:alert(1)",
    "ftp://example.com"
])

def test_invalid_urls(client, url):

    response = client.post(
        "/analyze",
        json={"url": url}
    )

    assert response.status_code == 400


# ==================================
# HISTORY API TEST
# ==================================

def test_history_api(client, monkeypatch):

    monkeypatch.setattr(
        application,
        "get_history",
        lambda search="", risk="": []
    )

    response = client.get("/api/history")

    assert response.status_code == 200
    assert response.json["success"] is True
    assert response.json["history"] == []


# ==================================
# STATISTICS API TEST
# ==================================

def test_stats_api(client, monkeypatch):

    expected = {
        "total_scans": 10,
        "phishing_count": 4,
        "legitimate_count": 6,
        "high_risk_count": 3
    }

    monkeypatch.setattr(
        application,
        "get_stats",
        lambda: expected
    )

    response = client.get("/api/stats")

    assert response.status_code == 200
    assert response.json["stats"] == expected


# ==================================
# CLEAR HISTORY API TEST
# ==================================

def test_clear_history(client, monkeypatch):

    called = []

    monkeypatch.setattr(
        application,
        "clear_history",
        lambda: called.append(True)
    )

    response = client.post("/api/history/clear")

    assert response.status_code == 200
    assert response.json["success"] is True
    assert called == [True]