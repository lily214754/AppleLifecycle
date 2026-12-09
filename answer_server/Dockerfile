# Apple KB answer server — runs on YOUR computer with YOUR API key, and connects to the
# Digital Apple Tree Life Cycle portal (Heroku) through a free Cloudflare tunnel.
# See README.md. Nothing in this image is secret: the KB is downloaded at first start with your
# Hugging Face token, and your API keys are passed in from .env at run time.
FROM python:3.13-slim

ARG TARGETARCH
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl \
 && rm -rf /var/lib/apt/lists/* \
 && curl -fsSL -o /usr/local/bin/cloudflared \
      "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-${TARGETARCH:-amd64}" \
 && chmod +x /usr/local/bin/cloudflared

# The answer code is standard-library Python plus these (measured: numpy, PyYAML, jsonschema).
RUN pip install --no-cache-dir numpy pyyaml jsonschema "huggingface_hub>=0.34"

# Every `claude -p` the answer chain makes is sent to OpenAI/Anthropic with your key instead.
# The folder name must contain public_serve/bin: the server refuses to start in public mode otherwise.
COPY claude_api_shim.py /opt/answer/public_serve/bin/claude
COPY prepare_kb.py start.sh /opt/answer/
RUN chmod +x /opt/answer/public_serve/bin/claude /opt/answer/start.sh

ENV KB_DIR=/kb \
    HF_REPO=yacho28/appleKB \
    PORT=8781 \
    PYTHONUNBUFFERED=1
VOLUME ["/kb"]
EXPOSE 8781
CMD ["/opt/answer/start.sh"]
