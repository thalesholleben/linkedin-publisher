# Copilot Instructions

Use `AGENTS.md` as the source of truth for repository structure, validation commands,
style rules, and security constraints.

Minimum validation after code changes:

```powershell
python -m py_compile post.py auth.py
```

Never commit `.env`, client secrets, access tokens, refresh tokens, or person-specific
credentials. Only `.env.example` with placeholders belongs in the repository.
