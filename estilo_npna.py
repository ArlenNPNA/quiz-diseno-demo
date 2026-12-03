"""
estilo_npna.py — Kit de estilo visual NPNA para Streamlit
==========================================================

Tipografía, colores y elementos visuales sacados de:
  - npna.com (encabezado, tarjetas, botones píldora, pie con degradado)
  - Onboarding "Block 2: Understanding Our Business"
  - "B3 Culture & Ways of Working"
  - "Tabla de Upskilling - AI" y la diapositiva "Go Deeper with Follow-ups"

Uso básico en tu app:

    import streamlit as st
    import estilo_npna as npna

    st.set_page_config(page_title="Cuestionario", page_icon="📝", layout="centered")
    npna.aplicar_estilo()                 # SIEMPRE primero
    npna.encabezado("Design Onboarding", "Cuestionario de la capacitación")
    npna.caja("importante", "Todo el contenido es ficticio.")
    ...
    npna.pie_pagina()

Todas las funciones que reciben texto aceptan HTML sencillo (<b>, <i>, <br>).
"""

from __future__ import annotations

import base64
from pathlib import Path

import streamlit as st

# ---------------------------------------------------------------------------
# 1. COLORES
# ---------------------------------------------------------------------------
PALETA = {
    # Base (texto y fondos oscuros)
    "marino":        "#14214A",  # color de TODO el texto, títulos e íconos
    "marino_barra":  "#14214A",  # pie de página, encabezados de tabla, bandas (mismo azul que el texto)
    "marino_medio":  "#1B3967",  # variante para bordes / hover
    "gris_texto":    "#595959",  # texto secundario, notas, fuentes de datos
    "gris_suave":    "#9E9E9E",  # bordes finos, texto deshabilitado
    "gris_linea":    "#D9D9D9",  # separadores

    # Fondos
    "blanco":        "#FFFFFF",
    "fondo_tarjeta": "#EFF1F5",  # tarjetas grises y cajas de nota
    "fondo_alt":     "#E7EBF2",  # segunda tonalidad de fondo
    "fondo_web":     "#E4E4EA",  # gris lavanda del hero de npna.com

    # Acentos (franjas del logo y colores de las áreas)
    "naranja":       "#F58120",  # acento principal: íconos, círculos, viñetas
    "naranja_vivo":  "#FF7500",
    "amarillo":      "#FFCB05",
    "rojo":          "#C22026",
    "rojo_teja":     "#DA572F",
    "verde":         "#006838",
    "verde_claro":   "#3BB54A",
    "azul":          "#005B97",
    "azul_cielo":    "#91BFDF",
    "turquesa":      "#30819B",
}

# Colores por área (leyenda de la Tabla de Upskilling)
AREAS = {
    "MKT + Internal": PALETA["rojo"],
    "Strategy":       PALETA["naranja"],
    "Expansion":      PALETA["amarillo"],
    "HR":             PALETA["marino_barra"],
    "IT":             PALETA["verde"],
    "Accounting":     PALETA["gris_suave"],
}

# Secuencia para gráficas (Plotly, Altair, etc.)
COLORES_GRAFICAS = [
    PALETA["marino_barra"], PALETA["naranja"], PALETA["amarillo"],
    PALETA["verde"], PALETA["azul_cielo"], PALETA["rojo"], PALETA["gris_suave"],
]

GRADIENTES = {
    # Portada de las presentaciones: marino → rojo → amarillo
    "portada": "linear-gradient(135deg, #13204A 0%, #13204A 35%, #832130 58%, #CD562C 72%, #F0C832 100%)",
    # Remate del pie de página (amarillo → naranja)
    "pie":     "linear-gradient(90deg, #FEC606 0%, #F79319 70%, #F68F28 100%)",
    # Pie del sitio web (marino → rojo/naranja)
    "web":     "linear-gradient(90deg, #14214A 0%, #14214A 55%, #C22026 85%, #F15F49 100%)",
    # Banda de mensaje (marino que se desvanece a gris)
    "banda":   "linear-gradient(90deg, #13204A 0%, #13204A 45%, #8A8FA3 100%)",
    # Franjas del logo
    "franjas": "linear-gradient(90deg, #ED1C24 0%, #F58120 33%, #FFCB05 66%, #14214A 100%)",
}

