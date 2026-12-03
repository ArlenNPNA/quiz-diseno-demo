"""
Cuestionario interactivo · Design Onboarding (demo)

- Para cambiar las preguntas, edita solo preguntas.json (es el banco completo).
- En cada intento se eligen al azar "preguntas_por_intento" preguntas del banco
  (al menos una por bloque), se mezcla su orden y también el de sus opciones.
- Los resultados se guardan en Google Sheets (pestaña Resultados) y la calificación
  del onboarding en la pestaña Feedback.
  Las claves van en Streamlit Cloud → Settings → Secrets (ver secrets_ejemplo.toml).
  Si no hay claves configuradas, la app funciona igual y solo avisa que no guardó.
"""
import json
import random
import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st
import estilo_npna as npna

# ---------------------------------------------------------------------------
# Configuración y datos
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Design Onboarding · Cuestionario", page_icon="📝", layout="centered")
npna.aplicar_estilo()
# Ajuste: el texto del botón del formulario se quedaba azul sobre azul
st.markdown(
    "<style>[data-testid='stFormSubmitButton'] button p{color:#FFFFFF !important;}"
    "[data-testid='stFormSubmitButton'] button:hover p{color:#1B2750 !important;}</style>",
    unsafe_allow_html=True,
)

DATOS = json.loads((Path(__file__).parent / "preguntas.json").read_text(encoding="utf-8"))
BANCO = DATOS["preguntas"]                    # banco completo de preguntas
BLOQUES = DATOS["bloques"]
MINIMA = DATOS.get("calificacion_minima", 80)
DOMINIO = DATOS.get("dominio_permitido", "").strip().lower().lstrip("@")  # "" = cualquier correo
LETRAS = "abcdefgh"
N = min(DATOS.get("preguntas_por_intento", 10), len(BANCO))   # preguntas por intento
ZONA = ZoneInfo("America/Mexico_City")
CORREO_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

# Ejercicio final (slide en Google Slides) y su resultado de referencia
EJERCICIO_RESULTADO_URL = ("https://docs.google.com/presentation/d/"
                           "13PuzfGNslpsYCvYKeOQxGoMbtP3HH4qF5IdtslZmtJ0/edit?usp=sharing")
EJERCICIO_RESULTADO_IMG = Path(__file__).parent / "assets" / "ejercicio_resultado.png"
SLIDES_RE = re.compile(r"^https://docs\.google\.com/presentation/d/[\w-]+", re.IGNORECASE)


def correo_valido(c: str) -> bool:
    """Formato correcto y, si hay dominio_permitido, que termine en @ese dominio."""
    c = c.strip().lower()
    if not CORREO_RE.match(c):
        return False
    return not DOMINIO or c.endswith("@" + DOMINIO)


def aviso_correo(c: str) -> str:
    """Mensaje para explicar por qué un correo no se acepta."""
    if not CORREO_RE.match(c.strip()):
        return "Revisa tu correo, parece que le falta algo."
    return f"Solo se aceptan correos que terminen en @{DOMINIO}."


def secreto(seccion: str):
    """Lee una sección de st.secrets sin romper la app si no existe."""
    try:
        return st.secrets[seccion]
    except Exception:
        return None


def elegir_preguntas() -> list[dict]:
    """Elige N preguntas al azar del banco: primero una por bloque (para que el
    resultado por bloque tenga sentido), luego completa al azar y mezcla el orden."""
    por_bloque: dict[int, list[int]] = {}
    for k, p in enumerate(BANCO):
        por_bloque.setdefault(p["bloque"], []).append(k)
    bloques = random.sample(list(por_bloque), min(N, len(por_bloque)))
    elegidas = [random.choice(por_bloque[b]) for b in bloques]
    resto = [k for k in range(len(BANCO)) if k not in elegidas]
    elegidas += random.sample(resto, N - len(elegidas))
    random.shuffle(elegidas)
    return [BANCO[k] for k in elegidas]


