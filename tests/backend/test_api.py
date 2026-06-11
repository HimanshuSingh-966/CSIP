def test_health(client):
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_predict_crop(client, sample_soil):
    r = client.post("/api/v1/predict-crop", json=sample_soil)
    assert r.status_code == 200
    data = r.json()
    assert len(data["predictions"]) == 3
    assert sum(p["confidence"] for p in data["predictions"]) <= 1.01
    assert data["explanation"]


def test_recommend_fertilizer(client, sample_soil):
    r = client.post("/api/v1/recommend-fertilizer", json=sample_soil)
    assert r.status_code == 200
    assert len(r.json()["recommendations"]) >= 1


def test_soil_health(client, sample_soil):
    r = client.post("/api/v1/soil-health", json=sample_soil)
    assert r.status_code == 200
    assert 0 <= r.json()["score"] <= 100


def test_crop_rotation(client, sample_soil):
    r = client.post("/api/v1/crop-rotation", json={**sample_soil, "last_crop": "rice"})
    assert r.status_code == 200
    assert len(r.json()["suggestions"]) >= 1


def test_analyze(client, sample_soil):
    r = client.post("/api/v1/analyze", json=sample_soil)
    assert r.status_code == 200
    data = r.json()
    assert data["crop_prediction"]["predictions"]
    assert data["fertilizer"]["recommendations"]
    assert data["soil_health"]["score"] is not None


def test_validation_error(client):
    r = client.post("/api/v1/predict-crop", json={"nitrogen": -1})
    assert r.status_code == 422


def test_report_generate(client, sample_soil):
    r = client.post("/api/v1/reports/generate", json=sample_soil)
    assert r.status_code == 200
    assert r.headers["content-type"] == "application/pdf"
    assert len(r.content) > 500
