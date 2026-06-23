#!/usr/bin/env python3
"""
OAuth 2.0 (3-legged) do LinkedIn para o produto "Share on LinkedIn".

Faz o fluxo todo localmente:
  1. abre o navegador na tela de consentimento do LinkedIn;
  2. captura o ?code= num servidor local no REDIRECT_URI;
  3. troca o code por access_token;
  4. busca o person URN via /v2/userinfo;
  5. grava LINKEDIN_ACCESS_TOKEN e LINKEDIN_PERSON_URN no .env.

Pre-requisitos no .env: LINKEDIN_CLIENT_ID, LINKEDIN_CLIENT_SECRET, LINKEDIN_REDIRECT_URI.
No app do LinkedIn (aba Auth), a Redirect URL precisa ser EXATAMENTE o LINKEDIN_REDIRECT_URI.

Uso:
  python auth.py
"""
import secrets
import sys
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import requests

ENV_PATH = Path(__file__).resolve().parent / ".env"
SCOPE = "openid profile w_member_social"
AUTH_URL = "https://www.linkedin.com/oauth/v2/authorization"
TOKEN_URL = "https://www.linkedin.com/oauth/v2/accessToken"
USERINFO_URL = "https://api.linkedin.com/v2/userinfo"


def load_env(path: Path) -> dict:
    env = {}
    if path.exists():
        for raw in path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            env[key.strip()] = value.strip()
    return env


def update_env(path: Path, updates: dict) -> None:
    """Atualiza chaves existentes no .env preservando o resto do arquivo."""
    lines = path.read_text(encoding="utf-8").splitlines()
    remaining = dict(updates)
    out = []
    for line in lines:
        stripped = line.strip()
        if stripped and not stripped.startswith("#") and "=" in stripped:
            key = stripped.split("=", 1)[0].strip()
            if key in remaining:
                out.append(f"{key}={remaining.pop(key)}")
                continue
        out.append(line)
    for key, value in remaining.items():
        out.append(f"{key}={value}")
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


class CallbackHandler(BaseHTTPRequestHandler):
    code = None
    state = None
    error = None

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        CallbackHandler.code = (params.get("code") or [None])[0]
        CallbackHandler.state = (params.get("state") or [None])[0]
        CallbackHandler.error = (params.get("error_description") or params.get("error") or [None])[0]
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        msg = "Erro: " + CallbackHandler.error if CallbackHandler.error else "Autenticado. Pode fechar esta aba."
        self.wfile.write(f"<html><body><h2>{msg}</h2></body></html>".encode("utf-8"))

    def log_message(self, *args):
        pass


def main() -> None:
    env = load_env(ENV_PATH)
    client_id = env.get("LINKEDIN_CLIENT_ID")
    client_secret = env.get("LINKEDIN_CLIENT_SECRET")
    redirect_uri = env.get("LINKEDIN_REDIRECT_URI")
    if not client_id or not client_secret or not redirect_uri:
        sys.exit("Faltam LINKEDIN_CLIENT_ID, LINKEDIN_CLIENT_SECRET ou LINKEDIN_REDIRECT_URI no .env")

    parsed = urllib.parse.urlparse(redirect_uri)
    host = parsed.hostname or "localhost"
    port = parsed.port or 80

    state = secrets.token_urlsafe(16)
    auth_url = AUTH_URL + "?" + urllib.parse.urlencode({
        "response_type": "code",
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "state": state,
        "scope": SCOPE,
    })

    print("Abrindo o navegador para autorizar...")
    print("Se nao abrir, acesse manualmente:\n" + auth_url + "\n")
    webbrowser.open(auth_url)

    server = HTTPServer((host, port), CallbackHandler)
    print(f"Aguardando callback em {redirect_uri} ...")
    while CallbackHandler.code is None and CallbackHandler.error is None:
        server.handle_request()

    if CallbackHandler.error:
        sys.exit("Erro na autorizacao: " + CallbackHandler.error)
    if CallbackHandler.state != state:
        sys.exit("State divergente (possivel CSRF). Abortado.")

    # troca code por token
    resp = requests.post(TOKEN_URL, data={
        "grant_type": "authorization_code",
        "code": CallbackHandler.code,
        "redirect_uri": redirect_uri,
        "client_id": client_id,
        "client_secret": client_secret,
    }, timeout=30)
    if resp.status_code >= 400:
        sys.exit(f"Erro {resp.status_code} ao trocar code: {resp.text}")
    token = resp.json()["access_token"]

    # descobre o person URN
    ui = requests.get(USERINFO_URL, headers={"Authorization": f"Bearer {token}"}, timeout=30)
    if ui.status_code >= 400:
        sys.exit(f"Erro {ui.status_code} no userinfo: {ui.text}")
    sub = ui.json().get("sub")
    person_urn = f"urn:li:person:{sub}"

    update_env(ENV_PATH, {
        "LINKEDIN_ACCESS_TOKEN": token,
        "LINKEDIN_PERSON_URN": person_urn,
    })
    print("OK. Token e person URN gravados no .env.")
    print(f"PERSON_URN={person_urn}")
    print(f"Nome: {ui.json().get('name')}")


if __name__ == "__main__":
    main()