def reiniciar() -> None:
    """Deja la app lista para un intento nuevo (preguntas y opciones barajadas)."""
    st.session_state.etapa = "inicio"
    st.session_state.idx = 0
    st.session_state.preguntas = elegir_preguntas()   # las N preguntas de este intento
    st.session_state.intento = random.getrandbits(32)  # clave única para los widgets de este intento
    st.session_state.respuestas = [None] * N      # índice original elegido por pregunta
    st.session_state.respondida = False
    st.session_state.orden = [random.sample(range(len(p["opciones"])), len(p["opciones"]))
                              for p in st.session_state.preguntas]
    st.session_state.guardado = None              # None = pendiente, "ok", "sin_config" o texto de error
    st.session_state.fecha = None


if "etapa" not in st.session_state or "preguntas" not in st.session_state:
    reiniciar()
    st.session_state.nombre = ""
    st.session_state.correo = ""
    st.session_state.feedback = None              # None = pendiente, "ok" o texto de error
    st.session_state.ejercicio = None             # None = pendiente, "ok" o texto de error

ss = st.session_state
PREGUNTAS = ss.preguntas                          # preguntas del intento actual


def texto_opcion(i_preg: int, i_opcion: int) -> str:
    """Opción con su letra según el orden barajado que vio la persona."""
    pos = ss.orden[i_preg].index(i_opcion)
    return f"{LETRAS[pos]}) {PREGUNTAS[i_preg]['opciones'][i_opcion]}"


# ---------------------------------------------------------------------------
# Resultados: matriz y Google Sheets
# ---------------------------------------------------------------------------
def matriz_resultados() -> pd.DataFrame:
    """Una fila por pregunta con lo que contestó la persona."""
    filas = []
    for k, p in enumerate(PREGUNTAS):
        r = ss.respuestas[k]
        filas.append({
            "#": k + 1,
            "Bloque": BLOQUES[p["bloque"] - 1],
            "Pregunta": p["pregunta"],
            "Tu respuesta": p["opciones"][r] if r is not None else "",
            "Respuesta correcta": p["opciones"][p["correcta"]],
            "Resultado": "✓ Correcta" if r == p["correcta"] else "✗ Incorrecta",
        })
    return pd.DataFrame(filas)


def resumen() -> dict:
    aciertos = sum(r == p["correcta"] for r, p in zip(ss.respuestas, PREGUNTAS))
    pct = round(aciertos / N * 100)
    por_bloque = {}
    for b, nombre in enumerate(BLOQUES, start=1):
        idxs = [k for k, p in enumerate(PREGUNTAS) if p["bloque"] == b]
        if idxs:
            ok = sum(ss.respuestas[k] == PREGUNTAS[k]["correcta"] for k in idxs)
            por_bloque[nombre] = (ok, len(idxs))
    return {"aciertos": aciertos, "pct": pct, "aprobo": pct >= MINIMA, "por_bloque": por_bloque}


def fila_para_sheet(res: dict) -> tuple[list[str], list]:
    """Una fila por persona, con el formato de la plantilla:
    Usuario | Correo | Calificación | Pregunta 1 … Pregunta N | Resultado | Fecha
    Cada pregunta muestra la respuesta elegida con ✓ (correcta) o ✗ (incorrecta)."""
    encabezados = ["Usuario", "Correo", "Calificación"]
    valores = [ss.nombre.strip(), ss.correo.strip(), f"{res['pct']}%"]
    for k, p in enumerate(PREGUNTAS):
        r = ss.respuestas[k]
        encabezados.append(f"Pregunta {k + 1}")
        # Como las preguntas cambian en cada intento, se anota el id de la pregunta
        valores.append(f"{p.get('id', '')} · " + ("✓ " if r == p["correcta"] else "✗ ") + p["opciones"][r])
    encabezados += ["Resultado", "Fecha"]
    valores += ["Aprobado" if res["aprobo"] else "Por reforzar", ss.fecha]
    return encabezados, valores


