"""Runs both minds on a Mac, with the same API that vLLM offers on the NVIDIA laptop.

GET /v1/models, POST /v1/chat/completions with model "trained" or "base". Start: npm run model

Needs mlx-lm in website/.venv. The two 8-bit models are not in the repository. Make them from the folder above with:
  python merge_adapter.py --model models/Qwen3-1.7B --adapter trained_adapter --out /tmp/merged
  python -m mlx_lm convert --hf-path /tmp/merged/base --mlx-path models/mlx-trained-8bit -q --q-bits 8
  python -m mlx_lm convert --hf-path models/Qwen3-1.7B --mlx-path models/mlx-base-8bit -q --q-bits 8
"""
import json
import os
import re
import select
import socket
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")

import mlx.core as mx
from mlx_lm import load
from mlx_lm.generate import BatchGenerator
from mlx_lm.sample_utils import make_sampler

MODELS = Path(__file__).parent.parent / "models"
MAX_PROMPT_TOKENS = 1536  # solve.py allows 2,560 in total, 1,024 of them for the output
MAX_NEW_TOKENS = 1024
MAX_VOTES = 5
MAX_BODY = 100_000
LOCAL_PAGE = re.compile(r"http://(localhost|127\.0\.0\.1)(:\d+)?")


class Cancelled(Exception):
    pass


def tries(model, tok, prompt, n, temperature, top_p, max_tokens, gone):
    """n answers: (texts, tokens generated). The first is greedy, as in solve.py."""
    mx.random.seed(0)  # the same puzzle gets the same answers every time
    sampler = make_sampler(temp=temperature, top_p=top_p)
    gen = BatchGenerator(model, stop_tokens=[[t] for t in tok.eos_token_ids])
    try:
        ids = gen.insert([prompt] * n, [max_tokens] * n, samplers=[make_sampler(temp=0.0)] + [sampler] * (n - 1))
        out, left, tokens = {i: [] for i in ids}, n, 0
        while left:
            if gone():
                raise Cancelled
            for r in gen.next_generated():
                tokens += 1
                if r.finish_reason != "stop":
                    out[r.uid].append(r.token)
                left -= r.finish_reason is not None
        return [tok.decode(out[i]).strip() for i in ids], tokens
    finally:
        gen.close()


class Handler(BaseHTTPRequestHandler):
    timeout = 10  # a silent connection must not block the next puzzle

    def reply(self, status, data=None):
        body = b"" if data is None else json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        origin = self.headers.get("Origin", "")
        if LOCAL_PAGE.fullmatch(origin):  # only pages served from this computer may use the model
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def fail(self, status, message):
        self.reply(status, {"error": {"message": message}})

    def gone(self):
        """True once the page has closed the request (Stop button, closed tab)."""
        try:
            return bool(select.select([self.connection], [], [], 0)[0]) and not self.connection.recv(1, socket.MSG_PEEK)
        except OSError:
            return True

    def do_OPTIONS(self):
        self.reply(204)

    def do_GET(self):
        if self.path != "/v1/models":
            return self.fail(404, "Not found.")
        self.reply(200, {"object": "list", "data": [{"id": name, "object": "model"} for name in self.server.minds]})

    def do_POST(self):
        if self.path != "/v1/chat/completions":
            return self.fail(404, "Not found.")
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= MAX_BODY:
                raise ValueError
            ask = json.loads(self.rfile.read(size))
            model, tok = self.server.minds[ask["model"]]
            messages = [{"role": m["role"], "content": str(m["content"])} for m in ask["messages"]]
            n, temperature, top_p = int(ask.get("n", 1)), float(ask.get("temperature", 0)), float(ask.get("top_p", 1))
            max_tokens = min(int(ask.get("max_tokens", MAX_NEW_TOKENS)), MAX_NEW_TOKENS)
            if not (1 <= n <= MAX_VOTES and 0 <= temperature <= 2 and 0 < top_p <= 1 and max_tokens > 0 and messages):
                raise ValueError
        except (ValueError, KeyError, TypeError, AttributeError):
            self.close_connection = True
            return self.fail(400, "The request was not understood.")
        try:
            prompt = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True, enable_thinking=False)
            prompt = tok.encode(prompt, add_special_tokens=False)
            if len(prompt) > MAX_PROMPT_TOKENS:
                return self.fail(400, "This puzzle is too long for the model. Shorten it and try again.")
            texts, tokens = tries(model, tok, prompt, n, temperature, top_p, max_tokens, self.gone)
            self.reply(200, {"object": "chat.completion", "model": ask["model"], "choices": [
                {"index": i, "message": {"role": "assistant", "content": t}} for i, t in enumerate(texts)],
                "usage": {"prompt_tokens": len(prompt), "completion_tokens": tokens}})
        except (Cancelled, BrokenPipeError, ConnectionResetError):
            print("cancelled by the page", flush=True)
        except Exception as e:
            print(f"{type(e).__name__}: {e}", file=sys.stderr, flush=True)
            self.fail(500, "The model failed on this puzzle. The server window has the details.")


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), Handler)  # this computer only, one request at a time
    print("loading the model...", flush=True)
    server.minds = {name: load(str(MODELS / f"mlx-{name}-8bit")) for name in ("trained", "base")}
    print("ready on http://localhost:8000", flush=True)
    server.serve_forever()
