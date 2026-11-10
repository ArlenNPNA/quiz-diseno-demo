"""
Cuestionario interactivo · Design Onboarding (demo)

- Para cambiar las preguntas, edita solo preguntas.json.
- Los resultados se guardan en Google Sheets y se pueden enviar por correo.
  Las claves van en Streamlit Cloud → Settings → Secrets (ver secrets_ejemplo.toml).
  Si no hay claves configuradas, la app funciona igual y solo avisa que no guardó.
- Con la sección [auth] en Secrets, se entra con Google y solo con cuentas de dominio_permitido.
"""
import io
import json
import random
import re
import smtplib
from datetime import datetime
from email.message import EmailMessage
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
PREGUNTAS = DATOS["preguntas"]
BLOQUES = DATOS["bloques"]
MINIMA = DATOS.get("calificacion_minima", 80)
DOMINIO = DATOS.get("dominio_permitido", "").strip().lower().lstrip("@")  # "" = cualquier correo
LETRAS = "abcdefgh"
N = len(PREGUNTAS)
ZONA = ZoneInfo("America/Mexico_City")
CORREO_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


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


def reiniciar() -> None:
    """Deja la app lista para un intento nuevo (con opciones barajadas)."""
    st.session_state.etapa = "inicio"
    st.session_state.idx = 0
    st.session_state.respuestas = [None] * N      # índice original elegido por pregunta
    st.session_state.respondida = False
    st.session_state.orden = [random.sample(range(len(p["opciones"])), len(p["opciones"])) for p in PREGUNTAS]
    st.session_state.guardado = None              # None = pendiente, "ok", "sin_config" o texto de error
    st.session_state.fecha = None


if "etapa" not in st.session_state:
    reiniciar()
    st.session_state.nombre = ""
    st.session_state.correo = ""

ss = st.session_state


def texto_opcion(i_preg: int, i_opcion: int) -> str:
    """Opción con su letra según el orden barajado que vio la persona."""
    pos = ss.orden[i_preg].index(i_opcion)
    return f"{LETRAS[pos]}) {PREGUNTAS[i_preg]['opciones'][i_opcion]}"


# ---------------------------------------------------------------------------
# Resultados: matriz, Google Sheets y correo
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
    """Encabezados y valores de una fila del Google Sheet."""
    encabezados = ["Fecha", "Nombre", "Correo", "Calificación (%)", "Aciertos", "Resultado"]
    valores = [ss.fecha, ss.nombre.strip(), ss.correo.strip(), res["pct"],
               f"{res['aciertos']}/{N}", "Aprobado" if res["aprobo"] else "Por reforzar"]
    for nombre, (ok, total) in res["por_bloque"].items():
        encabezados.append(f"Bloque {nombre}")
        valores.append(f"{ok}/{total}")
    for k, p in enumerate(PREGUNTAS):
        r = ss.respuestas[k]
        encabezados.append(f"P{k + 1}")
        valores.append(("✓ " if r == p["correcta"] else "✗ ") + p["opciones"][r])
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
        hoja = cliente.open_by_url(cfg["url"]).worksheet(cfg.get("pestana", "Resultados"))
        encabezados, valores = fila_para_sheet(res)
        if not hoja.row_values(1):
            hoja.append_row(encabezados, value_input_option="USER_ENTERED")
        hoja.append_row(valores, value_input_option="USER_ENTERED")
        return "ok"
    except Exception as e:  # se muestra en pantalla para poder corregir la configuración
        return f"{type(e).__name__}: {e}"


def enviar_correo(destino: str, res: dict, df: pd.DataFrame) -> str:
    """Envía los resultados por correo (HTML + CSV adjunto). Devuelve 'ok', 'sin_config' o el error."""
    cfg = secreto("correo")
    if not cfg:
        return "sin_config"
    try:
        msg = EmailMessage()
        msg["Subject"] = f"Resultados Design Onboarding · {ss.nombre.strip()} · {res['pct']}%"
        msg["From"] = cfg.get("remitente", cfg["usuario"])
        msg["To"] = destino.strip()
        bloques = "".join(f"<li><b>{n}</b>: {ok} de {t}</li>" for n, (ok, t) in res["por_bloque"].items())
        tabla = df.to_html(index=False, border=0)
        texto = (f"Resultados de {ss.nombre.strip()} ({ss.correo.strip()}) - {ss.fecha}\n"
                 f"Calificación: {res['pct']}% ({res['aciertos']}/{N}). "
                 f"{'Aprobado' if res['aprobo'] else 'Por reforzar'}.")
        html = f"""
        <div style="font-family:Arial,sans-serif;color:#14214A">
          <h2 style="margin:0 0 4px">Design Onboarding · Resultados</h2>
          <p style="margin:0 0 12px"><b>{ss.nombre.strip()}</b> ({ss.correo.strip()}) · {ss.fecha}</p>
          <p style="font-size:18px"><b>{res['pct']}%</b> · {res['aciertos']}/{N} aciertos ·
             {'Aprobado' if res['aprobo'] else 'Por reforzar'} (mínimo {MINIMA}%)</p>
          <ul>{bloques}</ul>
          {tabla}
        </div>"""
        msg.set_content(texto)
        msg.add_alternative(html, subtype="html")
        csv = io.StringIO()
        df.to_csv(csv, index=False)
        msg.add_attachment(csv.getvalue().encode("utf-8-sig"), maintype="text", subtype="csv",
                           filename="resultados_quiz.csv")
        with smtplib.SMTP(cfg.get("servidor", "smtp.gmail.com"), int(cfg.get("puerto", 587)), timeout=20) as s:
            s.starttls()
            s.login(cfg["usuario"], cfg["contrasena"])
            s.send_message(msg)
        return "ok"
    except Exception as e:
        return f"{type(e).__name__}: {e}"