def guardar_en_sheet(res: dict) -> str:
    """Agrega una fila al Google Sheet. Devuelve 'ok', 'sin_config' o el error."""
    cfg = secreto("google_sheets")
    cuenta = secreto("gcp_service_account")
    if not cfg or not cuenta:
        return "sin_config"
    try:
        import gspread
        cliente = gspread.service_account_from_dict(dict(cuenta))
        libro = cliente.open_by_url(cfg["url"])
        try:
            hoja = libro.worksheet(cfg.get("pestana", "Resultados"))
        except gspread.WorksheetNotFound:
            hoja = libro.sheet1  # si la pestaña no existe, usa la primera
        encabezados, valores = fila_para_sheet(res)
        if not hoja.row_values(1):
            hoja.append_row(encabezados, value_input_option="USER_ENTERED")
        hoja.append_row(valores, value_input_option="USER_ENTERED")
        return "ok"
    except Exception as e:  # se muestra en pantalla para poder corregir la configuración
        return f"{type(e).__name__}: {e}"


def guardar_feedback(estrellas: int, comentario: str, res: dict) -> str:
    """Agrega la calificación del onboarding a la pestaña Feedback (la crea si no existe)."""
    cfg = secreto("google_sheets")
    cuenta = secreto("gcp_service_account")
    if not cfg or not cuenta:
        return "sin_config"
    try:
        import gspread
        libro = gspread.service_account_from_dict(dict(cuenta)).open_by_url(cfg["url"])
        nombre_pestana = cfg.get("pestana_feedback", "Feedback")
        try:
            hoja = libro.worksheet(nombre_pestana)
        except gspread.WorksheetNotFound:
            hoja = libro.add_worksheet(title=nombre_pestana, rows=1000, cols=8)
        if not hoja.row_values(1):
            hoja.append_row(["Fecha", "Usuario", "Correo", "Calificación del quiz", "Estrellas", "Comentario"],
                            value_input_option="USER_ENTERED")
        hoja.append_row([datetime.now(ZONA).strftime("%Y-%m-%d %H:%M"), ss.nombre.strip(), ss.correo.strip(),
                         f"{res['pct']}%", estrellas, comentario.strip()], value_input_option="USER_ENTERED")
        return "ok"
    except Exception as e:
        return f"{type(e).__name__}: {e}"


def guardar_ejercicio(liga: str, res: dict) -> str:
    """Agrega la liga del ejercicio a la pestaña Ejercicios (la crea si no existe).
    La columna "Correo a Kate" la llena el Apps Script del Sheet al enviar el aviso."""
    cfg = secreto("google_sheets")
    cuenta = secreto("gcp_service_account")
    if not cfg or not cuenta:
        return "sin_config"
    try:
        import gspread
        libro = gspread.service_account_from_dict(dict(cuenta)).open_by_url(cfg["url"])
        nombre_pestana = cfg.get("pestana_ejercicios", "Ejercicios")
        try:
            hoja = libro.worksheet(nombre_pestana)
        except gspread.WorksheetNotFound:
            hoja = libro.add_worksheet(title=nombre_pestana, rows=1000, cols=8)
        if not hoja.row_values(1):
            hoja.append_row(["Fecha", "Usuario", "Correo", "Calificación del quiz", "Liga del ejercicio",
                             "Correo a Kate", "Calificación del ejercicio", "Comentarios"],
                            value_input_option="USER_ENTERED")
        hoja.append_row([datetime.now(ZONA).strftime("%Y-%m-%d %H:%M"), ss.nombre.strip(), ss.correo.strip(),
                         f"{res['pct']}%", liga.strip()], value_input_option="USER_ENTERED")
        return "ok"
    except Exception as e:
        return f"{type(e).__name__}: {e}"


