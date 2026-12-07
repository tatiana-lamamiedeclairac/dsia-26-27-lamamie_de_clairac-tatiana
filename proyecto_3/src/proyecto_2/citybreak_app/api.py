
from functools import lru_cache

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .loader import load_citybreaks
from .validator import validate_swipes
from .predict import load_model, recommend_destinations
from .exceptions import DataLoadError


# Crear la aplicación FastAPI
app = FastAPI(
    title="CityBreak App",
    description="API de recomendación de destinos turísticos",
    version="1.0.0"
)


# Definir el formato de los datos que recibimos
class RecommendationRequest(BaseModel):
    preferences: dict[str, list[str]]
    top_k: int = Field(default=5, ge=1, le=10)


# Cargar el modelo y los datos una sola vez
@lru_cache(maxsize=1)
def get_resources():

    # Cargar el dataset
    df = load_citybreaks()

    # Separar registros válidos e inválidos
    valid, invalid = validate_swipes(df)

    if valid.empty:
        raise DataLoadError("No hay registros válidos")

    # Cargar el modelo entrenado
    model = load_model()

    return model, valid


# Endpoint para comprobar que la API funciona
@app.get("/health")
def health():
    return {"status": "ok"}


# Endpoint para generar recomendaciones
@app.post("/recommend")
def recommend(request: RecommendationRequest):

    try:
        # Recuperar modelo y datos
        model, destinations = get_resources()

        # Generar recomendaciones con el modelo
        recommendations = recommend_destinations(
            model=model,
            preferences=request.preferences,
            destinations=destinations,
            top_k=request.top_k
        )

        # Devolver el resultado en formato JSON
        return {
            "recommendations": recommendations.to_dict(
                orient="records"
            )
        }

    except (DataLoadError, FileNotFoundError) as e:
        raise HTTPException(
            status_code=503,
            detail="No se pueden cargar los datos o el modelo"
        ) from e

    except ValueError as e:
        raise HTTPException(
            status_code=422,
            detail=str(e)
        ) from e
