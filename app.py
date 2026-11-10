"""
Cuestionario interactivo · Design Onboarding (demo)
Para cambiar las preguntas, edita solo preguntas.json.
"""
import json
import random
from pathlib import Path

import streamlit as st
import estilo_npna as npna

# ---------------------------------------------------------------------------
# Configuración y datos
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Design Onboarding · Cuestionario", page_icon="📝", layout="centered")
npna.aplicar_estilo()

DATOS = json.loads((Path(__file__).parent / "preguntas.json").read_text(encoding="utf-8"))
PREGUNTAS = DATOS["preguntas"]
BLOQUES = DATOS["bloques"]
MINIMA = DATOS.get("calificacion_minima", 80)
LETRAS = "abcdefgh"
N = len(PREGUNTAS)


def reiniciar() -> None:
    """Deja la app lista para un intento nuevo (con opciones barajadas)."""
    st.session_state.etapa = "inicio"
    st.session_state.idx = 0
    st.session_state.respuestas = [None] * N      # índice original elegido por pregunta
    st.session_state.respondida = False
    st.session_state.orden = [random.sample(range(len(p["opciones"])), len(p["opciones"])) for p in PREGUNTAS]


if "etapa" not in st.session_state:
    reiniciar()
    st.session_state.nombre = ""

ss = st.session_state


def texto_opcion(i_preg: int, i_opcion: int) -> str:
    """Opción con su letra según el orden barajado que vio la persona."""
    pos = ss.orden[i_preg].index(i_opcion)
    return f"{LETRAS[pos]}) {PREGUNTAS[i_preg]['opciones'][i_opcion]}"


# ---------------------------------------------------------------------------
# 1. Inicio
# ---------------------------------------------------------------------------
if ss.etapa == "inicio":
    npna.portada(DATOS["titulo"], DATOS["subtitulo"])
    npna.caja("importante", DATOS["aviso"], etiqueta="¡Importante!")
    npna.caja(
        "recomendacion",
        f"{N} preguntas de opción múltiple. Después de cada respuesta verás si acertaste y por qué. "
        f"Para aprobar necesitas {MINIMA}% o más.",
        etiqueta="Cómo funciona",
    )
    ss.nombre = st.text_input("Tu nombre", value=ss.nombre, placeholder="Ej. Ana López")
    if st.button("Comenzar", disabled=not ss.nombre.strip()):
        ss.etapa = "quiz"
        st.rerun()

# ---------------------------------------------------------------------------
# 2. Preguntas
# ---------------------------------------------------------------------------
elif ss.etapa == "quiz":
    i = ss.idx
    p = PREGUNTAS[i]
    npna.encabezado(
        DATOS["titulo"],
        f"Bloque {p['bloque']}: {BLOQUES[p['bloque'] - 1]}",
        pasos=BLOQUES,
        paso_actual=p["bloque"],
    )
    st.progress(i / N, text=f"Pregunta {i + 1} de {N}")

    etiquetas = [texto_opcion(i, o) for o in ss.orden[i]]
    marcada = st.radio(
        f"{i + 1}. {p['pregunta']}",
        options=etiquetas,
        index=None if ss.respuestas[i] is None else ss.orden[i].index(ss.respuestas[i]),
        key=f"radio_{i}",
        disabled=ss.respondida,
    )
    eleccion = None if marcada is None else ss.orden[i][etiquetas.index(marcada)]

    if not ss.respondida:
        if st.button("Responder", disabled=eleccion is None):
            ss.respuestas[i] = eleccion
            ss.respondida = True
            st.rerun()
    else:
        elegida = ss.respuestas[i]
        npna.revision(
            i + 1, p["pregunta"],
            texto_opcion(i, elegida), texto_opcion(i, p["correcta"]),
            p["explicacion"], acerto=elegida == p["correcta"],
        )
        ultima = i == N - 1
        if st.button("Ver resultados" if ultima else "Siguiente"):
            ss.respondida = False
            if ultima:
                ss.etapa = "resultado"
            else:
                ss.idx += 1
            st.rerun()

# ---------------------------------------------------------------------------
# 3. Resultados
# ---------------------------------------------------------------------------
else:
    aciertos = sum(r == p["correcta"] for r, p in zip(ss.respuestas, PREGUNTAS))
    pct = round(aciertos / N * 100)
    aprobo = pct >= MINIMA
    color = npna.color_calificacion(pct)

    npna.encabezado("Resultados", f"{ss.nombre.strip()}, así te fue en el cuestionario")
    npna.kpis(
        [(f"{aciertos}/{N}", "Aciertos"), (f"{pct}%", "Calificación"),
         ("Aprobado" if aprobo else "Por reforzar", f"Mínimo para aprobar: {MINIMA}%")],
        color_valor=color,
    )
    if aprobo:
        npna.banda("¡Bien hecho! Ya dominas lo esencial del diseño de presentaciones.")
    else:
        npna.banda("Repasa el material de los bloques donde fallaste y vuelve a intentarlo.")

    # Aciertos por bloque
    npna.titulo_seccion("Resultado por bloque")
    filas = []
    for b, nombre in enumerate(BLOQUES, start=1):
        idxs = [k for k, p in enumerate(PREGUNTAS) if p["bloque"] == b]
        if idxs:
            ok = sum(ss.respuestas[k] == PREGUNTAS[k]["correcta"] for k in idxs)
            filas.append(f"{npna.numero(b)}<b>{nombre}</b>: {ok} de {len(idxs)}")
    npna.tarjeta("<br>".join(filas), variante="gris")

    with st.expander("Revisa todas tus respuestas"):
        for k, p in enumerate(PREGUNTAS):
            npna.revision(
                k + 1, p["pregunta"],
                texto_opcion(k, ss.respuestas[k]), texto_opcion(k, p["correcta"]),
                p["explicacion"], acerto=ss.respuestas[k] == p["correcta"],
            )

    if st.button("Intentar de nuevo"):
        nombre = ss.nombre
        reiniciar()
        ss.nombre = nombre
        st.rerun()

npna.pie_pagina()
