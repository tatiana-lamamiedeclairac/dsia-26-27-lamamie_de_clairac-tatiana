
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from proyecto_2.citybreak_app import api
from proyecto_2.citybreak_app.exceptions import DataLoadError
from proyecto_2.citybreak_app.preprocessing import FORM_COLUMNS, FORM_OPTIONS
from proyecto_2.citybreak_app.genai_client import AIServiceError


client = TestClient(api.app)


def test_health():
    respuesta = client.get("/health")

    assert respuesta.status_code == 200
    assert respuesta.json() == {"status": "ok"}


def test_explain_mock():
    respuesta = client.post(
        "/explain",
        json={
            "destinations": ["Roma", "Lisboa"],
            "provider": "mock"
        }
    )

    assert respuesta.status_code == 200
    assert "[MOCK]" in respuesta.json()["explanation"]


def test_explain_invalid_provider():
    respuesta = client.post(
        "/explain",
        json={
            "destinations": ["Roma"],
            "provider": "incorrecto"
        }
    )

    assert respuesta.status_code == 422


def test_explain_nvidia_error(monkeypatch):

    def simular_error(*args, **kwargs):
        raise AIServiceError("Error de NVIDIA")

    monkeypatch.setattr(
        api,
        "generate_explanation",
        simular_error
    )

    respuesta = client.post(
        "/explain",
        json={
            "destinations": ["Roma"],
            "provider": "nvidia"
        }
    )

    assert respuesta.status_code == 503


def test_recommend(monkeypatch):
    def recursos_simulados():
        return object(), pd.DataFrame()

    def recomendaciones_simuladas(
        model, preferences, destinations, top_k
    ):
        return pd.DataFrame({
            "destination": ["Roma", "Lisboa"],
            "country": ["Italy", "Portugal"],
            "probability": [0.85, 0.72]
        })

    monkeypatch.setattr(
        api,
        "get_resources",
        recursos_simulados
    )

    monkeypatch.setattr(
        api,
        "recommend_destinations",
        recomendaciones_simuladas
    )

    respuesta = client.post(
        "/recommend",
        json={
            "preferences": {
                columna: [] for columna in FORM_COLUMNS
            },
            "top_k": 5
        }
    )

    assert respuesta.status_code == 200

    datos = respuesta.json()["recommendations"]

    assert len(datos) == 2
    assert datos[0]["destination"] == "Roma"
    assert datos[0]["probability"] == 0.85


def test_recommend_invalid_top_k():
    respuesta = client.post(
        "/recommend",
        json={
            "preferences": {
                columna: [] for columna in FORM_COLUMNS
            },
            "top_k": 0
        }
    )

    assert respuesta.status_code == 422


def test_recommend_with_repository_artifacts():
    model, valid = api.get_resources()
    assert len(valid) == 12_005
    assert valid[["destination", "swipe", "liked"]].notna().all().all()
    cached_model, cached_destinations = api.get_resources()
    assert cached_model is model
    assert cached_destinations is valid

    preferences = {col: options[:1] for col, options in FORM_OPTIONS.items()}
    preferences["form_rr"] = []
    respuesta = client.post("/recommend", json={"preferences": preferences})

    assert respuesta.status_code == 200
    ranking = respuesta.json()["recommendations"]
    assert len(ranking) == 5
    assert len({(row["destination"], row["country"]) for row in ranking}) == 5
    assert all(row["destination"] and row["country"] for row in ranking)
    probabilities = [row["probability"] for row in ranking]
    assert all(0 <= probability <= 1 for probability in probabilities)
    assert probabilities == sorted(probabilities, reverse=True)


@pytest.mark.parametrize("error", [DataLoadError("CSV inválido"), EOFError()])
def test_recommend_unavailable_resources(monkeypatch, error):
    def unavailable():
        raise error

    monkeypatch.setattr(api, "get_resources", unavailable)
    respuesta = client.post(
        "/recommend", json={"preferences": {col: [] for col in FORM_COLUMNS}}
    )

    assert respuesta.status_code == 503
    assert respuesta.json() == {"detail": "No se pueden cargar los datos o el modelo"}


def test_recommend_rejects_unknown_option():
    preferences = {col: [] for col in FORM_COLUMNS}
    preferences["form_c"] = ["desconocida"]
    respuesta = client.post("/recommend", json={"preferences": preferences})

    assert respuesta.status_code == 422
    assert "Opciones desconocidas en form_c" in respuesta.json()["detail"]
