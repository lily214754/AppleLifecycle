#!/bin/sh
# Container start: download the KB once, start the answer server, open a tunnel, print the address
# to paste into the portal's "Ask a question" settings.
set -eu
KB="${KB_DIR:-/kb}"
PORT="${PORT:-8781}"

say() { printf '\n==> %s\n' "$*"; }
if [ -z "${OPENAI_API_KEY:-}" ]; then
  echo "Note: no OPENAI_API_KEY in .env — every asker must enter their own key in the portal's Settings."
fi
if [ "${ANSWER_PROVIDER:-openai}" = "anthropic" ] && [ -z "${ANTHROPIC_API_KEY:-}" ]; then
  echo "ANSWER_PROVIDER=anthropic but ANTHROPIC_API_KEY is missing in .env"; exit 1
fi

# 1. The KB (~8 GB). Downloaded once into the kb volume; resumes if interrupted.
if [ ! -f "$KB/.download_complete" ] || [ "${KB_UPDATE:-0}" = "1" ]; then
  [ -n "${HF_TOKEN:-}" ] || unset HF_TOKEN   # the dataset is public; a token is only needed if it is made private again
  say "Downloading the KB from huggingface.co/datasets/$HF_REPO into the kb volume (~8 GB, first time only)…"
  hf download "$HF_REPO" --repo-type dataset --local-dir "$KB"
  rm -f "$KB/.kb_prepared.json"          # fresh files carry the placeholder again
  date > "$KB/.download_complete"
fi
# The answer-server code (small) is refreshed on every start, so a fix reaches computers that downloaded the
# KB earlier without the 8 GB download again. A refreshed file may carry the placeholder again: fill it in.
if [ "${CODE_UPDATE:-1}" = "1" ]; then
  [ -n "${HF_TOKEN:-}" ] || unset HF_TOKEN
  hf download "$HF_REPO" --repo-type dataset --local-dir "$KB" --include "apple_kb_structured_rag/rag/*.py" >/dev/null 2>&1 \
    && python3 - "$KB" <<'EOF' || echo "Note: could not refresh the answer-server code; using the copy already here."
import sys, pathlib
root = pathlib.Path(sys.argv[1]).resolve()
for p in (root / "apple_kb_structured_rag" / "rag").glob("*.py"):
    b = p.read_bytes()
    if b"__KB_ROOT__" in b: p.write_bytes(b.replace(b"__KB_ROOT__", str(root).encode()))
EOF
fi
python3 /opt/answer/prepare_kb.py "$KB"

# 2. The answer server.
IDX=$(python3 -c "import json;print(json.load(open('$KB/PACKAGE_MANIFEST.json'))['index'])")
DIR=$(python3 -c "import json;print(json.load(open('$KB/PACKAGE_MANIFEST.json'))['directory'])")
export APPLE_KB_INDEX="$KB/$IDX" APPLE_KB_KNOWLEDGE_DIRECTORY="$KB/$DIR" \
       APPLE_KB_FRAGMENTS="$KB/corpus/fragments" APPLE_KB_CLAIMS="$KB/corpus/claims" \
       APPLE_KB_REGISTRATIONS="$KB/corpus/registrations/registrations.jsonl" \
       APPLE_KB_STRATEGIES="$KB/corpus/strategies/strategies.jsonl" \
       APPLE_KB_RESIDUES="$KB/corpus/residues/residues.jsonl" \
       APPLE_KB_EMBED_PROVIDER=openai APPLE_KB_EMBED_MODEL=text-embedding-3-large \
       APPLE_KB_SEMANTIC_REVIEW=command APPLE_KB_SOURCE_GRAPH_LANE=1 APPLE_KB_SOURCE_GRAPH_ANALYSIS=1 \
       APPLE_KB_CONCEPT_GRAPH_LANE=1 \
       APPLE_KB_PUBLIC=1 APPLE_KB_FARM_LANE=0 APPLE_KB_CONVERSATIONS="$KB/.conversations" \
       APPLE_KB_PUBLIC_PASSWORD="${APPLE_KB_PUBLIC_PASSWORD:-}" \
       APPLE_KB_VISITOR_KEYS="${APPLE_KB_VISITOR_KEYS:-1}" \
       PATH="/opt/answer/public_serve/bin:$PATH"
mkdir -p "$KB/.conversations"
say "Starting the answer server (model: ${ANSWER_PROVIDER:-openai} / ${ANSWER_MODEL:-default})…"
cd "$KB/apple_kb_structured_rag"
python3 -u -m rag.serve --host 0.0.0.0 --port "$PORT" &
SERVER=$!
i=0; until curl -s -o /dev/null "http://127.0.0.1:$PORT/"; do
  i=$((i+1)); kill -0 $SERVER 2>/dev/null || { echo "answer server exited — see the lines above"; exit 1; }
  [ $i -gt 300 ] && { echo "answer server did not start"; exit 1; }; sleep 2
done
say "Answer server is up on this computer: http://localhost:$PORT"

# 3. The tunnel, so the portal (Heroku) can reach this computer.
if [ "${TUNNEL:-on}" != "off" ]; then
  # Cloudflare sometimes refuses a new free tunnel for a while (status 429); try again with a growing wait.
  URL=""; try=1
  while [ -z "$URL" ] && [ $try -le 6 ]; do
    : > /tmp/tunnel.log
    cloudflared tunnel --no-autoupdate --url "http://127.0.0.1:$PORT" > /tmp/tunnel.log 2>&1 &
    TPID=$!; i=0
    while [ -z "$URL" ] && [ $i -lt 45 ] && kill -0 $TPID 2>/dev/null; do
      URL=$(grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' /tmp/tunnel.log 2>/dev/null | head -1 || true); i=$((i+1)); sleep 1
    done
    if [ -z "$URL" ]; then
      kill $TPID 2>/dev/null || true
      wait_s=$((try * 30))
      say "Cloudflare did not give a tunnel yet (attempt $try of 6); trying again in $wait_s s…"
      sleep $wait_s; try=$((try+1))
    fi
  done
  if [ -n "$URL" ]; then
    PORTAL="https://applelifecycle-3094d65c1fea.herokuapp.com/tree_lifecycle?env=orchard"
    printf '\n================================================================\n'
    printf ' YOUR ANSWER SERVER IS READY\n\n'
    printf ' Easiest: open this link — the portal connects to this computer by itself:\n\n'
    printf '   %s&answer_server=%s\n\n' "$PORTAL" "$URL"
    printf ' Or by hand, in the portal (Heroku website):\n'
    printf '   1. Click "Ask a question" in the left sidebar\n'
    printf '   2. Click "Settings" (top right of the window)\n'
    printf '   3. Paste into "Answer server address":\n\n'
    printf '        %s\n\n' "$URL"
    printf '   4. Click Save — it should say "Connected to your server."\n\n'
    printf ' This address changes every time this container restarts.\n'
    printf ' Keep this window open; Ctrl+C stops the server.\n'
    printf '================================================================\n\n'
  else
    echo "Tunnel did not start (see /tmp/tunnel.log); the server still works at http://localhost:$PORT"
  fi
fi
wait $SERVER
