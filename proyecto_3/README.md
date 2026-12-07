# CityBreak App · Proyecto III

CityBreak App propone cinco destinos turísticos a partir de las preferencias del viajero. El cuestionario y los resultados se muestran en Streamlit. FastAPI recibe las peticiones HTTP, ejecuta la inferencia con scikit-learn y permite solicitar una explicación aparte.

## Datos y modelo

Se utiliza una muestra de [Stravl Travel Preference Dataset](https://github.com/Stravl/Stravl-Data). El CSV de esta entrega, `data/stravl_citybreak_subset.csv`, contiene 12.005 valoraciones válidas. La validación comprueba los identificadores, los datos del destino y la coherencia entre `swipe` y la etiqueta binaria `liked`. Las listas de respuestas se convierten en indicadores multi-hot, con un indicador adicional cuando falta una respuesta.

El entrenamiento separa los conjuntos de entrenamiento, validación y prueba por usuario. El modelo seleccionado por ROC AUC en validación fue `LogisticInteractions`, una regresión logística con interacciones entre preferencias y destinos. En las 1.940 valoraciones del conjunto de prueba obtuvo ROC AUC de 0,619, exactitud de 0,619 y F1 de 0,689. Las métricas completas están en [models/metrics.json](models/metrics.json).

La aplicación reutiliza `models/model.joblib`. FastAPI mantiene en memoria el modelo y los datos validados tras la primera recomendación. Para cada destino del catálogo calcula la probabilidad de la clase positiva con `predict_proba()` y ordena los resultados de mayor a menor. El CSV, el modelo y `uv.lock` ya están versionados. El módulo interno `proyecto_2` conserva la ruta de importación que necesita el modelo serializado.

Para probar por terminal con un perfil del CSV, ejecuta `uv run proyecto-2 recommend --top-k 5 --ai-provider mock`. El comando `uv run proyecto-2 train` permite repetir el entrenamiento y actualizar los artefactos. La ejecución habitual utiliza el modelo existente.

## Ejecución local

Con **uv** instalado, abre una terminal desde la raíz del repositorio y ejecuta:

```bash
cd proyecto_3
uv python install 3.12
uv sync --locked --python 3.12
uv run uvicorn proyecto_2.citybreak_app.api:app --host 127.0.0.1 --port 8000
```

En otra terminal, desde `proyecto_3`:

```bash
uv run streamlit run src/proyecto_2/citybreak_app/dashboard.py
```

Abre [Streamlit en el puerto 8501](http://127.0.0.1:8501) y consulta el contrato interactivo en [FastAPI /docs](http://127.0.0.1:8000/docs).

| Endpoint | Entrada y respuesta |
| --- | --- |
| `GET /health` | Devuelve `{"status":"ok"}` cuando el proceso responde. |
| `POST /recommend` | Recibe `preferences` con las diez claves del cuestionario, cada una con una lista de códigos, y un `top_k` opcional (5 por defecto, de 1 a 10). Devuelve `recommendations` con destino, país y probabilidad de 0 a 1. |
| `POST /explain` | Recibe `destinations`, `provider` (`mock` por defecto o `nvidia`) y una lista opcional de `preferences` en texto. Devuelve `explanation` y el proveedor empleado. |

Streamlit muestra el estado de FastAPI, destaca el primer destino, expresa las probabilidades en porcentaje y permite descargar el ranking en CSV. El ranking se conserva durante las interacciones con la página. El botón de explicación usa la estación, actividades y paisajes seleccionados como contexto para NVIDIA. Las explicaciones se solicitan por separado y el ranking y sus probabilidades siguen disponibles ante errores.

| Variable | Dónde se configura | Uso |
| --- | --- | --- |
| `CITYBREAK_API_URL` | Streamlit | URL base de FastAPI. En local el valor por defecto es `http://127.0.0.1:8000`. |
| `NVIDIA_API_KEY` | FastAPI | Clave opcional de NVIDIA. En local puede configurarse en el entorno o en `proyecto_3/.env`, excluido de Git. En Render se configura como secreto del backend. |
| `PYTHON_VERSION`, `UV_VERSION` | Ambos servicios en Render | Usar `3.12.14` y `0.12.9`, respectivamente. |
| `PORT` | Render | Puerto suministrado a cada servicio. |

El modo `mock` devuelve una respuesta de demostración sin clave ni llamadas externas. En una demo pública puede usarse ese modo sin configurar credenciales. Si se activa NVIDIA, el endpoint público de explicaciones puede generar consumo en la cuenta asociada a la clave.

## Tests e integración continua

Desde `proyecto_3`, ejecuta `uv run pytest -v`. La suite comprueba datos, modelo, ranking, validación y errores de la API. Las pruebas de NVIDIA usan respuestas o fallos simulados. El [workflow de GitHub Actions](../.github/workflows/ci-proyecto3.yml) instala las dependencias con uv en Ubuntu y ejecuta la suite cuando cambian archivos del Proyecto III o el workflow, y admite ejecución manual.

## Despliegue en Render

1. Sube a GitHub la entrega y el workflow. Comprueba en la rama que contiene la entrega que están `proyecto_3/uv.lock`, el CSV y `models/model.joblib`. Revisa la ejecución del workflow en **Actions**.
2. En Render elige **New → Web Service** y conecta el repositorio y la rama. Crea primero el backend y después la interfaz como servicios **Python 3**, con instancia **Free**, **Root Directory** igual a `proyecto_3` y las versiones de Python y uv de la tabla anterior.
3. En ambos servicios usa `uv sync --locked --no-dev` como **Build Command**. Para el backend configura **Health Check Path** con `/health` y usa este **Start Command**:

   ```bash
   uv run --locked --no-dev uvicorn proyecto_2.citybreak_app.api:app --host 0.0.0.0 --port "$PORT"
   ```

4. Abre `/health` en la URL pública que Render asigna al backend. Configura esa URL base HTTPS en `CITYBREAK_API_URL` del frontend. En el frontend usa `/_stcore/health` como **Health Check Path** y este **Start Command**:

   ```bash
   uv run --locked --no-dev streamlit run src/proyecto_2/citybreak_app/dashboard.py --server.address 0.0.0.0 --server.port "$PORT" --server.headless true
   ```

5. Abre la URL pública del frontend, completa el cuestionario, comprueba los cinco resultados, descarga el CSV y genera una explicación con `mock`. Entrega al profesor la URL del frontend. La URL de FastAPI permite comprobar `/health` y consultar `/docs`.

Las instancias Free entran en reposo a los 15 minutos sin tráfico y el siguiente acceso puede tardar alrededor de un minuto. Los dos servicios comparten 750 horas gratuitas mensuales por workspace. El disco es efímero y la comunicación entre estos servicios Free usa las URLs públicas. El CSV y el modelo se incluyen en cada despliegue desde el repositorio. [Servicios web](https://render.com/docs/web-services) · [Plan Free](https://render.com/docs/free) · [Versiones de Python](https://render.com/docs/python-version) · [Versiones de uv](https://render.com/docs/uv-version)

## Limitaciones y uso de IA

Las probabilidades son estimaciones, dependen de la muestra de entrenamiento y se calculan para destinos presentes en el catálogo. Las explicaciones de NVIDIA pueden contener imprecisiones y deben contrastarse antes de tomar decisiones de viaje.

Se utilizaron ChatGPT y Codex como apoyo para revisar el código, desarrollar pruebas y preparar la documentación y la presentación. NVIDIA es un proveedor opcional de explicaciones dentro de la aplicación. La autora revisará esta declaración conforme a la política de la asignatura.