# ---------------------------------------------------------------------------
# 1. Inicio
# ---------------------------------------------------------------------------
if ss.etapa == "inicio":
    npna.portada(DATOS["titulo"], DATOS["subtitulo"])
    npna.caja("importante", DATOS["aviso"], etiqueta="¡Importante!")
    npna.caja(
        "recomendacion",
        f"{N} preguntas de opción múltiple elegidas al azar de un banco de {len(BANCO)}, así que cada "
        f"intento es distinto. Después de cada respuesta verás si acertaste y por qué. "
        f"Para aprobar necesitas {MINIMA}% o más.",
        etiqueta="Cómo funciona",
    )
    # Los campos usan su propia clave; al comenzar se copian a ss.nombre y ss.correo
    if "in_nombre" not in ss:
        ss.in_nombre = ss.nombre
    if "in_correo" not in ss:
        ss.in_correo = ss.correo
    nombre = st.text_input("Tu nombre", key="in_nombre", placeholder="Ej. Ana López")
    ejemplo = f"nombre@{DOMINIO}" if DOMINIO else "nombre@empresa.com"
    correo = st.text_input("Tu correo" + (f" de @{DOMINIO}" if DOMINIO else ""), key="in_correo",
                           placeholder=ejemplo)
    st.caption("Usaremos tu correo solo para registrar tu resultado del onboarding.")
    correo_ok = correo_valido(correo)
    if correo.strip() and not correo_ok:
        st.caption(f":red[{aviso_correo(correo)}]")
    if st.button("Comenzar", disabled=not (nombre.strip() and correo_ok)):
        ss.nombre, ss.correo = nombre.strip(), correo.strip()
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
        key=f"radio_{ss.intento}_{i}",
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
                ss.fecha = datetime.now(ZONA).strftime("%Y-%m-%d %H:%M")
            else:
                ss.idx += 1
            st.rerun()

