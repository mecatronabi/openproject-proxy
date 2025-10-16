import os
from flask import Flask, jsonify, request, Response
import requests

OPENPROJECT_BASE = os.environ.get("OPENPROJECT_BASE", "").rstrip("/")
API_TOKEN = os.environ.get("OPENPROJECT_API_TOKEN", "")

assert OPENPROJECT_BASE and API_TOKEN, "Faltan variables de entorno"

app = Flask(__name__)

def _forward(path):
    # Construye URL destino y reenvía querystring
    url = f"{OPENPROJECT_BASE}/api/v3/{path.lstrip('/')}"
    headers = {
        "Authorization": f"Basic YXBpa2V5:{API_TOKEN}",  # "apikey:<token>" en Base64 sin padding funciona, pero usamos header abajo:
    }
    # OpenProject v3 recomienda Basic Auth con user 'apikey' y password = token.
    # requests permite pasar auth=() para Basic real:
    r = requests.get(url, params=request.args, auth=("apikey", API_TOKEN), timeout=60)
    # Reenvía status y cuerpo tal cual
    return Response(r.content, status=r.status_code, content_type=r.headers.get("Content-Type","application/json"))

@app.get("/healthz")
def healthz():
    return {"ok": True}

# Ejemplos: /api/projects , /api/work_packages , /api/versions/123
@app.route("/api/<path:path>", methods=["GET"])
def api_get(path):
    return _forward(path)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
