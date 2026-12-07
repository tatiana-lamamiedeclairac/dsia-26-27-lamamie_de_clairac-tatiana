
import os

import httpx
import streamlit as st


# Dirección de nuestra API FastAPI
API_URL = os.getenv(
    "CITYBREAK_API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")


# Preguntas y opciones originales de Stravl
PREGUNTAS = {
    "form_a": {
        "0": "0-19 años",
        "1": "20-39 años",
        "2": "40-59 años",
        "3": "60 años o más",
    },
    "form_b": {
        "0": "0-49 $",
        "1": "50-99 $",
        "2": "100-249 $",
        "3": "300 $ o más",
    },
    "form_c": {
        "0": "Invierno",
        "1": "Primavera",
        "2": "Verano",
        "3": "Otoño",
    },
    "form_f": {
        "0": "Playa",
        "1": "Aventura",
        "2": "Naturaleza",
        "3": "Cultura",
        "4": "Vida nocturna",
        "5": "Historia",
        "6": "Compras",
        "7": "Gastronomía",
    },
    "form_g": {
        "0": "Urbano",
        "1": "Rural",
        "2": "Mar",
        "3": "Montaña",
        "4": "Lago",
        "5": "Desierto",
        "6": "Llanuras",
        "7": "Selva",
    },
    "form_h": {
        "0": "Relajado",
        "1": "Equilibrado",
        "2": "Activo",
    },
    "form_i": {
        "0": "La seguridad es fundamental",
        "1": "Equilibrado",
        "2": "Flexible, abierto a todo",
    },
    "form_j": {
        "0": "Destinos poco turísticos",
        "1": "Destinos clásicos",
        "2": "Destinos populares y de moda",
    },
    "form_r": {
        "0": "Cualquier lugar",
        "1": "Regiones específicas",
    },
    "form_rr": {
        "e": "Europa",
        "n": "América del Norte",
        "c": "Caribe",
        "a": "Asia",
        "s": "América del Sur",
        "m": "Oriente Medio",
        "f": "África",
        "o": "Oceanía",
    },
}


def seleccion_unica(pregunta, columna):
    opciones = PREGUNTAS[columna]

    respuesta = st.selectbox(
        pregunta,
        options=list(opciones.keys()),
        format_func=lambda codigo: opciones[codigo],
    )

    return [respuesta]


def seleccion_multiple(pregunta, columna):
    opciones = PREGUNTAS[columna]

    return st.multiselect(
        pregunta,
        options=list(opciones.keys()),
        format_func=lambda codigo: opciones[codigo],
    )


# Configuración de la página
st.set_page_config(
    page_title="CityBreak App",
    page_icon="🌍",
    layout="centered",
)

st.title("🌍 CityBreak App")

st.write(
    "Descubre destinos turísticos adaptados "
    "a tus preferencias de viaje."
)

st.divider()

st.subheader("Cuéntanos cómo te gusta viajar")


# Cuestionario
with st.form("formulario_preferencias"):

    form_a = seleccion_multiple(
        "¿Qué edades tienen las personas que viajan?",
        "form_a",
    )

    form_b = seleccion_unica(
        "¿Cuál es tu presupuesto por persona y noche?",
        "form_b",
    )

    form_c = seleccion_unica(
        "¿En qué estación quieres viajar?",
        "form_c",
    )

    form_f = seleccion_multiple(
        "¿Qué actividades te interesan?",
        "form_f",
    )

    form_g = seleccion_multiple(
        "¿Qué tipo de paisaje prefieres?",
        "form_g",
    )

    form_h = seleccion_unica(
        "¿Qué nivel de actividad prefieres?",
        "form_h",
    )

    form_i = seleccion_unica(
        "¿Qué importancia tiene la seguridad?",
        "form_i",
    )

    form_j = seleccion_unica(
        "¿Qué tipo de destino prefieres?",
        "form_j",
    )

    form_r = seleccion_unica(
        "¿Dónde te gustaría viajar?",
        "form_r",
    )

    form_rr = seleccion_multiple(
        "Si has elegido regiones específicas, "
        "¿cuáles te interesan?",
        "form_rr",
    )

    enviar = st.form_submit_button(
        "Buscar destinos",
        type="primary",
        use_container_width=True,
    )


# Ejecutar cuando el usuario envía el formulario
if enviar:

    if not form_a:
        st.warning("Selecciona al menos un rango de edad.")
        st.stop()

    if form_r == ["1"] and not form_rr:
        st.warning("Selecciona al menos una región.")
        st.stop()

    # Las regiones solo se envían si se han elegido
    if form_r == ["0"]:
        form_rr = []

    # Preparar las preferencias para FastAPI
    preferences = {
        "form_a": form_a,
        "form_b": form_b,
        "form_c": form_c,
        "form_f": form_f,
        "form_g": form_g,
        "form_h": form_h,
        "form_i": form_i,
        "form_j": form_j,
        "form_r": form_r,
        "form_rr": form_rr,
    }

    payload = {
        "preferences": preferences,
        "top_k": 5,
    }

    # Solicitar recomendaciones al backend
    try:
        with st.spinner("Buscando los mejores destinos..."):

            response = httpx.post(
                f"{API_URL}/recommend",
                json=payload,
                timeout=60.0,
            )

            response.raise_for_status()
            resultados = response.json()

    except httpx.HTTPStatusError as e:
        st.error(
            f"Error del backend: {e.response.text}"
        )
        st.stop()

    except httpx.RequestError:
        st.error(
            "No se puede conectar con FastAPI. "
            "Comprueba que el servidor esté encendido."
        )
        st.stop()

    # Mostrar las recomendaciones
    recomendaciones = resultados.get(
        "recommendations", []
    )

    if not recomendaciones:
        st.warning("No se encontraron destinos.")
    else:
        st.divider()
        st.subheader("Tus 5 destinos recomendados")

        for posicion, destino in enumerate(
            recomendaciones, start=1
        ):

            ciudad = destino["destination"]
            pais = destino["country"]
            probabilidad = float(
                destino["probability"]
            )

            with st.container(border=True):

                st.subheader(
                    f"{posicion}. {ciudad}, {pais}"
                )

                st.write(
                    f"Probabilidad estimada de que "
                    f"te guste: **{probabilidad:.1%}**"
                )

                st.progress(
                    min(max(probabilidad, 0.0), 1.0)
                )

        st.caption(
            "Las probabilidades son estimaciones "
            "del modelo de Machine Learning."
        )
