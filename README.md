# Apple Tree Life Cycle Portal

The **Apple Tree Life Cycle Portal** hosts the natural life cycle, the orchard life cycle and the annual reproductive cycle. Stage and sub-stage characteristics are structured according to four dimensions. For orchard management operations, the portal integrates links to a list of relevant third-party databases and guidelines. For apple tree research, all references used throughout the life cycle are cited and traceable within the portal for further exploration and validation.

🔗 [https://applelifecycle-3094d65c1fea.herokuapp.com/](https://applelifecycle-3094d65c1fea.herokuapp.com/)



## Ask a question (answers from the Apple knowledge base)

On the Orchard and Natural pages, the left sidebar has an **💬 Ask a question** button. It opens a window
where anyone can ask an apple-orchard question and get an answer whose every sentence is linked to the
source passage it came from (click a green **[n]**).

网页左侧 **Ask a question**：可直接问问题；题库里的 200 题有现成答案；新问题由「答案服务器」现场回答；
Settings 里可以填自己的服务器地址、模型和 API key（只存在自己的浏览器里）。

| What you ask | Where the answer comes from | Needs |
|---|---|---|
| A question from the dropdown (the 200-question set) | **Saved answer**, shown instantly — written by Claude Opus 5.5 over the KB (`app/public/saved-answers/`) | nothing; works even when no answer server is on |
| Any other question | An **answer server** (the KB + a language model), live, ~1–3 minutes | an answer server that is switched on |

**Settings** (top right of the window), all kept only in the visitor's own browser:

- **Answer server address** — empty = the shared server; or the `https://….trycloudflare.com` address
  printed by your own answer server (see below).
- **Answer model** (OpenAI / Anthropic) and **model name** (e.g. `gpt-5-mini`, `claude-opus-5-5`).
- **OpenAI API key** / **Anthropic API key** — used only for your own questions. *Forget my keys* removes them.

### How the pieces connect

```
browser ──► Heroku portal (this app) ──/api/applemind/*──► answer server (KB + model)
                                     forwards the question       runs on someone's own computer,
                                     (and the visitor's keys)    reached through a Cloudflare tunnel
                                                                   ▲
                                                 KB downloaded once from Hugging Face
                                                 (private dataset yacho28/appleKB)
```

The KB is ~8 GB and cannot live on Heroku, so Heroku only forwards. `app/routes/applemindRoutes.js`
sends a question to the address in the visitor's Settings, or to the Heroku config var `APPLEMIND_URL`
(the shared server). Only `https://*.trycloudflare.com` addresses are accepted.

## Run your own answer server (Docker + Hugging Face)

Everything is in [`answer_server/`](answer_server/README.md). In short:

1. **Get access to the KB on Hugging Face.** The KB is the private dataset
   **`yacho28/appleKB`**. Ask the owner for access, then create a **Read** token at
   huggingface.co → Settings → Access Tokens.
2. Install and start **Docker Desktop**.
3. From this folder:
   ```bash
   cd answer_server
   cp .env.example .env        # put your Hugging Face token in HF_TOKEN (OPENAI_API_KEY is optional)
   docker compose up --build   # first start downloads the KB (~8 GB) from Hugging Face
   ```
4. When it prints **YOUR ANSWER SERVER IS READY**, open the link it prints — the portal connects to
   your computer by itself — and enter your API key under **Settings** if you did not put one in `.env`.

### For the owner

- **Giving someone access to the KB:** a private dataset under a personal account is visible to its
  owner only (others get *404 Repo not found*), and Hugging Face offers no per-person sharing for it.
  Two ways: (a) create a Hugging Face **organization**, move the dataset there and add people as
  members with a read role; or (b) make the dataset **gated with manual approval** — the dataset page is
  visible, but its files download only for people you approve (Settings → access requests; you can also
  grant a named user directly). Never share your own token.
- **Shared server:** the portal's default answer server is the one in the Heroku config var
  `APPLEMIND_URL` (`heroku config:get APPLEMIND_URL -a applelifecycle`).
- **Publishing a new KB version:** in the KB repository, run
  `tools/build_answer_server_package.py` (it removes private farm records and checks the result), then
  `hf upload-large-folder yacho28/appleKB --repo-type dataset <package folder>`. Users pick it up with
  `KB_UPDATE=1` in their `.env`.
- **Saved answers:** `app/public/saved-answers/` (one JSON per question + `index.json`) and the question
  list `app/public/question-set.json`.

## Run locally

Requires Node and Docker.

```bash
npm install
cp .env.example .env      # already points at the local container
docker compose up -d db   # Postgres 15 on port 55432
npm start                 # http://localhost:3000/tree_lifecycle?env=orchard
```

Or `docker compose up` to run the app in a container too.

## Deploy

Heroku container stack, built from `Dockerfile` via `heroku.yml`, deployed from `main`. Set `DATABASE_URL` and leave `PGSSL` unset. The server binds its port before running the SQL sequence, so a slow rebuild cannot cause a boot timeout.
