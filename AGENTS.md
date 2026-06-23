# AGENTS.md

Operational guide for any coding agent working in this repository. Short and stable.

## What it is

A Python CLI that creates and deletes posts on LinkedIn (personal profile) through the Posts API
(`202506`) and Images API. A single script (`post.py`) with subcommands, plus an OAuth helper
(`auth.py`).

## Layout

- `post.py`: entrypoint. Subcommands `create-post`, `delete-post`. With `--image` it uploads the image and attaches it to the post.
- `auth.py`: OAuth 2.0 3-legged, writes `LINKEDIN_ACCESS_TOKEN` and `LINKEDIN_PERSON_URN` to `.env`.
- `.env.example`: credentials template (client id/secret, token, person URN). Copy to `.env` and fill in. The real `.env` is never committed.
- `voice.md`: tone of voice guidelines for writing posts.
- `SKILL.md`: skill manifest (use by agents).
- `requirements.txt`: dependency (`requests`).

## Setup and run

```
pip install -r requirements.txt
cp .env.example .env   # fill in credentials
python post.py create-post --text "..."
```

## Rules (do not break)

- Never commit `.env`, tokens, secrets or refresh tokens. Only `.env.example` with placeholders.
- Do not print the contents of `.env` in logs or output.
- Post text follows `voice.md`: no em dashes, at most 1 emoji per post.
- Do not add heavy dependencies; the project uses only `requests`.
- User-facing strings and comments in `post.py`/`auth.py` are in Portuguese by design; keep them in Portuguese unless asked otherwise.

## Validation

- `python -m py_compile post.py auth.py` to check syntax.
- Test with a test account before publishing for real.
