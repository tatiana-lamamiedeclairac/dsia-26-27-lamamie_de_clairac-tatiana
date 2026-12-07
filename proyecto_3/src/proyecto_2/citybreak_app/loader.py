from pathlib import Path
import pandas as pd

from .exceptions import DataLoadError


# Localizar la carpeta del Proyecto III
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Ruta del dataset dentro del Proyecto III
DATA_PATH = PROJECT_ROOT / "data" / "stravl_citybreak_subset.csv"


def load_citybreaks(path: str | Path = DATA_PATH) -> pd.DataFrame:
    """
    Carga el CSV de destinos turísticos y devuelve un DataFrame.
    """

    try:
        df = pd.read_csv(path)

    except FileNotFoundError as e:
        raise DataLoadError(
            f"No se ha encontrado el archivo: {path}"
        ) from e

    except pd.errors.EmptyDataError as e:
        raise DataLoadError(
            f"El archivo está vacío: {path}"
        ) from e

    except pd.errors.ParserError as e:
        raise DataLoadError(
            f"El archivo CSV no tiene un formato válido: {path}"
        ) from e

    return df