#!/usr/bin/env python3
"""`claude` stand-in for the Docker answer server: every `claude -p` the answer chain makes lands here and
is sent to a model API with the user's OWN key instead (曹 2026-12-09: others run the KB on their own
computer with their own keys). Text in on stdin, model text out on stdout — the only contract the chain
uses (rag/writer.py:command_writer parses the JSON out of stdout). No tools, no file access: arguments
other than --output-format and --model are ignored, so a tool grant a caller passes cannot do anything.

Provider and model come from the environment (.env of the container):
  ANSWER_PROVIDER = openai (default) | anthropic
  ANSWER_MODEL    = model name (default gpt-5-mini for openai, claude-opus-5-5 for anthropic)
  OPENAI_API_KEY / ANTHROPIC_API_KEY
"""
import json, os, sys, urllib.error, urllib.request

TIMEOUT = float(os.environ.get("ANSWER_TIMEOUT", "600"))


def openai(prompt: str, model: str) -> str:
    key = os.environ.get("OPENAI_API_KEY") or sys.exit("OPENAI_API_KEY is not set")
    body = {"model": model, "input": prompt}
    effort = os.environ.get("ANSWER_REASONING_EFFORT")
    if effort: body["reasoning"] = {"effort": effort}
    req = urllib.request.Request("https://api.openai.com/v1/responses", data=json.dumps(body).encode(),
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    raw = json.load(urllib.request.urlopen(req, timeout=TIMEOUT))
    parts = [b.get("text", "") for item in raw.get("output") or [] for b in item.get("content") or []
             if b.get("type") in ("output_text", "text")]
    return "\n".join(parts) or raw.get("output_text") or ""


def anthropic(prompt: str, model: str) -> str:
    key = os.environ.get("ANTHROPIC_API_KEY") or sys.exit("ANTHROPIC_API_KEY is not set")
    body = {"model": model, "max_tokens": int(os.environ.get("ANSWER_MAX_TOKENS", "8000")),
            "messages": [{"role": "user", "content": prompt}]}
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=json.dumps(body).encode(),
                                 headers={"x-api-key": key, "anthropic-version": "2023-06-01",
                                          "content-type": "application/json"})
    raw = json.load(urllib.request.urlopen(req, timeout=TIMEOUT))
    return "\n".join(b.get("text", "") for b in raw.get("content") or [] if b.get("type") == "text")


def main() -> int:
    args = sys.argv[1:]
    fmt = args[args.index("--output-format") + 1] if "--output-format" in args[:-1] else "text"
    provider = os.environ.get("ANSWER_PROVIDER", "openai").lower()
    model = os.environ.get("ANSWER_MODEL") or ("claude-opus-5-5" if provider == "anthropic" else "gpt-5-mini")
    prompt = sys.stdin.read()
    if not prompt.strip() and "-p" in args:            # `claude -p "prompt"` form
        i = args.index("-p")
        if i + 1 < len(args) and not args[i + 1].startswith("-"): prompt = args[i + 1]
    try:
        text = anthropic(prompt, model) if provider == "anthropic" else openai(prompt, model)
    except urllib.error.HTTPError as e:
        sys.stderr.write(f"{provider} HTTP {e.code}: {e.read().decode(errors='replace')[:800]}\n"); return 1
    except Exception as e:                              # network, timeout
        sys.stderr.write(f"{provider} call failed: {e}\n"); return 1
    if fmt == "json":
        print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": text,
                          "model": model}))
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
