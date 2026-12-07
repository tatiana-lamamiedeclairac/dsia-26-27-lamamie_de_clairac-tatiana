
import html
import os

import httpx
import pandas as pd
import streamlit as st


API_URL = os.getenv(
    "CITYBREAK_API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

st.set_page_config(
    page_title="CityBreak | Tu próxima aventura",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Outfit:wght@400;500;600;700;800&display=swap');

.stApp {
    background-color: #F7F9FC;
    color: #172C42;
    font-family: 'DM Sans', sans-serif;
}

.stApp h1, .stApp h2, .stApp h3 {
    font-family: 'Outfit', sans-serif;
}

.block-container {
    max-width: 1180px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

/* Barra lateral */
[data-testid="stSidebar"] {
    background-color: white;
    border-right: 1px solid #E5EBF1;
}

/* Portada */
.hero {
    background: linear-gradient(120deg, #102D4C, #15516A, #0E928D);
    padding: 3.5rem;
    border-radius: 25px;
    margin-bottom: 2rem;
    box-shadow: 0 15px 35px rgba(13,57,79,0.12);
}

.hero-label {
    color: #A8E8DF;
    font-size: 0.8rem;
    letter-spacing: 3px;
    font-weight: 700;
}

.hero h1 {
    color: white !important;
    font-size: 3.6rem;
    font-weight: 800;
    line-height: 1.1;
    margin: 1rem 0;
}

.hero p {
    color: #E1F2F4;
    font-size: 1.1rem;
    max-width: 650px;
    line-height: 1.7;
}

.hero-tags {
    margin-top: 1.7rem;
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
}

.hero-tags span {
    background: rgba(255,255,255,0.12);
    border: 1px solid rgba(255,255,255,0.25);
    color: white;
    padding: 8px 14px;
    border-radius: 30px;
    font-size: 0.85rem;
}

/* Títulos de secciones */
.section-label {
    color: #0E8F88;
    font-size: 0.8rem;
    font-weight: 800;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.section-title {
    color: #162C46;
    font-size: 1.9rem;
    font-weight: 800;
    margin: 8px 0;
}

.section-description {
    color: #6A7B8E;
    margin-bottom: 1.5rem;
}

/* Formulario */
[data-testid="stForm"] {
    background: white;
    border: 1px solid #E4EBF1;
    border-radius: 20px;
    padding: 1.5rem;
    box-shadow: 0 8px 25px rgba(26,52,80,0.04);
}

[data-testid="stForm"] h3 {
    color: #18324B;
}

[data-baseweb="select"] > div {
    border-radius: 10px;
}

/* Botón principal */
[data-testid="stFormSubmitButton"] button {
    background: linear-gradient(90deg, #0F8A88, #15A49A);
    color: white;
    border: none;
    border-radius: 12px;
    min-height: 3.2rem;
    font-weight: 700;
    font-size: 1rem;
}

[data-testid="stFormSubmitButton"] button:hover {
    background: #0A7371;
    color: white;
}

/* Tarjeta del destino número 1 */
.top-destination {
    background: linear-gradient(135deg, #102D4C, #13566D);
    padding: 2.2rem;
    border-radius: 22px;
    color: white;
    margin-bottom: 1.2rem;
    box-shadow: 0 12px 30px rgba(10,55,80,0.12);
}

.top-destination h2 {
    color: white !important;
    font-size: 2.2rem;
    margin: 0.8rem 0;
}

.top-label {
    background: #D6FAF0;
    color: #0B756D;
    padding: 6px 12px;
    border-radius: 25px;
    font-size: 0.75rem;
    font-weight: 800;
}

.top-country {
    color: #B8DEE5;
    font-size: 1rem;
}

.top-score {
    color: white;
    font-size: 2.2rem;
    font-weight: 800;
    margin-top: 1.5rem;
}

/* Otras tarjetas */
.destination-card {
    background: white;
    border: 1px solid #E5EBF1;
    border-radius: 18px;
    padding: 1.7rem;
    margin-bottom: 1rem;
    min-height: 200px;
    box-shadow: 0 7px 20px rgba(24,56,82,0.04);
}

.destination-card h3 {
    color: #17324A;
    font-size: 1.5rem;
    margin: 0.7rem 0;
    overflow-wrap: anywhere;
}

.destination-rank {
    color: #0E8F88;
    font-weight: 800;
    font-size: 0.8rem;
    letter-spacing: 1px;
}

.destination-country {
    color: #7A889B;
    font-size: 0.9rem;
}

.destination-score {
    color: #124D60;
    font-size: 1.7rem;
    font-weight: 800;
    margin-top: 1rem;
}

/* Barras de probabilidades */
.progress-track {
    background: #EAF1F4;
    height: 8px;
    border-radius: 20px;
    margin-top: 1rem;
    overflow: hidden;
}

.progress-fill {
    background: linear-gradient(90deg, #0C8F86, #46CEC0);
    height: 100%;
    border-radius: 20px;
}

/* Información */
.info-box {
    background: #EBF5F7;
    color: #456273;
    padding: 1rem;
    border-radius: 12px;
    margin-top: 1rem;
    font-size: 0.9rem;
}

@media (max-width: 700px) {
    .hero {
        padding: 2rem;
    }

    .hero h1 {
        font-size: 2.3rem;
    }
}
</style>
""", unsafe_allow_html=True)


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
        key=f"pregunta_{columna}",
    )

    return [respuesta]


def seleccion_multiple(pregunta, columna):
    opciones = PREGUNTAS[columna]

    return st.multiselect(
        pregunta,
        options=list(opciones.keys()),
        format_func=lambda codigo: opciones[codigo],
        placeholder="Selecciona una o varias opciones",
        key=f"pregunta_{columna}",
    )


def consultar_api(preferences):
    response = httpx.post(
        f"{API_URL}/recommend",
        json={
            "preferences": preferences,
            "top_k": 5,
        },
        timeout=90.0,
    )

    response.raise_for_status()

    datos = response.json()
    recomendaciones = datos.get("recommendations")

    if not isinstance(recomendaciones, list):
        raise ValueError(
            "El backend no devolvió recomendaciones válidas."
        )

    return recomendaciones


def obtener_probabilidad(destino):
    try:
        probabilidad = float(destino["probability"])
        if 0 <= probabilidad <= 1:
            return probabilidad
    except (ValueError, TypeError, KeyError):
        pass

    return None


def mostrar_tarjeta(destino, posicion, principal=False):
    pais_original = str(destino.get("country") or "País desconocido")
    nombre = str(destino.get("destination") or "Destino desconocido")
    ciudad = html.escape(nombre.removesuffix(f", {pais_original}"))
    pais = html.escape(pais_original)

    probabilidad = obtener_probabilidad(destino)

    if probabilidad is None:
        porcentaje = 0
        texto_probabilidad = "No disponible"
    else:
        porcentaje = probabilidad * 100
        texto_probabilidad = f"{probabilidad:.1%}"

    barra = (
        '<div class="progress-track">'
        f'<div class="progress-fill" style="width:{porcentaje:.1f}%"></div>'
        '</div>'
    )

    if principal:
        st.markdown(f"""
<div class="top-destination">
    <span class="top-label">✦ TU MEJOR COINCIDENCIA</span>
    <h2>📍 {ciudad}</h2>
    <div class="top-country">{pais}</div>
    <div class="top-score">{texto_probabilidad}</div>
    <div>Probabilidad estimada de que te guste</div>
    {barra}
</div>
""", unsafe_allow_html=True)

    else:
        st.markdown(f"""
<div class="destination-card">
    <div class="destination-rank">
        DESTINO {posicion:02d}
    </div>
    <h3>{ciudad}</h3>
    <div class="destination-country">📍 {pais}</div>
    <div class="destination-score">{texto_probabilidad}</div>
    <div style="font-size:0.8rem;color:#718397">
        Probabilidad estimada
    </div>
    {barra}
</div>
""", unsafe_allow_html=True)


if "resultados" not in st.session_state:
    st.session_state.resultados = None

if "preferencias" not in st.session_state:
    st.session_state.preferencias = None


with st.sidebar:

    st.markdown("## ✈️ CityBreak")

    st.caption("Tu asistente inteligente de viajes")

    st.divider()

    st.markdown("### Tu recorrido")

    st.write("① Cuéntanos cómo te gusta viajar")
    st.write("② Analizamos tus preferencias")
    st.write("③ Descubre tus cinco destinos")

    st.divider()

    st.markdown("### Estado del sistema")

    try:
        respuesta = httpx.get(
            f"{API_URL}/health",
            timeout=2.0,
        )
        respuesta.raise_for_status()

        st.success("API conectada")

    except (httpx.RequestError, httpx.HTTPStatusError):
        st.warning("API desconectada")
        st.caption("El servicio puede estar iniciándose. Inténtalo en un momento.")

    st.divider()

    st.info(
        "CityBreak utiliza un modelo de Machine Learning "
        "entrenado con valoraciones históricas de destinos."
    )

    st.caption("Proyecto III · CityBreak App")


st.markdown("""
<div class="hero">
    <div class="hero-label">
        CITYBREAK · TRAVEL SMARTER
    </div>
    <h1>
        Tu próxima aventura<br>
        empieza aquí.
    </h1>
    <p>
        ¿No sabes dónde viajar?
        Cuéntanos qué te gusta y nuestro sistema inteligente
        encontrará los cinco destinos que mejor podrían
        encajar con tus preferencias.
    </p>
    <div class="hero-tags">
        <span>✈ Escapadas a tu medida</span>
        <span>🌍 Destinos internacionales</span>
        <span>✨ Recomendaciones con ML</span>
    </div>
</div>
""", unsafe_allow_html=True)


st.markdown(
    '<div class="section-label">01 / TU PERFIL VIAJERO</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="section-title">Diseña tu escapada ideal</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="section-description">'
    'Responde a unas preguntas rápidas y descubre '
    'qué ciudades pueden gustarte más.'
    '</div>',
    unsafe_allow_html=True,
)


with st.form("formulario_citybreak"):

    st.markdown("### 👥 Sobre tu viaje")

    col1, col2 = st.columns(2, gap="large")

    with col1:
        form_a = seleccion_multiple(
            "Edades de las personas que viajan",
            "form_a",
        )

        form_b = seleccion_unica(
            "Presupuesto por persona y noche",
            "form_b",
        )

    with col2:
        form_c = seleccion_unica(
            "¿En qué estación quieres viajar?",
            "form_c",
        )

        form_h = seleccion_unica(
            "¿Qué ritmo de viaje prefieres?",
            "form_h",
        )

    st.divider()

    st.markdown("### 🧭 Tus gustos y actividades")

    col1, col2 = st.columns(2, gap="large")

    with col1:
        form_f = seleccion_multiple(
            "¿Qué actividades te interesan?",
            "form_f",
        )

    with col2:
        form_g = seleccion_multiple(
            "¿Qué paisajes prefieres?",
            "form_g",
        )

    st.divider()

    st.markdown("### 💙 Tu estilo de viajero")

    col1, col2 = st.columns(2, gap="large")

    with col1:
        form_i = seleccion_unica(
            "¿Qué importancia tiene la seguridad?",
            "form_i",
        )

        form_j = seleccion_unica(
            "¿Qué tipo de destinos prefieres?",
            "form_j",
        )

    with col2:
        form_r = seleccion_unica(
            "¿Dónde te gustaría viajar?",
            "form_r",
        )

        form_rr = seleccion_multiple(
            "Regiones que te interesan",
            "form_rr",
        )

    st.write("")

    enviar = st.form_submit_button(
        "✈ Descubrir mis destinos",
        type="primary",
        use_container_width=True,
    )


if enviar:
    if not form_a:
        st.warning(
            "Selecciona al menos un rango de edad."
        )

    elif form_r == ["1"] and not form_rr:
        st.warning(
            "Selecciona al menos una región."
        )

    else:

        if form_r == ["0"]:
            form_rr = []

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

        try:

            with st.spinner(
                "Estamos buscando tus destinos ideales..."
            ):
                recomendaciones = consultar_api(preferences)

            st.session_state.resultados = recomendaciones
            st.session_state.preferencias = preferences
            st.session_state["explicacion_ia"] = None

        except httpx.HTTPStatusError as error:

            codigo = error.response.status_code

            if codigo == 503:
                st.error(
                    "FastAPI no puede cargar los datos o el modelo. "
                    "Inténtalo de nuevo más tarde."
                )

            elif codigo == 422:
                st.error(
                    "El backend ha rechazado las preferencias."
                )
                with st.expander("Detalle técnico"):
                    st.code(error.response.text)

            else:
                st.error(
                    f"Error del backend: HTTP {codigo}"
                )

        except httpx.RequestError:

            st.error(
                "No se puede conectar con FastAPI. "
                "Comprueba que el servidor esté encendido."
            )

        except (ValueError, TypeError) as error:

            st.error(
                f"No se pudieron interpretar los resultados: {error}"
            )


resultados = st.session_state.resultados

if resultados is not None:

    st.write("")

    st.markdown(
        '<div class="section-label">02 / TUS RECOMENDACIONES</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-title">Destinos pensados para ti</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-description">'
        'Estos son los destinos ordenados según '
        'la probabilidad estimada por nuestro modelo.'
        '</div>',
        unsafe_allow_html=True,
    )

    if not resultados:

        st.info(
            "No se encontraron destinos para esta selección."
        )

    else:

        mostrar_tarjeta(
            resultados[0],
            posicion=1,
            principal=True,
        )

        restantes = resultados[1:]

        for indice in range(0, len(restantes), 2):

            columnas = st.columns(2, gap="large")

            for desplazamiento, columna in enumerate(columnas):

                posicion_lista = indice + desplazamiento

                if posicion_lista < len(restantes):

                    with columna:
                        mostrar_tarjeta(
                            restantes[posicion_lista],
                            posicion=posicion_lista + 2,
                        )

        filas_csv = []

        for posicion, destino in enumerate(
            resultados, start=1
        ):

            filas_csv.append({
                "posicion": posicion,
                "ciudad": destino.get("destination", ""),
                "pais": destino.get("country", ""),
                "probabilidad": destino.get("probability", ""),
            })

        csv = pd.DataFrame(filas_csv).to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            "⬇ Descargar recomendaciones en CSV",
            data=csv,
            file_name="citybreak_recomendaciones.csv",
            mime="text/csv",
        )

        st.markdown("""
<div class="info-box">
    ℹ Las probabilidades son estimaciones del modelo
    de Machine Learning. No garantizan que un destino
    vaya a gustarte.
</div>
""", unsafe_allow_html=True)


st.divider()

st.caption(
    "CityBreak App · Proyecto III · "
    "Recomendaciones personalizadas con Machine Learning"
)


if resultados:

    st.divider()
    st.subheader("✨ Tu asistente de viaje")

    st.write(
        "¿Quieres saber más sobre los destinos recomendados? "
        "Nuestro asistente de IA puede elaborar una "
        "explicación de los resultados."
    )

    proveedor = st.selectbox(
        "Selecciona el proveedor de inteligencia artificial",
        options=["mock", "nvidia"],
        format_func=lambda opcion: {
            "mock": "Modo demostración (sin API externa)",
            "nvidia": "NVIDIA (IA generativa real)"
        }[opcion],
        key="proveedor_ia"
    )

    if st.button(
        "✨ Generar explicación",
        type="primary",
        use_container_width=True
    ):

        st.session_state["explicacion_ia"] = None
        preferencias_ia = [
            PREGUNTAS[columna][opcion]
            for columna in ("form_c", "form_f", "form_g")
            for opcion in st.session_state.preferencias[columna]
        ]

        try:
            with st.spinner("Generando explicación..."):

                respuesta = httpx.post(
                    f"{API_URL}/explain",
                    json={
                        "destinations": [
                            destino["destination"] for destino in resultados
                        ],
                        "provider": proveedor,
                        "preferences": preferencias_ia,
                    },
                    timeout=130.0
                )

                respuesta.raise_for_status()

                datos_ia = respuesta.json()

                st.session_state["explicacion_ia"] = (
                    datos_ia["explanation"]
                )

        except httpx.HTTPStatusError as e:
            mensaje = f"El servicio devolvió HTTP {e.response.status_code}."
            if e.response.headers.get("content-type", "").startswith("application/json"):
                mensaje = e.response.json().get("detail", mensaje)
            st.error(f"No se pudo generar la explicación. {mensaje}")

        except httpx.RequestError:
            st.error(
                "No se pudo conectar con el servicio de IA."
            )

    if st.session_state.get("explicacion_ia"):

        st.success("Explicación generada correctamente")

        st.markdown(
            st.session_state["explicacion_ia"]
        )
