# Apple KB answer server: run it on your own computer

The Apple Tree Life Cycle portal answers questions from the Apple knowledge base (KB). The answers are
made by an **answer server**. This folder runs one on **your own computer**, with **your own API key**,
and connects the portal to it.

## What you need

1. **Docker Desktop**: https://www.docker.com/products/docker-desktop/ (start it once after installing,
   and wait until it says *Engine running*).
2. **About 15 GB free disk** (the KB is about 8 GB) and 8 GB RAM.
3. **An API key for the model**: an OpenAI key (always needed, because it is how a question is matched
   to the KB), plus an Anthropic key if you want Claude to write the answers. You can type these into
   the portal's Settings, or put them in `.env`.

The KB is downloaded automatically from the public Hugging Face dataset
[`yacho28/appleKB`](https://huggingface.co/datasets/yacho28/appleKB). No Hugging Face account is needed.

## Steps

```sh
# 1. Get this folder: either from the portal project (AppleLifecycle/answer_server/),
#    or straight from Hugging Face (only the small Docker files, not the KB):
pip install -U "huggingface_hub>=0.34"
hf download yacho28/appleKB --repo-type dataset --include "deploy/answer_server/*" --local-dir appleKB
cd appleKB/deploy/answer_server

# 2. Settings for this computer:
cp .env.example .env          # optional: default API keys and model (see step 4)

# 3. Start. The first start downloads the KB from Hugging Face (about 8 GB, this takes a while):
docker compose up --build
```

When it is ready it prints:

```
 YOUR ANSWER SERVER IS READY
 Easiest: open this link — the portal connects to this computer by itself:
   https://applelifecycle-3094d65c1fea.herokuapp.com/tree_lifecycle?env=orchard&answer_server=https://something-random-words.trycloudflare.com
 Or by hand, in the portal (Heroku website):
   1. Click "Ask a question"   2. Click "Settings"
   3. Paste into "Answer server address": https://something-random-words.trycloudflare.com
   4. Click Save — it should say "Connected to your server."
```

4. **Open that link.** The *Ask a question* window opens and says *Connected to your own answer
   server*. Click **Settings** (top right) and fill in:
   - **Answer model**: OpenAI (GPT) or Anthropic (Claude), and a **model name**
     (e.g. `gpt-5-mini`, `gpt-5`, `claude-opus-5-5`);
   - **OpenAI API key**, and **Anthropic API key** if you chose Claude.

   Click **Save**, then ask. The answer is made on your computer, with your key. Everything in
   Settings is kept only in your browser and sent only with your own questions; **Forget my keys**
   removes the keys. A key typed in Settings is used instead of the one in `.env`.

## Day to day

- Stop: `Ctrl+C` (or `docker compose down`). Start again: `docker compose up`.
  The KB is not downloaded again, but **the address changes on every start**: open the new link it
  prints (or paste the new address into Settings).
- Server-wide defaults instead of Settings: in `.env`, `OPENAI_API_KEY`, `ANSWER_PROVIDER`
  (`openai`/`anthropic`), `ANSWER_MODEL`, `ANTHROPIC_API_KEY`. Restart after changing `.env`.
- New KB version: add `KB_UPDATE=1` to `.env`, start once, then remove the line.
- The server listens only on this computer (`localhost:8781`); the portal reaches it through a
  Cloudflare tunnel. Set `APPLE_KB_PUBLIC_PASSWORD` in `.env` to require a sign-in, or
  `APPLE_KB_VISITOR_KEYS=0` to ignore keys typed in the portal.

## Troubleshooting

- **"port is already allocated" / "address already in use" for 8781**: something else on this computer
  uses port 8781. In `docker-compose.yml` change `127.0.0.1:8781:8781` to e.g. `127.0.0.1:8782:8781`.
- **Download fails with `401` / `Repository not found`**: the dataset has been made private; put a
  Hugging Face Read token in `HF_TOKEN` in `.env`.
- **"Incorrect API key provided"** in an answer: the OpenAI/Anthropic key in Settings (or `.env`) is wrong.
- **Settings says the server did not answer**: the container is not running, or it restarted and the
  address changed.
- **Docker: "Cannot connect to the Docker daemon"**: Docker Desktop is not running; open it and wait
  until it says *Engine running*.

## Good to know

- Each answer makes a few model calls on **your** key (about 3 per question with gpt-5-mini).
- Different models word their answers differently over the same KB.
- Private farm records are not in this package.
