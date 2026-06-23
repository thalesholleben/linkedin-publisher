# LinkedIn Publisher

Create and delete posts on LinkedIn (personal profile) through the Posts API `202506` + Images API.

- Product: "Share on LinkedIn" (`w_member_social`), self-serve.
- Base: `https://api.linkedin.com/rest`

## Tone of voice

Before writing any post, **read `voice.md`** in this folder and follow those guidelines. On
LinkedIn use a slightly more professional register: warm, clear, optimistic, informal yet
professional, no corporate jargon and no em dashes. Always confirm the text with the account
owner before publishing.

**Emoji rule:** at most **1 emoji per post**. Never use 2 or more emojis in the same post
(counts for the whole post, not per line).

## Files

- `post.py`: creates and deletes posts (`create-post`, `delete-post`); handles image upload.
- `auth.py`: OAuth 2.0 3-legged, writes `LINKEDIN_ACCESS_TOKEN` and `LINKEDIN_PERSON_URN` to `.env`.
- `.env.example`: credentials template (client id/secret, token and person URN). Copy to `.env` and fill in. The real `.env` **must not be committed**.
- `voice.md`: tone of voice guidelines.
- `requirements.txt`: `requests`.

## Setup

```powershell
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill it in. With a token (~60 days validity / 5184000s) in
`.env`, just use `post.py` directly.

## Usage

Publish text (limit 3000 characters, accents preserved):

```powershell
python post.py create-post --text "My post with accents: ção, é, ã"
```

Publish with an image (local file, JPG/PNG/GIF):

```powershell
python post.py create-post --text "Check out this chart" --image chart.png
```

Delete:

```powershell
python post.py delete-post --post-urn urn:li:share:7000000000000000000
```

## Emoji and special characters (IMPORTANT)

To keep emojis from coming out broken (e.g. a literal `\U0001F4AA` in the post), **pass the
text from a file**, never via shell escaping:

```powershell
python post.py create-post --text "$(cat post.txt)" --image chart.png
```

`post.py` also has two automatic safeguards:

- **Auto-decode:** if the text arrives with a literal escape (`\U0001F4AA`, `\uXXXX`, `\xXX`),
  it converts it back to the real character before publishing.
- **Emoji fallback:** if the API rejects the post, it automatically retries with the emojis
  removed (accents are preserved) and warns on stderr. The image is sent only once.

## Refresh token (auth.py)

The Redirect URL in the app (linkedin.com/developers/apps, Auth tab) must be exactly
`http://localhost:3000/auth/linkedin/callback` (already in `.env`). Then:

```powershell
python auth.py
```

`auth.py` opens the browser, captures the `code`, exchanges it for a token and writes the token
+ person URN to `.env`. LinkedIn does not grant programmatic refresh for common apps; when the
token expires (60 days) you have to redo this flow.

## Limits and notes

- Text: maximum 3000 characters.
- Posting to a Company Page requires `w_organization_social` (Community Management API, with
  approval). This skill only covers the personal profile.
- Share on LinkedIn rate limit: 150 requests/day per member.

## Security

Do not expose the contents of `.env` in answers, logs or commits. See [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE). © 2026 Thales Gomes.
