import logging
from functools import lru_cache
from pickle import UnpicklingError
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .loader import load_citybreaks
from .validator import validate_swipes
from .predict import load_model, recommend_destinations
from .exceptions import DataLoadError
from .genai_client import AIServiceError, generate_explanation


logger = logging.getLogger(__name__)

app = FastAPI(
    title="CityBreak App",
    description="API de recomendación de destinos turísticos",
    version="1.0.0"
)


class RecommendationRequest(BaseModel):
    preferences: dict[str, list[str]]
    top_k: int = Field(default=5, ge=1, le=10)


@lru_cache(maxsize=1)
def get_resources():
    valid, _ = validate_swipes(load_citybreaks())

    if valid.empty:
        raise DataLoadError("No hay registros válidos")

    return load_model(), valid


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/recommend")
def recommend(request: RecommendationRequest):
    try:
        model, destinations = get_resources()
    except (DataLoadError, OSError, EOFError, UnpicklingError, KeyError, ValueError) as e:
        logger.exception("No se pudieron cargar los recursos de recomendación")
        raise HTTPException(
            status_code=503,
            detail="No se pueden cargar los datos o el modelo"
        ) from e

    try:
        recommendations = recommend_destinations(
            model=model,
            preferences=request.preferences,
            destinations=destinations,
            top_k=request.top_k
        )

        return {
            "recommendations": recommendations.to_dict(
                orient="records"
            )
        }

    except ValueError as e:
        raise HTTPException(
            status_code=422,
            detail=str(e)
        ) from e


class ExplanationRequest(BaseModel):
    destinations: list[str] = Field(
        min_length=1,
        max_length=10
    )
    provider: Literal["mock", "nvidia"] = "mock"
    preferences: list[str] = Field(default_factory=list, max_length=17)


@app.post("/explain")
def explain(request: ExplanationRequest):
    """
    Genera una explicación de los destinos recomendados.
    Utiliza el cliente de IA del Proyecto II.
    """
    try:
        explanation = generate_explanation(
            destinations=request.destinations,
            provider=request.provider,
            preferences=request.preferences,
        )

        return {
            "explanation": explanation,
            "provider": request.provider
        }

    except AIServiceError as e:
        raise HTTPException(
            status_code=503,
            detail=str(e)
        ) from e
