# Apple KB answer server — run it on your own computer

The Digital Apple Tree Life Cycle portal answers questions from the Apple knowledge base (KB).
Saved answers for the 200-question set work any time. To ask **new** questions you need an answer
server; this folder runs one on **your own computer**, with **your own API key**, and connects the
portal to it.

在自己电脑上运行答案服务器：取得 Hugging Face 权限 → 装 Docker → 填 `.env`（只需 HF token）→
`docker compose up --build` → 打开它打印的链接 → 在网页 Settings 填自己的 API key 和模型。

## What you need

1. **Docker Desktop** — https://www.docker.com/products/docker-desktop/ (start it once after installing).
2. **About 15 GB free disk** (the KB is ~8 GB) and 8 GB RAM.
3. **Access to the KB on Hugging Face.** The KB is the private dataset **`yacho28/appleKB`**.
   - Create a free account at huggingface.co and ask the owner to give you access.
   - Then make a **Read** token: huggingface.co → Settings → Access Tokens → *Create new token* →
     *Read*. It starts with `hf_`.
4. **An API key for the model** — an OpenAI key (needed in any case: it is how a question is matched to
   the KB), plus an Anthropic key if you want Claude to write the answers. You can type these into the
   portal's Settings, or put them in `.env`.

## Steps

```sh
# 1. Get this folder — either from the portal project (AppleLifecycle/answer_server/),
#    or straight from Hugging Face (only the small Docker files, not the KB):
pip install -U "huggingface_hub>=0.34"
hf auth login                               # paste your Read token
hf download yacho28/appleKB --repo-type dataset --include "deploy/answer_server/*" --local-dir appleKB
cd appleKB/deploy/answer_server

# 2. Settings for this computer:
cp .env.example .env          # open .env and put your Hugging Face token in HF_TOKEN
                              # (OPENAI_API_KEY etc. are optional here — see step 4)

# 3. Start. The first start downloads the KB from Hugging Face (~8 GB — this takes a while):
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
   - **Answer model** — OpenAI (GPT) or Anthropic (Claude), and a **model name**
     (e.g. `gpt-5-mini`, `gpt-5`, `claude-opus-5-5`);
   - **OpenAI API key** — and **Anthropic API key** if you chose Claude.

   Click **Save**, then ask. The answer is made on your computer, with your key. Everything in
   Settings is kept only in your browser and sent only with your own questions; **Forget my keys**
   removes the keys. A key typed in Settings is used instead of the one in `.env`.

## Day to day

- Stop: `Ctrl+C` (or `docker compose down`). Start again: `docker compose up`.
  The KB is not downloaded again, but **the address changes on every start** — open the new link it
  prints (or paste the new address into Settings).
- Server-wide defaults instead of Settings: in `.env`, `OPENAI_API_KEY`, `ANSWER_PROVIDER`
  (`openai`/`anthropic`), `ANSWER_MODEL`, `ANTHROPIC_API_KEY`. Restart after changing `.env`.
- New KB version: add `KB_UPDATE=1` to `.env`, start once, then remove the line.
- The server listens only on this computer (`localhost:8781`); the portal reaches it through a
  Cloudflare tunnel. Set `APPLE_KB_PUBLIC_PASSWORD` in `.env` to require a sign-in, or
  `APPLE_KB_VISITOR_KEYS=0` to ignore keys typed in the portal.

## Troubleshooting

- **`401` / `Repository not found` while downloading** — your Hugging Face account does not have access to
  `yacho28/appleKB` yet, or `HF_TOKEN` in `.env` is wrong.
- **"Incorrect API key provided"** in an answer — the OpenAI/Anthropic key in Settings (or `.env`) is wrong.
- **Settings says the server did not answer** — the container is not running, or it restarted and the
  address changed.
- **Docker: "Cannot connect to the Docker daemon"** — Docker Desktop is not running; open it and wait
  until it says *Engine running*.

## Good to know

- Each answer makes a few model calls on **your** key (about 3 per question with gpt-5-mini).
- Answers written by another model (e.g. GPT) are worded differently from the portal's saved answers,
  which were written by Claude Opus 5.5 over the same KB.
- The KB contains verbatim text from its sources: do not re-publish the downloaded files.
- Private farm records are not in this package.
