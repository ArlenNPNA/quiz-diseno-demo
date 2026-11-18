"""
Convierte la llave JSON de la cuenta de servicio de Google al formato de Streamlit Secrets.

Uso (en la terminal de VS Code):
    python3 json_a_secrets.py ~/Downloads/NOMBRE_DEL_ARCHIVO.json "LINK_DEL_GOOGLE_SHEET"

Crea dos archivos que NO se suben a GitHub:
  - secrets_listos.toml        -> copia su contenido en Streamlit → tu app → Settings → Secrets
  - .streamlit/secrets.toml    -> para probar la app en tu compu con: streamlit run app.py
"""
import json
import sys
from pathlib import Path

if len(sys.argv) != 3:
    print(__doc__)
    sys.exit(1)

llave = json.loads(Path(sys.argv[1]).expanduser().read_text(encoding="utf-8"))
url = sys.argv[2].strip()

lineas = ["[google_sheets]", f"url = {json.dumps(url)}", 'pestana = "Resultados"', "", "[gcp_service_account]"]
for k, v in llave.items():
    lineas.append(f"{k} = {json.dumps(v)}")
texto = "\n".join(lineas) + "\n"

Path("secrets_listos.toml").write_text(texto, encoding="utf-8")
Path(".streamlit").mkdir(exist_ok=True)
Path(".streamlit/secrets.toml").write_text(texto, encoding="utf-8")

print("Listo ✅")
print("1) Abre secrets_listos.toml en VS Code, copia TODO y pégalo en Streamlit → Settings → Secrets → Save.")
print(f"2) Comparte tu Google Sheet como Editor con: {llave.get('client_email')}")
print("3) Cuando ya esté en Streamlit, puedes borrar secrets_listos.toml y el archivo .json de Descargas.")
