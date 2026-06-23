---
name: linkedin-publisher
description: Publica e deleta posts no LinkedIn (perfil pessoal) via Posts API 202506 + Images API, com texto ou imagem local. Use quando o usuário pedir para postar, publicar ou apagar uma publicação no LinkedIn. Inclui auth.py para renovar o token OAuth.
---

# LinkedIn Publisher

Skill para publicar no LinkedIn (perfil pessoal) via Posts API oficial usando o `post.py`
desta pasta. Credenciais OAuth 2.0 no `.env` ao lado dos scripts (copie o `.env.example` para
`.env` e preencha). Detalhes no [README.md](README.md).

## Tom de voz (IMPORTANTE)

Antes de escrever qualquer post, leia o [tom-voz.md](tom-voz.md) desta pasta e siga aquelas
diretrizes. No LinkedIn use um registro um pouco mais profissional: caloroso, didático,
otimista, sem corporativês e sem travessão. Confirme o texto final com a pessoa dona da conta
antes de publicar.

**Regra de emoji:** no máximo **1 emoji por publicação**. Nunca usar 2 ou mais emojis na
mesma publicação (vale o post inteiro, não por linha).

## Pré-requisito (uma vez)

```powershell
pip install -r requirements.txt
```

Copie o `.env.example` para `.env` e preencha. Com um token válido (~60 dias) no `.env`, basta
usar o `post.py` direto. Se expirar, rode `python auth.py`.

## Publicar texto

Com emoji/caracteres especiais, passe o texto por arquivo (nunca escape de shell tipo
`$'\U0001f4aa'`, que sai quebrado):

```powershell
python post.py create-post --text "$(cat post.txt)"
```

Sem emoji, pode passar inline:

```powershell
python post.py create-post --text "Meu post com acento: ção, é, ã"
```

Limite: 3000 caracteres. O script auto-decodifica escapes literais e, se a API recusar,
republica sem emoji automaticamente.

## Publicar com imagem (arquivo local)

```powershell
python post.py create-post --text "Olha esse gráfico" --image grafico.png
```

## Deletar post

```powershell
python post.py delete-post --post-urn urn:li:share:7000000000000000000
```

## Notas

- Rode os comandos a partir da pasta da skill (o `.env` é lido ao lado do script).
- Token expira em ~60 dias; refresh programático não é liberado, então renove com `auth.py`.
- Não exponha o conteúdo do `.env` em respostas nem em commits.
