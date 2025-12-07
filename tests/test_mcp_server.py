import pytest
from fastapi.testclient import TestClient
from mcp_server import server

client = TestClient(server.app)
API_TOKEN = "changeme"

def test_identify_person_mock(monkeypatch):
    # Mock de call_pp2
    async def mock_call_pp2(_):
        return {"ok": True, "score": 0.85, "is_me": True}

    monkeypatch.setattr("orchestrator.pp2_client.call_pp2", mock_call_pp2)

    with open("tests/test_image.jpg", "rb") as f:
        response = client.post(
            "/tools/identify_person",
            headers={"x-api-token": API_TOKEN},
            files={"image": ("test.jpg", f, "image/jpeg")}
        )
    assert response.status_code == 200
    assert response.json()["pp2"]["decision"] == "identified"

def test_ask_normativa_mock(monkeypatch):
    async def mock_pp1_ask_normativa(question):
        return {"answer": f"Respuesta simulada para: {question}"}

    monkeypatch.setattr("orchestrator.pp1_client.pp1_ask_normativa", mock_pp1_ask_normativa)

    response = client.post(
        "/tools/ask_normativa",
        headers={"x-api-token": API_TOKEN},
        data={"question": "Test pregunta"}
    )
    assert response.status_code == 200
    assert "simulada" in response.json()["pp1_answer"]
