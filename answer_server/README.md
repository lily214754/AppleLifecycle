# Answer server

The answer server answers questions for the Apple Tree Life Cycle website. It runs on your own
computer, uses your own API key, and the website connects to it.

## You need

- **Docker Desktop**: https://www.docker.com/products/docker-desktop/
- **About 15 GB free disk** and 8 GB memory
- **An OpenAI API key** (it runs the search). To have DeepSeek or Opus write the answers, also a DeepSeek or Anthropic key.

You do **not** need a Hugging Face account. The knowledge base downloads by itself.

## Start it (4 steps)

**1. Start Docker Desktop** and wait until it says *Engine running*.

**2. Get this folder.** It is the `answer_server` folder of the website project. Or download only
this folder from Hugging Face:

```bash
pip install -U huggingface_hub
hf download yacho28/appleKB --repo-type dataset --include "deploy/answer_server/*" --local-dir appleKB
cd appleKB/deploy/answer_server
```

**3. In this folder, run:**

```bash
cp .env.example .env
docker compose up --build
```

The first start downloads the knowledge base (about 8 GB). This can take a while; later starts are quick.

**4. When you see `YOUR ANSWER SERVER IS READY`, open the link it prints.** In the question window
click **Settings**, then:

- choose a **Model**: GPT (gpt-5-mini, gpt-4.1-mini, gpt-4o-mini), DeepSeek (deepseek-chat, deepseek-reasoner) or Opus 5.5 — or "Other…" to type a name
  (e.g. `gpt-5-mini` or `claude-opus-5-5`)
- paste your **OpenAI API key**, and your **DeepSeek** or **Anthropic** key if you chose one of those
- click **Save**

Now ask a question. Your keys stay in your browser and are sent only with your own questions.

## Everyday use

| To… | Do this |
|---|---|
| Stop | Press `Ctrl+C`, or run `docker compose down` |
| Start again | `docker compose up`, then open the **new** link (the address changes every start) |
| Connect by hand | Website → **Ask a question** → **Settings** → paste the `https://….trycloudflare.com` address → **Save** |
| Get a new knowledge base version | Add `KB_UPDATE=1` to `.env`, start once, then remove that line |

## Optional settings in `.env`

You can leave `.env` empty. Fill these in only if you want defaults for everyone using your server:

| Setting | Meaning |
|---|---|
| `OPENAI_API_KEY` | Used when a visitor has not entered their own key |
| `ANSWER_PROVIDER` / `ANSWER_MODEL` | Default model, e.g. `openai` / `gpt-5-mini` |
| `ANTHROPIC_API_KEY` / `DEEPSEEK_API_KEY` | Needed if the default provider is `anthropic` / `deepseek` |
| `APPLE_KB_PUBLIC_PASSWORD` | Ask visitors for a password |
| `APPLE_KB_VISITOR_KEYS=0` | Ignore keys typed on the website; use only the ones in `.env` |

Restart after changing `.env`.

## Problems

| You see | Fix |
|---|---|
| `Cannot connect to the Docker daemon` | Docker Desktop is not running. Open it and wait for *Engine running*. |
| `port is already allocated` / `address already in use` (8781) | Another program uses port 8781. In `docker-compose.yml` change `127.0.0.1:8781:8781` to `127.0.0.1:8782:8781`. |
| `Incorrect API key provided` | The API key in Settings (or `.env`) is wrong. |
| Settings says the server did not answer | The server is not running, or it restarted and has a new address. |
| Download fails with `401` | The dataset has been made private. Put a Hugging Face token in `HF_TOKEN` in `.env`. |

## Good to know

- Each question uses a few model calls on your key (about 3 with `gpt-5-mini`).
- The server is only reachable from your computer (`localhost:8781`); the website reaches it through
  a secure Cloudflare link.
- Private farm records are not included.
