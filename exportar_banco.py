"""
Genera "Banco de preguntas - Design Onboarding.docx" a partir de preguntas.json.

Úsalo cada vez que cambies el banco para que el documento quede al día:
    pip install python-docx
    python exportar_banco.py
"""
import json
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor

AQUI = Path(__file__).parent
DATOS = json.loads((AQUI / "preguntas.json").read_text(encoding="utf-8"))
SALIDA = AQUI / "Banco de preguntas - Design Onboarding.docx"
MARINO = RGBColor(0x14, 0x21, 0x4A)
VERDE = RGBColor(0x1E, 0x7B, 0x3A)
LETRAS = "abcdefgh"

doc = Document()
estilo = doc.styles["Normal"]
estilo.font.name = "Questrial"
estilo.font.size = Pt(11)
estilo.font.color.rgb = MARINO

titulo = doc.add_heading(f"{DATOS['titulo']} · Banco de preguntas", level=0)
for run in titulo.runs:
    run.font.color.rgb = MARINO
intro = doc.add_paragraph(
    f"{len(DATOS['preguntas'])} preguntas en {len(DATOS['bloques'])} bloques. En cada intento la app elige "
    f"{DATOS.get('preguntas_por_intento', 10)} al azar (al menos una por bloque) y mezcla el orden de las "
    f"preguntas y de sus opciones. Calificación mínima para aprobar: {DATOS.get('calificacion_minima', 80)}%. "
    "La respuesta correcta está marcada con ✓."
)
intro.alignment = WD_ALIGN_PARAGRAPH.LEFT

for b, nombre in enumerate(DATOS["bloques"], start=1):
    preguntas = [p for p in DATOS["preguntas"] if p["bloque"] == b]
    h = doc.add_heading(f"Bloque {b}: {nombre} ({len(preguntas)} preguntas)", level=1)
    for run in h.runs:
        run.font.color.rgb = MARINO
    for p in preguntas:
        par = doc.add_paragraph()
        par.add_run(f"{p.get('id', '')}. ").bold = True
        par.add_run(p["pregunta"]).bold = True
        for i, op in enumerate(p["opciones"]):
            linea = doc.add_paragraph()
            linea.paragraph_format.left_indent = Pt(18)
            linea.paragraph_format.space_after = Pt(0)
            r = linea.add_run(f"{LETRAS[i]}) {op}" + ("   ✓" if i == p["correcta"] else ""))
            if i == p["correcta"]:
                r.bold = True
                r.font.color.rgb = VERDE
        exp = doc.add_paragraph()
        exp.paragraph_format.left_indent = Pt(18)
        exp.add_run("Explicación: ").italic = True
        exp.add_run(p["explicacion"]).italic = True

doc.save(SALIDA)
print(f"Listo: {SALIDA.name}")