# ---------------------------------------------------------------------------
# 2. TIPOGRAFÍA
# ---------------------------------------------------------------------------
FUENTE = "Questrial"
FUENTE_URL = "https://fonts.googleapis.com/css2?family=Questrial&display=swap"

# Tamaños en px (equivalentes en pantalla de los pts de las diapositivas)
TAMANOS = {
    "portada": 44,   # título de portada
    "titulo":  30,   # título de página
    "subtitulo": 15, # subtítulo en itálica bajo el título
    "seccion": 20,   # títulos de bloque
    "cuerpo":  16,
    "nota":    13,
    "pie":     11,
}

RADIO = {"tarjeta": "12px", "pildora": "999px", "caja": "8px"}
SOMBRA = "0 2px 8px rgba(20, 33, 74, 0.12)"

# ---------------------------------------------------------------------------
# 3. LOGO
# ---------------------------------------------------------------------------
ASSETS = Path(__file__).parent / "assets"
LOGO_PATH = ASSETS / "npna_logo.png"                 # logo oficial (texto azul marino)
LOGO_BLANCO_PATH = ASSETS / "npna_logo_blanco.png"   # logo oficial para fondos oscuros
N_PATH = ASSETS / "npna_n.png"                       # solo la 'N', para el pie de página


def _base64(ruta: str) -> str:
    """Lee una imagen y la convierte a base64 para incrustarla en HTML."""
    return base64.b64encode(Path(ruta).read_bytes()).decode()


