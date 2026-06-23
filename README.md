# LinkedIn Publisher

Publica e deleta posts no LinkedIn (perfil pessoal) via Posts API `202506` + Images API.

- Produto: "Share on LinkedIn" (`w_member_social`), self-serve.
- Base: `https://api.linkedin.com/rest`

## Tom de voz

Antes de redigir qualquer post, **leia o `tom-voz.md`** desta pasta e siga aquelas diretrizes.
No LinkedIn use o registro mais "arrumado": caloroso, didático, otimista, informal-profissional,
sem corporativês e sem travessão. Sempre confirme o texto com a pessoa dona da conta antes de
publicar.

**Regra de emoji:** no máximo **1 emoji por publicação**. Nunca usar 2 ou mais emojis na
mesma publicação (vale o post inteiro, não por linha).

## Arquivos

- `post.py`: cria e deleta posts (`create-post`, `delete-post`); faz upload de imagem.
- `auth.py`: OAuth 2.0 3-legged, grava `LINKEDIN_ACCESS_TOKEN` e `LINKEDIN_PERSON_URN` no `.env`.
- `.env.example`: modelo das credenciais (client id/secret, token e person URN). Copie para `.env` e preencha. O `.env` real **não deve ser commitado**.
- `tom-voz.md`: diretrizes de tom de voz.
- `requirements.txt`: `requests`.

## Setup

```powershell
pip install -r requirements.txt
```

Copie o `.env.example` para `.env` e preencha. Com um token (validade ~60 dias / 5184000s) no
`.env`, basta usar o `post.py` direto.

## Uso

Publicar texto (limite 3000 caracteres, acentos preservados):

```powershell
python post.py create-post --text "Meu post com acento: ção, é, ã"
```

Publicar com imagem (arquivo local, JPG/PNG/GIF):

```powershell
python post.py create-post --text "Olha esse gráfico" --image grafico.png
```

Deletar:

```powershell
python post.py delete-post --post-urn urn:li:share:7000000000000000000
```

## Emoji e caracteres especiais (IMPORTANTE)

Para evitar que o emoji saia quebrado (ex.: `\U0001F4AA` literal no post), **passe o texto
por arquivo**, nunca com escape de shell:

```powershell
python post.py create-post --text "$(cat post.txt)" --image grafico.png
```

O `post.py` ainda tem duas proteções automáticas:

- **Auto-decode:** se o texto chegar com escape literal (`\U0001F4AA`, `\uXXXX`, `\xXX`),
  ele converte de volta pro caractere real antes de publicar.
- **Fallback sem emoji:** se a API recusar o post, ele tenta de novo automaticamente removendo
  os emojis (acentos são preservados) e avisa no stderr. A imagem só é enviada uma vez.

## Renovar token (auth.py)

A Redirect URL no app (linkedin.com/developers/apps, aba Auth) precisa ser exatamente
`http://localhost:3000/auth/linkedin/callback` (já está no `.env`). Então:

```powershell
python auth.py
```

O `auth.py` abre o navegador, captura o `code`, troca por token e grava token + person URN
no `.env`. O LinkedIn não libera refresh programático para apps comuns; quando o token expira
(60 dias) é preciso refazer esse fluxo.

## Limites e observações

- Texto: máximo 3000 caracteres.
- Publicar em Company Page exige `w_organization_social` (Community Management API, com
  aprovação). Esta skill cobre só o perfil pessoal.
- Rate limit Share on LinkedIn: 150 req/dia por membro.

## Segurança

Não exponha o conteúdo do `.env` em respostas, logs ou commits. Veja [SECURITY.md](SECURITY.md).

## Licença

[MIT](LICENSE). © 2026 Thales Gomes.
