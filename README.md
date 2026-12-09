# Apple Tree Life Cycle Portal

A website about the apple tree: its natural life cycle, the orchard life cycle and the yearly
reproductive cycle. Each stage is described in four dimensions, orchard operations link to trusted
third-party guides, and every reference is cited so you can check it.

**Open it:** https://applelifecycle-3094d65c1fea.herokuapp.com/

---

## Asking questions

1. Open the **Orchard** or **Natural** page.
2. Click **💬 Ask a question** in the left sidebar.
3. The first time, **Settings** opens: paste your **OpenAI API key** and click **Save**.
4. Pick a question from the list, or type your own, and click **Ask**.

Every sentence of the answer has a green **[n]**. Click it to see the passage the sentence came from.

**Settings** (top right of the question window) lets you choose:

| Setting | What it does |
|---|---|
| Answer server address | Leave empty to use the shared server, or paste the address of your own server (below). |
| Answer model + model name | OpenAI (e.g. `gpt-5-mini`) or Anthropic (e.g. `claude-opus-5-5`). |
| OpenAI / Anthropic API key | Your own key, used only for your own questions. |

Settings stay in your browser only. **Forget my keys** deletes them.

---

## Running your own answer server

If the shared server is off, or you want to use your own API key and model, you can run the answer
server on your own computer. It takes four steps.

**You need:** [Docker Desktop](https://www.docker.com/products/docker-desktop/), about 15 GB of free disk,
and an OpenAI API key.

**1. Start Docker Desktop.** Wait until it says *Engine running*.

**2. Open a terminal in this folder and run:**

```bash
cd answer_server
cp .env.example .env
docker compose up --build
```

The first start downloads the knowledge base (about 8 GB) from Hugging Face. This can take a while.
Later starts are quick.

**3. Wait for this message:**

```
 YOUR ANSWER SERVER IS READY
 Easiest: open this link — the portal connects to this computer by itself:
   https://applelifecycle-3094d65c1fea.herokuapp.com/tree_lifecycle?env=orchard&answer_server=https://....trycloudflare.com
```

**4. Open the link.** Click **Settings**, enter your API key and choose a model, click **Save**,
and ask your question.

To stop the server press `Ctrl+C`. To start it again, run `docker compose up`. The address changes
each time, so open the new link it prints.

More detail and troubleshooting: [answer_server/README.md](answer_server/README.md).

### How it fits together

```
Your browser  →  Heroku website  →  Answer server (on your computer)
                                     knowledge base + language model
                                     knowledge base downloaded from Hugging Face
```

The knowledge base is the public Hugging Face dataset
[yacho28/appleKB](https://huggingface.co/datasets/yacho28/appleKB). No account is needed.

---

## Validation

[Validation_Package_20261208](Validation_Package_20261208/README.md) contains the evaluation of the
knowledge base: the benchmark questions and reference answers, what each system was asked, how
answers were scored, and the results for every system. The results table is in its README.

---

## For developers

**Run the website locally** (needs Node and Docker):

```bash
npm install
cp .env.example .env      # already points at the local database
docker compose up -d db   # database (Postgres 15, port 55432)
npm start                 # open http://localhost:3000/tree_lifecycle?env=orchard
```

**Deploy:** Heroku builds the `Dockerfile` (see `heroku.yml`) from the `main` branch. Set
`DATABASE_URL`; leave `PGSSL` unset.

**Shared answer server:** the Heroku setting `APPLEMIND_URL` holds its address. The website only
forwards questions (`app/routes/applemindRoutes.js`) and accepts only `https://….trycloudflare.com`
addresses.

**New knowledge base version:** build it with `tools/build_answer_server_package.py` in the KB
repository (this removes private farm records), upload it with
`hf upload-large-folder yacho28/appleKB --repo-type dataset <folder>`. Users get it by adding
`KB_UPDATE=1` to `answer_server/.env` and starting once.

**Question list:** `app/public/question-set.json`.