# ---------------------------------------------------------------------------
# 3. Resultados
# ---------------------------------------------------------------------------
else:
    res = resumen()
    df = matriz_resultados()
    color = npna.color_calificacion(res["pct"])

    # Guardar una sola vez por intento
    if ss.guardado is None:
        with st.spinner("Guardando tu resultado..."):
            ss.guardado = guardar_en_sheet(res)

    npna.encabezado("Resultados", f"{ss.nombre.strip()}, así te fue en el cuestionario")
    npna.kpis(
        [(f"{res['aciertos']}/{N}", "Aciertos"), (f"{res['pct']}%", "Calificación"),
         ("Aprobado" if res["aprobo"] else "Por reforzar", f"Mínimo para aprobar: {MINIMA}%")],
        color_valor=color,
    )
    if res["aprobo"]:
        npna.banda("¡Bien hecho! Ya dominas lo esencial del diseño de presentaciones.")
    else:
        npna.banda("Repasa el material de los bloques donde fallaste y vuelve a intentarlo.")

    if ss.guardado == "ok":
        npna.caja("recomendacion", "Tu resultado quedó registrado.", etiqueta="Guardado")
    elif ss.guardado == "sin_config":
        pass  # Google Sheets aún no está configurado: no se muestra nada a la persona
    else:
        npna.caja("importante", f"No se pudo guardar el resultado. Detalle: {ss.guardado}",
                  etiqueta="Error al guardar")

    # Aciertos por bloque
    npna.titulo_seccion("Resultado por bloque")
    filas = [f"{npna.numero(b)}<b>{nombre}</b>: {ok} de {t}"
             for b, (nombre, (ok, t)) in enumerate(res["por_bloque"].items(), start=1)]
    npna.tarjeta("<br>".join(filas), variante="gris")

    # Matriz de resultados
    npna.titulo_seccion("Tus respuestas", "Una fila por pregunta")
    st.dataframe(
        df, hide_index=True, width="stretch",
        column_config={
            "#": st.column_config.NumberColumn(width=40),
            "Bloque": st.column_config.TextColumn(width=100),
            "Pregunta": st.column_config.TextColumn(width=260),
            "Tu respuesta": st.column_config.TextColumn(width=150),
            "Respuesta correcta": st.column_config.TextColumn(width=150),
            "Resultado": st.column_config.TextColumn(width=110),
        },
    )

    with st.expander("Revisa la explicación de cada pregunta"):
        for k, p in enumerate(PREGUNTAS):
            npna.revision(
                k + 1, p["pregunta"],
                texto_opcion(k, ss.respuestas[k]), texto_opcion(k, p["correcta"]),
                p["explicacion"], acerto=ss.respuestas[k] == p["correcta"],
            )

    # Ejercicio final: entregar la liga y después ver el resultado de referencia
    if secreto("google_sheets") and secreto("gcp_service_account"):
        npna.titulo_seccion("Ejercicio final", "Entrega tu slide del ejercicio en Google Slides")
        if ss.ejercicio == "ok":
            npna.caja("recomendacion", "Recibimos tu ejercicio. Kate lo revisará y te compartirá su "
                      "retroalimentación.", etiqueta="Entregado")
            npna.titulo_seccion("Resultado del ejercicio", "Compara tu slide con el resultado de referencia")
            if EJERCICIO_RESULTADO_IMG.exists():
                st.image(str(EJERCICIO_RESULTADO_IMG), width="stretch")
            st.link_button("Ver el resultado en Google Slides", EJERCICIO_RESULTADO_URL)
        else:
            npna.caja("importante", "Antes de pegar tu liga, en Google Slides da clic en <b>Compartir</b> y "
                      "permite que cualquier persona de NPNA con el enlace pueda <b>comentar</b>. Así Kate podrá "
                      "dejarte su retroalimentación directo en tu slide.", etiqueta="Antes de enviar")
            liga = st.text_input("Liga de tu ejercicio en Google Slides", key="liga_ejercicio",
                                 placeholder="https://docs.google.com/presentation/d/...")
            liga_ok = bool(SLIDES_RE.match(liga.strip()))
            if liga.strip() and not liga_ok:
                st.caption(":red[La liga debe ser de Google Slides (empieza con "
                           "https://docs.google.com/presentation/d/).]")
            if st.button("Enviar ejercicio", type="primary", disabled=not liga_ok):
                with st.spinner("Enviando..."):
                    ss.ejercicio = guardar_ejercicio(liga, res)
                if ss.ejercicio == "ok":
                    st.rerun()
            if ss.ejercicio not in (None, "ok"):
                npna.caja("importante", f"No se pudo enviar tu ejercicio. Detalle: {ss.ejercicio}",
                          etiqueta="Error")

    # Califica el onboarding (solo si el Google Sheet está configurado)
    if secreto("google_sheets") and secreto("gcp_service_account"):
        npna.titulo_seccion("Califica el onboarding", "¿Qué tan útil te pareció el Design Onboarding?")
        if ss.feedback == "ok":
            npna.caja("recomendacion", "¡Gracias por tu opinión! Nos ayuda a mejorar el onboarding.",
                      etiqueta="Recibido")
        else:
            estrellas = st.feedback("stars", key="estrellas")
            comentario = st.text_area("¿Algo que mejorarías o que te gustó? (opcional)", key="comentario",
                                      max_chars=500, placeholder="Escribe aquí tu comentario...")
            if st.button("Enviar calificación", type="primary", disabled=estrellas is None):
                with st.spinner("Enviando..."):
                    ss.feedback = guardar_feedback(estrellas + 1, comentario, res)
                if ss.feedback == "ok":
                    st.rerun()
            if ss.feedback not in (None, "ok"):
                npna.caja("importante", f"No se pudo enviar tu calificación. Detalle: {ss.feedback}",
                          etiqueta="Error")

    if st.button("Intentar de nuevo"):
        nombre, correo = ss.nombre, ss.correo
        reiniciar()
        ss.nombre, ss.correo = nombre, correo
        ss.pop("in_nombre", None)
        ss.pop("in_correo", None)
        st.rerun()

npna.pie_pagina()
