from flask import Flask, send_from_directory, request, Response, jsonify
import requests
import os

FRONTEND_INDEX = 'index.html'
FRONTEND_TABS = 'frontend_tabs.html'
API_BACKEND = 'http://127.0.0.1:8000'  # FastAPI backend

app = Flask(__name__, static_folder='.', static_url_path='')


# -------------------------------
# 1. Páginas principales
# -------------------------------
@app.route('/')
def index():
    return send_from_directory('.', FRONTEND_INDEX)

@app.route('/index.html')
def index_html():
    return send_from_directory('.', FRONTEND_INDEX)

@app.route('/login.html')
def login_html():
    return send_from_directory('.', 'login.html')

@app.route('/register.html')
def register_html():
    return send_from_directory('.', 'register.html')

@app.route('/gestion')
@app.route('/frontend_tabs.html')
def gestion_html():
    return send_from_directory('.', FRONTEND_TABS)

@app.route('/logout')
def logout():
    return send_from_directory('.', FRONTEND_INDEX)


# -------------------------------
# 2. Archivos estáticos (mejorado)
# -------------------------------
@app.route('/<path:filename>')
def static_files(filename):
    if os.path.isfile(filename):
        return send_from_directory('.', filename)
    return ('Not found', 404)


# -------------------------------
# 3. Proxy general hacia FastAPI
# -------------------------------
@app.route('/api/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH'])
def proxy(path):
    backend_url = f"{API_BACKEND}/{path}"

    headers = {
        k: v for k, v in request.headers.items()
        if k.lower() not in ['host', 'content-length']
    }

    # Detectar tipo de body correctamente
    body = None
    files = None

    if request.files:
        files = request.files
    elif request.is_json:
        body = request.get_json()
    else:
        body = request.get_data()

    resp = requests.request(
        method=request.method,
        url=backend_url,
        headers=headers,
        params=request.args,
        json=body if request.is_json else None,
        data=None if request.is_json else body,
        files=files,
        cookies=request.cookies,
    )

    excluded = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
    response_headers = [(k, v) for k, v in resp.headers.items() if k.lower() not in excluded]

    flask_response = Response(resp.content, resp.status_code, response_headers)

    # Copiar cookies del backend al frontend
    for cookie in resp.cookies:
        flask_response.set_cookie(cookie.name, cookie.value)

    return flask_response


# -------------------------------
# 4. Login y Registro directos
# -------------------------------
@app.route('/login', methods=['POST'])
def login_direct():
    r = requests.post(f"{API_BACKEND}/login", json=request.json)
    return jsonify(r.json()), r.status_code

@app.route('/register', methods=['POST'])
def register_direct():
    r = requests.post(f"{API_BACKEND}/register", json=request.json)
    return jsonify(r.json()), r.status_code


# -------------------------------
# Ejecutar la app
# -------------------------------
if __name__ == '__main__':
    print("Frontend Flask corriendo en http://127.0.0.1:5000/")
    print("Backend FastAPI esperado en http://127.0.0.1:8000/")
    app.run(host='127.0.0.1', port=5000, debug=True)

