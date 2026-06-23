#!/usr/bin/env python3
"""
Publica no LinkedIn (perfil pessoal) via Posts API 202506 + Images API.

Modos:
  create-post --text "..."                     post de texto
  create-post --text "..." --image foto.png    post com imagem (upload + post)
  delete-post --post-urn urn:li:share:123       apaga um post

Uso:
  python post.py create-post --text "Meu post com acento: ção, é, ã"
  python post.py create-post --text "Olha essa imagem" --image grafico.png
  python post.py delete-post --post-urn urn:li:share:7000000000000000000

Pre-requisito: rodar antes `python auth.py` para preencher o token no .env.
Requer: requests  (pip install -r requirements.txt)
"""
import argparse
import re
import sys
import urllib.parse
from pathlib import Path

import requests

# Console do Windows e cp1252; forca UTF-8 pra nao quebrar ao imprimir emoji/acentos.
for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, "reconfigure"):
        stream.reconfigure(encoding="utf-8")

REST_BASE = "https://api.linkedin.com/rest"


_ESCAPE_RE = re.compile(r"\\U[0-9a-fA-F]{8}|\\u[0-9a-fA-F]{4}|\\x[0-9a-fA-F]{2}")
_EMOJI_RE = re.compile(
    "["
    "\U0001F000-\U0001FAFF"   # emojis e pictogramas suplementares
    "\U00002600-\U000027BF"   # simbolos diversos e dingbats
    "\U00002B00-\U00002BFF"   # setas e simbolos
    "\U0001F1E6-\U0001F1FF"   # bandeiras (regional indicators)
    "\U0000FE00-\U0000FE0F"   # variation selectors
    "\U0000200D"              # zero width joiner
    "]+"
)


def decode_literal_escapes(text: str) -> str:
    """Se o shell passou um emoji como escape literal (ex: \\U0001F4AA), converte de
    volta pro caractere real, pra nao publicar o codigo cru no lugar do emoji."""
    def repl(match):
        token = match.group(0)
        try:
            return token.encode("ascii").decode("unicode_escape")
        except Exception:
            return token
    return _ESCAPE_RE.sub(repl, text)


def strip_emoji(text: str) -> str:
    """Remove emojis/simbolos (preserva acentos). Fallback quando a API recusa o post."""
    cleaned = _EMOJI_RE.sub("", text)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    return cleaned.strip()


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


def headers(env: dict) -> dict:
    token = env.get("LINKEDIN_ACCESS_TOKEN")
    if not token:
        sys.exit("Falta LINKEDIN_ACCESS_TOKEN no .env (rode auth.py primeiro).")
    return {
        "Authorization": f"Bearer {token}",
        "LinkedIn-Version": env.get("LINKEDIN_VERSION", "202506"),
        "X-Restli-Protocol-Version": "2.0.0",
        "Content-Type": "application/json",
    }


def author_urn(env: dict) -> str:
    urn = env.get("LINKEDIN_PERSON_URN")
    if not urn:
        sys.exit("Falta LINKEDIN_PERSON_URN no .env (rode auth.py primeiro).")
    return urn


def upload_image(env: dict, image_path: Path) -> str:
    """Faz o upload de uma imagem e retorna o urn:li:image:..."""
    if not image_path.exists():
        sys.exit(f"Imagem nao encontrada: {image_path}")
    h = headers(env)
    owner = author_urn(env)

    init = requests.post(
        f"{REST_BASE}/images?action=initializeUpload",
        headers=h,
        json={"initializeUploadRequest": {"owner": owner}},
        timeout=30,
    )
    if init.status_code >= 400:
        sys.exit(f"Erro {init.status_code} no initializeUpload: {init.text}")
    value = init.json()["value"]
    upload_url = value["uploadUrl"]
    image_urn = value["image"]

    put = requests.put(
        upload_url,
        headers={"Authorization": h["Authorization"]},
        data=image_path.read_bytes(),
        timeout=120,
    )
    if put.status_code >= 400:
        sys.exit(f"Erro {put.status_code} no upload do binario: {put.text}")
    return image_urn


def create_post(env: dict, text: str, image: str | None) -> None:
    text = decode_literal_escapes(text)
    h = headers(env)
    image_urn = upload_image(env, Path(image)) if image else None

    def build(t: str) -> dict:
        body = {
            "author": author_urn(env),
            "commentary": t,
            "visibility": "PUBLIC",
            "distribution": {
                "feedDistribution": "MAIN_FEED",
                "targetEntities": [],
                "thirdPartyDistributionChannels": [],
            },
            "lifecycleState": "PUBLISHED",
            "isReshareDisabledByAuthor": False,
        }
        if image_urn:
            body["content"] = {"media": {"id": image_urn, "title": Path(image).stem}}
        return body

    resp = requests.post(f"{REST_BASE}/posts", headers=h, json=build(text), timeout=60)
    if resp.status_code not in (200, 201):
        # Fallback: tenta de novo sem emoji pra nao falhar/sair quebrado.
        fallback = strip_emoji(text)
        if fallback and fallback != text:
            print(f"Aviso: erro {resp.status_code} ao publicar. Tentando sem emoji...", file=sys.stderr)
            resp = requests.post(f"{REST_BASE}/posts", headers=h, json=build(fallback), timeout=60)
        if resp.status_code not in (200, 201):
            sys.exit(f"Erro {resp.status_code}: {resp.text}")
    post_urn = resp.headers.get("x-restli-id", "(sem x-restli-id)")
    print(f"Publicado. urn={post_urn}")


def delete_post(env: dict, post_urn: str) -> None:
    h = headers(env)
    encoded = urllib.parse.quote(post_urn, safe="")
    resp = requests.delete(f"{REST_BASE}/posts/{encoded}", headers=h, timeout=30)
    if resp.status_code not in (200, 204):
        sys.exit(f"Erro {resp.status_code}: {resp.text}")
    print(f"Deletado urn={post_urn}")


def main() -> None:
    parser = argparse.ArgumentParser(description="LinkedIn Posts API (perfil pessoal)")
    sub = parser.add_subparsers(dest="mode", required=True)

    p_create = sub.add_parser("create-post")
    p_create.add_argument("--text", required=True)
    p_create.add_argument("--image", default=None, help="caminho de uma imagem (opcional)")

    p_delete = sub.add_parser("delete-post")
    p_delete.add_argument("--post-urn", required=True)

    args = parser.parse_args()
    env = load_env(Path(__file__).resolve().parent / ".env")

    if args.mode == "create-post":
        create_post(env, args.text, args.image)
    elif args.mode == "delete-post":
        delete_post(env, args.post_urn)


if __name__ == "__main__":
    main()
