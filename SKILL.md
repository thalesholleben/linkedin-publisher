---
name: linkedin-publisher
description: Create and delete posts on LinkedIn (personal profile) through the Posts API 202506 + Images API, with text or a local image. Use when the user asks to post, publish or delete a LinkedIn post. Includes auth.py to refresh the OAuth token.
---

# LinkedIn Publisher

Skill to publish on LinkedIn (personal profile) through the official Posts API using the
`post.py` in this folder. OAuth 2.0 credentials live in `.env` next to the scripts (copy
`.env.example` to `.env` and fill it in). Details in the [README.md](README.md).

## Tone of voice (IMPORTANT)

Before writing any post, read [voice.md](voice.md) in this folder and follow those guidelines.
On LinkedIn use a slightly more professional register: warm, clear, optimistic, no corporate
jargon and no em dashes. Confirm the final text with the account owner before publishing.

**Emoji rule:** at most **1 emoji per post**. Never use 2 or more emojis in the same post
(counts for the whole post, not per line).

## Prerequisite (one time)

```powershell
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill it in. With a valid token (~60 days) in `.env`, just use
`post.py` directly. If it expires, run `python auth.py`.

## Publish text

With emoji/special characters, pass the text from a file (never a shell escape like
`$'\U0001f4aa'`, which comes out broken):

```powershell
python post.py create-post --text "$(cat post.txt)"
```

Without emoji, you can pass it inline:

```powershell
python post.py create-post --text "My post with accents: ção, é, ã"
```

Limit: 3000 characters. The script auto-decodes literal escapes and, if the API rejects it,
republishes without emoji automatically.

## Publish with an image (local file)

```powershell
python post.py create-post --text "Check out this chart" --image chart.png
```

## Delete a post

```powershell
python post.py delete-post --post-urn urn:li:share:7000000000000000000
```

## Notes

- Run the commands from the skill folder (the `.env` is read next to the script).
- The token expires in ~60 days; programmatic refresh is not granted, so renew with `auth.py`.
- Do not expose the contents of `.env` in answers or commits.
