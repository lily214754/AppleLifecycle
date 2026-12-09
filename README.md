# Apple Tree Life Cycle Portal

The **Apple Tree Life Cycle Portal** hosts the natural life cycle, the orchard life cycle and the annual reproductive cycle. Stage and sub-stage characteristics are structured according to four dimensions. For orchard management operations, the portal integrates links to a list of relevant third-party databases and guidelines. For apple tree research, all references used throughout the life cycle are cited and traceable within the portal for further exploration and validation.

🔗 [https://applelifecycle-3094d65c1fea.herokuapp.com/](https://applelifecycle-3094d65c1fea.herokuapp.com/)



## Ask a question (answers from the Apple knowledge base)

On the Orchard and Natural pages, the left sidebar has an **💬 Ask a question** button. It opens a window
where anyone can pick a question from the question set or type their own, and get an answer whose every
sentence is linked to the source passage it came from (click a green **[n]**).

Answers come from an **answer server**: the knowledge base (KB) plus a language model. **Settings** (top
right of the window) holds everything a visitor can change, kept only in their own browser:

- **Answer server address**: empty means the shared server; or the `https://….trycloudflare.com` address
  printed by your own answer server (see below).
- **Answer model** (OpenAI or Anthropic) and **model name** (e.g. `gpt-5-mini`, `claude-opus-5-5`).
- **OpenAI API key** and **Anthropic API key**, used only for that visitor's own questions.
  *Forget my keys* removes them.

### How the pieces connect

```
browser ──► Heroku portal (this app) ──/api/applemind/*──► answer server (KB + model)
                                     forwards the question       runs on someone's own computer,
                                     (and the visitor's keys)    reached through a Cloudflare tunnel
                                                                   ▲
                                                 KB downloaded once from Hugging Face
                                                 (dataset yacho28/appleKB)
```

The KB is about 8 GB and cannot live on Heroku, so Heroku only forwards. `app/routes/applemindRoutes.js`
sends a question to the address in the visitor's Settings, or to the Heroku config var `APPLEMIND_URL`
(the shared server). Only `https://*.trycloudflare.com` addresses are accepted.

## Run your own answer server (Docker + Hugging Face)

Everything is in [`answer_server/`](answer_server/README.md). In short:

1. Install and start **Docker Desktop**.
2. From this folder:
   ```bash
   cd answer_server
   cp .env.example .env        # optional: put default API keys here
   docker compose up --build   # first start downloads the KB (~8 GB) from Hugging Face
   ```
3. When it prints **YOUR ANSWER SERVER IS READY**, open the link it prints. The portal connects to
   your computer by itself. Enter your API key and model under **Settings** if they are not in `.env`.

The KB is the Hugging Face dataset [`yacho28/appleKB`](https://huggingface.co/datasets/yacho28/appleKB).
No Hugging Face account is needed to download it.

### For the maintainer

- **Shared server:** the portal's default answer server is the Heroku config var `APPLEMIND_URL`
  (`heroku config:get APPLEMIND_URL -a applelifecycle`).
- **Publishing a new KB version:** in the KB repository, run `tools/build_answer_server_package.py`
  (it removes private farm records and checks the result), then
  `hf upload-large-folder yacho28/appleKB --repo-type dataset <package folder>`. Users pick it up with
  `KB_UPDATE=1` in their `.env`.
- **Question set:** `app/public/question-set.json`.

## Validation

[`Validation_Package_20261208/`](Validation_Package_20261208/README.md) holds the evaluation of the
Lifecycle KB: the KB export the "+ Lifecycle KB" systems retrieved from, the eApples benchmark
(questions, reference answers, ground-truth claims), each system's prompts and run records, the metrics
(FC / SS / ACC) with scoring code, and per-question results for every system. Its README has the results
table.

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