def logo_npna(alto: int = 40, color_texto: str = PALETA["marino"], solo_n: bool = False) -> str:
    """Logo NPNA oficial (PNG) respetando su proporción original.

    - Normal: logo con texto azul marino (fondos claros).
    - color_texto=blanco: versión blanca (fondos oscuros, ej. portada).
    - solo_n=True: solo la 'N' con sus colores (pie de página).
    Si falta la imagen, usa la versión dibujada en SVG como respaldo.
    """
    if solo_n:
        ruta = N_PATH
    elif color_texto == PALETA["marino"]:
        ruta = LOGO_PATH
    else:
        ruta = LOGO_BLANCO_PATH
    if ruta.exists():
        return (f'<img src="data:image/png;base64,{_base64(str(ruta))}" alt="NPNA" '
                f'style="height:{alto}px; width:auto; display:block;">')
    colores = [PALETA["rojo"], PALETA["naranja"], PALETA["amarillo"], PALETA["marino"]]
    lineas = []
    for i in range(4):
        c = colores[i]
        x = 4 + i * 3.2
        lineas.append(f'<line x1="{x}" y1="4" x2="{x}" y2="56" stroke="{c}" stroke-width="1.8"/>')
        lineas.append(f'<line x1="{x}" y1="4" x2="{x + 33}" y2="56" stroke="{c}" stroke-width="1.8"/>')
        xr = 37 + i * 3.2
        lineas.append(f'<line x1="{xr}" y1="4" x2="{xr}" y2="56" stroke="{c}" stroke-width="1.8"/>')
    n = "".join(lineas)
    if solo_n:
        return (f'<svg height="{alto}" viewBox="0 0 54 60" xmlns="http://www.w3.org/2000/svg" '
                f'aria-label="NPNA">{n}</svg>')
    return (
        f'<svg height="{alto}" viewBox="0 0 220 60" xmlns="http://www.w3.org/2000/svg" aria-label="NPNA">'
        f'{n}'
        f'<text x="58" y="56" font-family="{FUENTE}, sans-serif" font-size="66" '
        f'letter-spacing="2" fill="{color_texto}">PNA</text>'
        f'<text x="203" y="18" font-family="{FUENTE}, sans-serif" font-size="12" fill="{color_texto}">®</text>'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# 4. CSS GLOBAL
# ---------------------------------------------------------------------------
P = PALETA
CSS = f"""
@import url('{FUENTE_URL}');

html, body, .stApp, [class*="css"], button, input, textarea, select,
[data-testid="stMarkdownContainer"], [data-testid="stWidgetLabel"] {{
    font-family: '{FUENTE}', sans-serif !important;
    color: {P['marino']};
}}
/* Questrial en TODO el texto (incluye radios, alertas, menús y tooltips) */
.stApp *, [data-baseweb="popover"] *, [data-baseweb="tooltip"] *, [data-testid="stToast"] * {{
    font-family: '{FUENTE}', sans-serif !important;
}}
/* ...excepto los íconos de Streamlit, que usan su propia fuente */
.stApp [data-testid="stIconMaterial"], [data-baseweb="popover"] [data-testid="stIconMaterial"] {{
    font-family: 'Material Symbols Rounded' !important;
}}
.stApp {{ background: {P['blanco']}; }}
.block-container {{ padding-top: 2rem; padding-bottom: 4rem; max-width: 860px; }}

h1, h2, h3, h4 {{ font-family: '{FUENTE}', sans-serif !important; color: {P['marino']} !important;
    font-weight: 700 !important; letter-spacing: -0.2px; }}
h1 {{ font-size: {TAMANOS['titulo']}px !important; }}
h2 {{ font-size: {TAMANOS['seccion'] + 4}px !important; }}
h3 {{ font-size: {TAMANOS['seccion']}px !important; }}
p, li {{ font-size: {TAMANOS['cuerpo']}px; line-height: 1.55; }}
a {{ color: {P['marino']} !important; text-decoration: underline; }}

/* Botones: píldora azul marino (como npna.com) */
.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {{
    background: {P['marino_barra']}; color: {P['blanco']} !important;
    border: 1.5px solid {P['marino_barra']}; border-radius: {RADIO['pildora']};
    padding: 0.55rem 1.6rem; font-size: 15px; transition: all .15s ease;
}}
.stButton > button:hover, .stFormSubmitButton > button:hover, .stDownloadButton > button:hover {{
    background: {P['blanco']}; color: {P['marino_barra']} !important; border-color: {P['marino_barra']};
}}
/* El texto del botón siempre toma el color del botón: blanco sobre azul, azul sobre blanco */
.stButton > button p, .stFormSubmitButton > button p, .stDownloadButton > button p,
.stButton > button [data-testid="stMarkdownContainer"],
.stFormSubmitButton > button [data-testid="stMarkdownContainer"],
.stDownloadButton > button [data-testid="stMarkdownContainer"],
.stLinkButton > a p, .stLinkButton > a [data-testid="stMarkdownContainer"] {{ color: inherit !important; }}
/* Botón de enlace (ej. "Ver el resultado en Google Slides"): mismo estilo píldora */
.stLinkButton > a {{
    background: {P['marino_barra']}; color: {P['blanco']} !important;
    border: 1.5px solid {P['marino_barra']}; border-radius: {RADIO['pildora']};
    padding: 0.55rem 1.6rem; font-size: 15px; transition: all .15s ease;
}}
.stLinkButton > a:hover {{ background: {P['blanco']}; color: {P['marino_barra']} !important; }}
/* Botones desactivados: gris claro con texto gris, para que se note que aún no se pueden usar */
.stButton > button:disabled, .stFormSubmitButton > button:disabled {{
    background: {P['fondo_tarjeta']} !important; color: {P['gris_suave']} !important;
    border-color: {P['gris_linea']} !important;
}}
/* Botón secundario: solo contorno ("Learn More") */
.stButton > button[kind="secondary"] {{
    background: transparent; color: {P['marino_barra']} !important;
}}
.stButton > button[kind="secondary"]:hover {{ background: {P['fondo_tarjeta']}; }}

/* Campos de texto: un solo contorno (en el contenedor, no en el campo de adentro) */
.stTextInput [data-baseweb="input"], .stTextArea [data-baseweb="textarea"],
[data-testid="stTextInputRootElement"], [data-testid="stTextAreaRootElement"],
.stSelectbox [data-baseweb="select"] > div {{
    border-radius: {RADIO['caja']} !important; border: 1px solid {P['gris_linea']} !important;
    background: {P['blanco']} !important; box-shadow: none !important;
}}
.stTextInput [data-baseweb="input"] > div, .stTextArea [data-baseweb="textarea"] > div,
[data-testid="stTextInputRootElement"] > div, [data-testid="stTextAreaRootElement"] > div,
.stTextInput input, .stTextArea textarea {{
    border: none !important; box-shadow: none !important; background: transparent !important;
    color: {P['marino']} !important;
}}
.stTextInput [data-baseweb="input"]:focus-within, .stTextArea [data-baseweb="textarea"]:focus-within,
[data-testid="stTextInputRootElement"]:focus-within, [data-testid="stTextAreaRootElement"]:focus-within {{
    border-color: {P['naranja']} !important; box-shadow: 0 0 0 1px {P['naranja']} !important;
}}

/* Opciones de respuesta (st.radio) */
[data-testid="stRadio"] label {{ padding: 6px 10px; border-radius: {RADIO['caja']}; }}
[data-testid="stRadio"] label:hover {{ background: {P['fondo_tarjeta']}; }}
[data-testid="stRadio"] [data-testid="stWidgetLabel"] p {{ font-size: 17px; font-weight: 700; }}

/* Contenedores con borde -> tarjeta blanca con sombra */
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"]) {{
    border-radius: {RADIO['tarjeta']} !important;
}}
[data-testid="stForm"] {{ border: none; box-shadow: {SOMBRA}; border-radius: {RADIO['tarjeta']};
    padding: 1.5rem; background: {P['blanco']}; }}

/* Barra de progreso con las franjas del logo */
[data-testid="stProgress"] > div > div > div > div {{ background: {GRADIENTES['franjas']} !important; }}

/* Alertas nativas en tonos de marca */
[data-testid="stAlert"] {{ border-radius: {RADIO['caja']}; }}

/* Ocultar menú y pie de Streamlit (se activa en aplicar_estilo) */
.npna-ocultar #MainMenu, .npna-ocultar footer {{ visibility: hidden; }}

/* ---------- Componentes propios (.npna-*) ---------- */
.npna-header {{ display:flex; align-items:center; justify-content:space-between; gap:16px;
    padding-bottom: 14px; margin-bottom: 18px; border-bottom: 1px solid {P['gris_linea']}; }}
.npna-pasos {{ font-size: 12px; color: {P['gris_suave']}; text-align:right; }}
.npna-pasos b {{ color: {P['marino']}; }}
.npna-titulo {{ font-size:{TAMANOS['titulo']}px; font-weight:700; color:{P['marino']}; margin:0; line-height:1.2; }}
.npna-subtitulo {{ font-size:{TAMANOS['subtitulo']}px; font-style:italic; color:{P['marino']}; margin:4px 0 0; }}

.npna-portada {{ background:{GRADIENTES['portada']}; border-radius:{RADIO['tarjeta']}; padding:48px 40px;
    color:{P['blanco']}; margin-bottom: 24px; }}
.npna-portada h1, .npna-portada p {{ color:{P['blanco']} !important; }}
.npna-portada .t {{ font-size:{TAMANOS['portada']}px; line-height:1.1; margin:18px 0 6px; }}
.npna-portada .s {{ font-size:20px; opacity:.95; margin:0; }}

.npna-tarjeta {{ background:{P['blanco']}; border-radius:{RADIO['tarjeta']}; box-shadow:{SOMBRA};
    padding:20px 22px; margin: 10px 0 16px; }}
.npna-tarjeta.gris {{ background:{P['fondo_tarjeta']}; box-shadow:none; }}
.npna-tarjeta.marino {{ background:{P['marino_barra']}; color:{P['blanco']}; box-shadow:none; }}
.npna-tarjeta.marino * {{ color:{P['blanco']} !important; }}
.npna-tarjeta h4 {{ margin:0 0 8px; font-size:17px; }}
.npna-cinta {{ display:inline-block; background:{P['marino_barra']}; color:{P['blanco']}; font-size:12px;
    padding:4px 12px; border-radius:4px; margin-bottom:10px; font-style: italic; }}

.npna-caja {{ display:flex; align-items:center; gap:12px; border:1.5px dotted {P['marino']};
    border-radius:{RADIO['caja']}; padding:10px 14px; margin:10px 0; background:{P['blanco']}; font-size:15px; }}
.npna-caja .ic {{ flex:0 0 26px; height:26px; border-radius:50%; border:2px solid {P['naranja']};
    color:{P['naranja']}; display:flex; align-items:center; justify-content:center; font-weight:700; font-size:14px; }}
.npna-caja b {{ font-weight:700; }}

.npna-banda {{ background:{GRADIENTES['banda']}; color:{P['blanco']}; text-align:center; padding:18px 24px;
    border-radius:4px; margin: 18px 0; font-size:15px; }}

.npna-item {{ display:flex; align-items:center; gap:10px; margin:10px 0; }}
.npna-item .l {{ flex:0 0 34px; height:34px; border-radius:50%; color:{P['blanco']}; display:flex;
    align-items:center; justify-content:center; font-weight:700; }}
.npna-item .bar {{ flex:0 0 4px; align-self:stretch; border-radius:2px; }}
.npna-item .tx {{ flex:1; background:{P['blanco']}; box-shadow:0 1px 4px rgba(20,33,74,.12);
    padding:8px 12px; border-radius:4px; font-size:15px; }}

.npna-num {{ display:inline-flex; width:22px; height:22px; border-radius:50%; background:{P['marino_barra']};
    color:{P['blanco']}; font-size:12px; align-items:center; justify-content:center; margin-right:8px; }}

.npna-etiqueta {{ display:inline-block; border:1px solid {P['marino']}; border-radius:{RADIO['pildora']};
    padding:3px 12px; font-size:13px; margin:2px 4px 2px 0; }}
.npna-punto {{ display:inline-block; width:10px; height:10px; border-radius:50%; margin-right:6px; }}

.npna-kpi {{ display:flex; gap:14px; flex-wrap:wrap; margin: 12px 0; }}
.npna-kpi > div {{ flex:1 1 150px; background:{P['blanco']}; box-shadow:{SOMBRA}; border-radius:{RADIO['tarjeta']};
    padding:16px 18px; }}
.npna-kpi .v {{ font-size:30px; font-weight:700; line-height:1; }}
.npna-kpi .k {{ font-size:13px; color:{P['gris_texto']}; margin-top:4px; }}

.npna-revision {{ border-left:4px solid {P['verde']}; background:{P['fondo_tarjeta']}; padding:12px 16px;
    border-radius:0 {RADIO['caja']} {RADIO['caja']} 0; margin:10px 0; font-size:15px; }}
.npna-revision.mal {{ border-left-color:{P['rojo']}; }}
.npna-revision .estado {{ font-size:12px; font-weight:700; letter-spacing:.5px; text-transform:uppercase; }}
.npna-revision .ok {{ color:{P['verde']}; }} .npna-revision .no {{ color:{P['rojo']}; }}
.npna-revision .exp {{ color:{P['gris_texto']}; margin-top:4px; }}

.npna-tabla-wrap {{ overflow-x:auto; margin: 4px 0 8px; border:none; }}
/* Solo líneas horizontales entre filas: sin divisiones verticales ni línea arriba/abajo */
.npna-tabla, .npna-tabla th, .npna-tabla td, .npna-tabla tr {{ border:none !important; }}
.npna-tabla {{ width:100%; border-collapse:collapse; font-size:14px; color:{P['marino']}; }}
.npna-tabla th {{ background:{P['marino_barra']}; color:{P['blanco']} !important; text-align:left;
    font-weight:700; padding:10px 12px; white-space:nowrap; }}
.npna-tabla td {{ padding:9px 12px; vertical-align:top; line-height:1.4; color:{P['marino']};
    background:{P['blanco']}; }}
.npna-tabla tbody tr + tr td {{ border-top:1px solid {P['gris_linea']} !important; }}
.npna-tabla tbody tr:nth-child(even) td {{ background:#F6F8F9; }}
/* El fondo también en la fila, para que no se vean rayitas entre celdas */
.npna-tabla thead tr {{ background:{P['marino_barra']}; }}
.npna-tabla tbody tr {{ background:{P['blanco']}; }}
.npna-tabla tbody tr:nth-child(even) {{ background:#F6F8F9; }}
.npna-tabla td.ok {{ color:{P['verde']}; font-weight:700; white-space:nowrap; }}
.npna-tabla td.no {{ color:{P['rojo']}; font-weight:700; white-space:nowrap; }}

.npna-pie {{ position:relative; display:flex; align-items:center; justify-content:space-between;
    background:{P['marino_barra']}; color:{P['blanco']}; font-size:{TAMANOS['pie']}px; padding:8px 16px;
    margin-top:48px; border-radius:4px; overflow:hidden; }}
.npna-pie::after {{ content:""; position:absolute; right:-2px; top:-2px; bottom:-2px; width:calc(38% + 2px);
    background:{GRADIENTES['pie']}; clip-path: polygon(6% 0, 100% 0, 100% 100%, 0 100%); }}
.npna-pie span, .npna-pie svg {{ position:relative; z-index:1; }}
"""


# ---------------------------------------------------------------------------
# 5. FUNCIONES DE APOYO
# ---------------------------------------------------------------------------
def _html(s: str) -> None:
    """Renderiza HTML quitando la sangría (Markdown la tomaría como bloque de código)."""
    limpio = "".join(linea.strip() for linea in s.splitlines())
    st.markdown(limpio, unsafe_allow_html=True)


def aplicar_estilo(ocultar_menu: bool = True) -> None:
    """Inyecta la fuente y el CSS de NPNA. Llamar justo después de st.set_page_config()."""
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)
    if ocultar_menu:
        st.markdown("<style>#MainMenu, footer, header [data-testid='stToolbar']"
                    "{visibility:hidden;}</style>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# 6. COMPONENTES VISUALES
# ---------------------------------------------------------------------------
def encabezado(titulo: str, subtitulo: str = "", pasos: list[str] | None = None,
               paso_actual: int | None = None, logo: bool = True) -> None:
    """Título de página tipo diapositiva NPNA.

    pasos/paso_actual dibujan la miga de pan de arriba a la derecha:
    "1. Context · 2. Method · 3. Evaluation" con el paso actual en negritas.
    paso_actual empieza en 1.
    """
    migas = ""
    if pasos:
        partes = []
        for i, p in enumerate(pasos, start=1):
            t = f"{i}. {p}"
            partes.append(f"<b>{t}</b>" if i == paso_actual else t)
        migas = f'<div class="npna-pasos">{" · ".join(partes)}</div>'
    marca = logo_npna(56) if logo else ""
    _html(f"""
        <div class="npna-header"><div>{marca}</div>{migas}</div>
        <p class="npna-titulo">{titulo}</p>
        {f'<p class="npna-subtitulo">{subtitulo}</p>' if subtitulo else ''}
        <div style="height:14px"></div>
    """)


def portada(titulo: str, subtitulo: str = "") -> None:
    """Bloque de portada con el degradado marino → rojo → amarillo y el logo en blanco."""
    _html(f"""
        <div class="npna-portada">
            {logo_npna(42, color_texto=PALETA['blanco'])}
            <p class="t">{titulo}</p>
            {f'<p class="s">{subtitulo}</p>' if subtitulo else ''}
        </div>
    """)


def titulo_seccion(titulo: str, subtitulo: str = "") -> None:
    """Título de bloque (ej. 'A. Principios de diseño') con subtítulo en itálica."""
    _html(f"""
        <h3 style="margin:24px 0 2px">{titulo}</h3>
        {f'<p class="npna-subtitulo" style="margin-bottom:10px">{subtitulo}</p>' if subtitulo else ''}
    """)


def tarjeta(contenido: str, titulo: str = "", variante: str = "blanca", cinta: str = "") -> None:
    """Tarjeta con sombra suave.

    variante: "blanca" (sombra), "gris" (fondo #EFF1F5) o "marino" (fondo oscuro, texto blanco).
    cinta: etiqueta azul marino en la esquina superior, como "Clients Profile".
    """
    clase = {"blanca": "", "gris": " gris", "marino": " marino"}.get(variante, "")
    _html(f"""
        <div class="npna-tarjeta{clase}">
            {f'<span class="npna-cinta">{cinta}</span>' if cinta else ''}
            {f'<h4>{titulo}</h4>' if titulo else ''}
            <div>{contenido}</div>
        </div>
    """)


_CAJAS = {
    "pregunta":      ("?", "Question"),
    "recomendacion": ("✓", "Recommendation!"),
    "importante":    ("!", "Important!"),
    "interactivo":   ("↗", "Interactive"),
}


def caja(tipo: str, texto: str, etiqueta: str | None = None) -> None:
    """Caja punteada con ícono circular naranja (Question / Recommendation / Important).

    tipo: "pregunta", "recomendacion", "importante" o "interactivo".
    etiqueta: texto en negritas antes del mensaje (por defecto, ninguno).
    """
    icono, _ = _CAJAS.get(tipo, _CAJAS["importante"])
    pre = f"<b>{etiqueta}</b>&nbsp; " if etiqueta else ""
    _html(f'<div class="npna-caja"><span class="ic">{icono}</span><span>{pre}{texto}</span></div>')


def banda(texto: str) -> None:
    """Banda horizontal azul marino que se desvanece a gris (mensaje destacado)."""
    _html(f'<div class="npna-banda">{texto}</div>')


def item_con_letra(letra: str, texto: str, color: str = PALETA["naranja"]) -> None:
    """Fila con círculo de color + barra vertical + texto (estilo STAR de las diapositivas).
    Sirve para opciones a), b), c), d) o para pasos de un método."""
    _html(f"""
        <div class="npna-item">
            <span class="l" style="background:{color}">{letra}</span>
            <span class="bar" style="background:{color}"></span>
            <span class="tx">{texto}</span>
        </div>
    """)


def numero(n: int | str) -> str:
    """Devuelve el HTML de un círculo azul marino numerado para usar dentro de textos."""
    return f'<span class="npna-num">{n}</span>'


def etiqueta(texto: str, color_punto: str | None = None) -> str:
    """Devuelve el HTML de una etiqueta tipo píldora (como 'Real Estate', 'Planning').
    Si das color_punto, antepone un punto de color (leyenda de áreas)."""
    punto = f'<span class="npna-punto" style="background:{color_punto}"></span>' if color_punto else ""
    return f'<span class="npna-etiqueta">{punto}{texto}</span>'


def leyenda_areas(areas: dict[str, str] = AREAS) -> None:
    """Fila de puntos de colores con el nombre de cada área."""
    _html("<div>" + "".join(etiqueta(n, c) for n, c in areas.items()) + "</div>")


def kpis(datos: list[tuple[str, str]], color_valor: str = PALETA["marino"]) -> None:
    """Fila de tarjetas con cifra grande + descripción (ej. [("10/13", "Aciertos"), ("77%", "Calificación")])."""
    celdas = "".join(
        f'<div><div class="v" style="color:{color_valor}">{v}</div><div class="k">{k}</div></div>'
        for v, k in datos
    )
    _html(f'<div class="npna-kpi">{celdas}</div>')


def tabla(df) -> None:
    """Tabla HTML con el estilo NPNA (Questrial, encabezado azul marino, filas alternadas).
    Si hay una columna "Resultado", la pinta en verde (✓) o rojo (✗)."""
    from html import escape
    cols = list(df.columns)
    enc = "".join(f"<th>{escape(str(c))}</th>" for c in cols)
    filas = []
    for _, fila in df.iterrows():
        celdas = []
        for c in cols:
            v = str(fila[c])
            clase = ""
            if c == "Resultado":
                clase = ' class="ok"' if v.startswith("✓") else ' class="no"'
            celdas.append(f"<td{clase}>{escape(v)}</td>")
        filas.append("<tr>" + "".join(celdas) + "</tr>")
    _html(f'<div class="npna-tabla-wrap"><table class="npna-tabla"><thead><tr>{enc}</tr></thead>'
          f'<tbody>{"".join(filas)}</tbody></table></div>')


def revision(numero_pregunta: int, pregunta: str, respuesta_usuario: str,
             respuesta_correcta: str, explicacion: str, acerto: bool) -> None:
    """Tarjeta de revisión de una respuesta: borde verde si acertó, rojo si no."""
    estado = '<span class="estado ok">✓ Correcta</span>' if acerto else '<span class="estado no">✗ Incorrecta</span>'
    extra = "" if acerto else f"<br>Respuesta correcta: <b>{respuesta_correcta}</b>"
    _html(f"""
        <div class="npna-revision{'' if acerto else ' mal'}">
            {estado}
            <div style="margin-top:4px">{numero(numero_pregunta)}<b>{pregunta}</b></div>
            <div style="margin-top:6px">Tu respuesta: {respuesta_usuario}{extra}</div>
            <div class="exp">{explicacion}</div>
        </div>
    """)


def color_calificacion(porcentaje: float) -> str:
    """Color según la calificación: verde ≥ 80, naranja ≥ 60, rojo < 60."""
    if porcentaje >= 80:
        return PALETA["verde"]
    if porcentaje >= 60:
        return PALETA["naranja"]
    return PALETA["rojo"]


def pie_pagina(texto: str = "©2026 NPNA. All rights reserved. Private and Confidential.") -> None:
    """Pie azul marino con el remate amarillo-naranja y la 'N' a la derecha, como en las diapositivas."""
    _html(f'<div class="npna-pie"><span>{texto}</span><span>{logo_npna(16, solo_n=True)}</span></div>')


# ---------------------------------------------------------------------------
# 7. GRÁFICAS (opcional)
# ---------------------------------------------------------------------------
def plantilla_plotly() -> dict:
    """Layout de Plotly con la fuente y colores NPNA. Uso: fig.update_layout(**npna.plantilla_plotly())"""
    return dict(
        font=dict(family=f"{FUENTE}, sans-serif", color=PALETA["marino"], size=14),
        colorway=COLORES_GRAFICAS,
        paper_bgcolor=PALETA["blanco"],
        plot_bgcolor=PALETA["blanco"],
        xaxis=dict(gridcolor=PALETA["gris_linea"], linecolor=PALETA["gris_suave"]),
        yaxis=dict(gridcolor=PALETA["gris_linea"], linecolor=PALETA["gris_suave"]),
        margin=dict(l=20, r=20, t=40, b=20),
    )