# ---------------------------------------------------------------------------
# 0. Inicio de sesión con Google
#    Se activa solo si en Secrets existe la sección [auth] (ver secrets_ejemplo.toml).
#    Sin [auth], la app pide nombre y correo a mano, como antes.
# ---------------------------------------------------------------------------
LOGIN_ACTIVO = bool(secreto("auth"))
PROVEEDOR = "google"  # corresponde a [auth.google] en Secrets


def pantalla_bloqueo(mensaje: str, etiqueta: str, boton: str, accion, args=()) -> None:
    """Portada + aviso + un botón, y detiene la app ahí."""
    npna.portada(DATOS["titulo"], DATOS["subtitulo"])
    npna.caja("importante", mensaje, etiqueta=etiqueta)
    st.button(boton, on_click=accion, args=args, type="primary")
    npna.pie_pagina()
    st.stop()


if LOGIN_ACTIVO:
    if not st.user.is_logged_in:
        pantalla_bloqueo(
            f"Para contestar el cuestionario inicia sesión con tu cuenta de Google de <b>@{DOMINIO}</b>."
            if DOMINIO else "Para contestar el cuestionario inicia sesión con tu cuenta de Google.",
            "Inicia sesión", "Iniciar sesión con Google", st.login, (PROVEEDOR,),
        )
    correo_google = (st.user.get("email") or "").strip()
    verificado = st.user.get("email_verified", True)
    if not (verificado and correo_valido(correo_google)):
        pantalla_bloqueo(
            f"La cuenta <b>{correo_google or 'sin correo'}</b> no tiene acceso. "
            f"Entra con tu cuenta de <b>@{DOMINIO}</b>.",
            "Cuenta no permitida", "Usar otra cuenta", st.logout,
        )
    ss.correo = correo_google
    ss.nombre = (st.user.get("name") or correo_google.split("@")[0]).strip()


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
    if LOGIN_ACTIVO:
        # Ya inició sesión con Google: nombre y correo vienen de su cuenta
        npna.tarjeta(f"Sesión iniciada como <b>{ss.nombre}</b> · {ss.correo}", variante="gris")
        c1, c2 = st.columns([1, 3])
        if c1.button("Comenzar", type="primary"):
            ss.etapa = "quiz"
            st.rerun()
        c2.button("Cerrar sesión", type="secondary", on_click=st.logout)
        npna.pie_pagina()
        st.stop()

    # Sin inicio de sesión: los campos usan su propia clave y al comenzar se copian a ss.nombre y ss.correo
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
        npna.caja("importante", "El registro en Google Sheets aún no está configurado, "
                  "así que este resultado no se guardó.", etiqueta="Sin guardar")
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

    # Enviar por correo
    npna.titulo_seccion("Enviar resultados", f"Manda esta tabla a un correo de @{DOMINIO}" if DOMINIO else "Manda esta tabla a cualquier correo")
    with st.form("enviar"):
        destino = st.text_input("Enviar a", value=ss.correo,
                                placeholder=f"nombre@{DOMINIO}" if DOMINIO else "nombre@empresa.com")
        enviar = st.form_submit_button("Enviar resultados")
    if enviar:
        if not correo_valido(destino):
            npna.caja("importante", aviso_correo(destino), etiqueta="Correo no permitido")
        else:
            with st.spinner("Enviando..."):
                estado = enviar_correo(destino, res, df)
            if estado == "ok":
                npna.caja("recomendacion", f"Resultados enviados a <b>{destino.strip()}</b>.", etiqueta="Enviado")
            elif estado == "sin_config":
                npna.caja("importante", "El envío de correos aún no está configurado.", etiqueta="Sin enviar")
            else:
                npna.caja("importante", f"No se pudo enviar. Detalle: {estado}", etiqueta="Error al enviar")

    with st.expander("Revisa la explicación de cada pregunta"):
        for k, p in enumerate(PREGUNTAS):
            npna.revision(
                k + 1, p["pregunta"],
                texto_opcion(k, ss.respuestas[k]), texto_opcion(k, p["correcta"]),
                p["explicacion"], acerto=ss.respuestas[k] == p["correcta"],
            )

    if st.button("Intentar de nuevo"):
        nombre, correo = ss.nombre, ss.correo
        reiniciar()
        ss.nombre, ss.correo = nombre, correo
        ss.pop("in_nombre", None)
        ss.pop("in_correo", None)
        st.rerun()

npna.pie_pagina()
