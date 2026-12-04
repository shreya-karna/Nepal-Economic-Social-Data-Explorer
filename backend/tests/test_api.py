from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_list():
    response = client.get("/api/indicators")
    assert response.status_code == 200
    assert len(response.json()["indicators"]) >= 5


def test_indicator_ok():
    response = client.get("/api/indicators/cpi?start_year=2021&end_year=2023")
    payload = response.json()
    assert response.status_code == 200
    assert payload["unit"] == "%"
    assert len(payload["observations"]) == 3


def test_unknown_404():
    assert client.get("/api/indicators/nope").status_code == 404


def test_bad_range_400():
    assert client.get("/api/indicators/cpi?start_year=2025&end_year=2020").status_code == 400


def test_compare_limits():
    assert client.get("/api/compare?ids=cpi,rem").status_code == 200
    assert client.get("/api/compare?ids=cpi,rem,gdp,res,pop").status_code == 400


def test_duplicate_indicator_ids_rejected():
    assert client.get("/api/compare?ids=cpi,cpi").status_code == 400


def test_csv():
    response = client.get("/api/export.csv?ids=cpi&start_year=2024")
    assert response.status_code == 200
    assert response.text.splitlines()[0].startswith("indicator,unit")


def test_empty_csv_selection_rejected():
    assert client.get("/api/export.csv?ids=%20").status_code == 400


def test_csv_selection_limit():
    assert client.get("/api/export.csv?ids=cpi,rem,gdp,res,pop").status_code == 400
