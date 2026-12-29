"""A stand-in model: an HTTP server on 127.0.0.1 that speaks Anthropic Messages, OpenAI chat completions and responses
and Gemini generateContent, and asks an agent program for one tool call after another. What to ask for is a script, a
generator that yields `Call(tool, args)` and is sent the `Answer` that the program put into its next request
(run.py, the series). It knows no text and no token: a side request (a title, a summary) gets a word, a request to count
tokens gets a quarter of its characters, and `usage` is always 1 000, so that fewer programs think their context is
full: some count by themselves and ask for a summary, and the script goes on after it.
"""
import gzip
import json
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SUB = "CS-SUBAGENT"                  # in a sub-agent's prompt: its requests are answered by a script of their own
USED = 1000


class Call(object):
    """A tool to ask for: a pattern of its name, and arguments. `args` may be a function of the tool's JSON schema; a
    string is the input of a tool that takes a text and not JSON. `others` are such pairs too, for a program that offers
    the first tool to some models only: the first pair whose tool is there is used."""

    def __init__(self, tool, args, *others):
        self.ways = ((tool, args),) + others

    def way(self, tools):
        for pattern, args in self.ways:
            for tool in tools:
                if re.search(pattern, tool[0]):
                    return tool, args(tool[1]) if callable(args) else args
        return None


class Answer(object):
    """What came back: `text`, all of the result's text; `raw`, its JSON; `missing`, the tools that were offered when
    the one asked for was not among them."""

    def __init__(self, text="", raw=None, missing=None):
        self.text, self.raw, self.missing = text, raw, missing


def texts(x):
    """Every text inside a result, whatever its shape."""
    if isinstance(x, str):
        return x
    if isinstance(x, list):
        return "\n".join(t for t in map(texts, x) if t)
    if isinstance(x, dict):
        if x.get("type") in ("image", "input_image", "image_url"):
            return ""
        for key in ("text", "output", "content", "result", "error"):
            if key in x:
                return texts(x[key])
        return json.dumps(x, ensure_ascii=False) if x else ""
    return "" if x is None else str(x)


# ---------------------------------------------------------------- the four protocols: (tools, results, the first words)

def _anthropic(body):
    tools = [(t["name"], t.get("input_schema") or {}, "function") for t in body.get("tools") or [] if t.get("name")]
    results = []
    for m in body.get("messages") or []:
        for part in m["content"] if isinstance(m.get("content"), list) else []:
            if part.get("type") == "tool_result":
                results.append((part.get("tool_use_id"), part.get("content")))
    return tools, results, texts([m.get("content") for m in (body.get("messages") or [])[:2]])


def _chat(body):
    tools = [(t["function"]["name"], t["function"].get("parameters") or {}, "function")
             for t in body.get("tools") or [] if t.get("function")]
    results = [(m.get("tool_call_id"), m.get("content")) for m in body.get("messages") or [] if m.get("role") == "tool"]
    return tools, results, texts([m.get("content") for m in (body.get("messages") or [])[:4]])


def _responses(body):
    items = body.get("input") if isinstance(body.get("input"), list) else [{"content": body.get("input")}]
    tools, given = [], list(body.get("tools") or [])
    for i in items:                                            # tools that Codex gives, or has found, on the way
        given += i.get("tools") or []
    for t in given:
        for one in t.get("tools") or [t]:                       # a `namespace` holds tools of its own
            name = one.get("name") or ("tool_search" if one.get("type") == "tool_search" else None)
            if name:
                tools.append((name, one.get("parameters") or {}, one.get("type"), t.get("name")
                              if t.get("type") == "namespace" else None))
    results = [(i.get("call_id"), i.get("output") or i.get("tools")) for i in items
               if i.get("type") in ("function_call_output", "custom_tool_call_output", "tool_search_output")]
    return tools, results, texts([i.get("content") for i in items if i.get("role") == "user"][:6])


def _gemini(body):
    tools = [(f["name"], f.get("parametersJsonSchema") or f.get("parameters") or {}, "function")
             for t in body.get("tools") or [] for f in t.get("functionDeclarations") or []]
    results = []
    for c in body.get("contents") or []:
        for part in c.get("parts") or []:
            if part.get("functionResponse"):
                results.append((part["functionResponse"].get("id"), part["functionResponse"].get("response")))
    return tools, results, texts([[p for p in c.get("parts") or [] if "text" in p] for c in (body.get("contents") or [])[:3]])


ROUTES = [(re.compile(r"/messages$"), "anthropic", _anthropic), (re.compile(r"/chat/completions$"), "chat", _chat),
          (re.compile(r"/responses$"), "responses", _responses),
          (re.compile(r":(stream)?generateContent$", re.I), "gemini", _gemini)]


NO_TOOLS = ('"none"', '{"type": "none"}', '{"mode": "NONE"}')      # said with a request for a summary


def reply(proto, model, call_id, say, tool, args):
    """(the whole answer, its events when it is streamed): a word, or a call of `tool` = (name, schema, kind, space)."""
    data = args if isinstance(args, str) else json.dumps(args, ensure_ascii=False)
    if proto == "anthropic":
        block = {"type": "tool_use", "id": call_id, "name": tool[0], "input": args} if tool else {"type": "text", "text": say}
        stop, usage = "tool_use" if tool else "end_turn", {"input_tokens": USED, "output_tokens": 10}
        whole = {"id": "msg_" + call_id, "type": "message", "role": "assistant", "model": model, "content": [block],
                 "stop_reason": stop, "stop_sequence": None, "usage": usage}
        delta = {"type": "input_json_delta", "partial_json": data} if tool else {"type": "text_delta", "text": say}
        empty = dict(block, input={}) if tool else dict(block, text="")
        ev = [{"type": "message_start", "message": dict(whole, content=[], stop_reason=None)},
              {"type": "content_block_start", "index": 0, "content_block": empty},
              {"type": "content_block_delta", "index": 0, "delta": delta}, {"type": "content_block_stop", "index": 0},
              {"type": "message_delta", "delta": {"stop_reason": stop, "stop_sequence": None}, "usage": usage},
              {"type": "message_stop"}]
        return whole, [(e["type"], e) for e in ev]
    if proto == "chat":
        msg = {"role": "assistant", "content": None if tool else say}
        if tool:
            msg["tool_calls"] = [{"index": 0, "id": call_id, "type": "function",
                                  "function": {"name": tool[0], "arguments": data}}]
        usage = {"prompt_tokens": USED, "completion_tokens": 10, "total_tokens": USED + 10}
        base = {"id": "chatcmpl-" + call_id, "created": 1, "model": model}
        end = "tool_calls" if tool else "stop"
        whole = dict(base, object="chat.completion", usage=usage,
                     choices=[{"index": 0, "message": msg, "finish_reason": end}])
        base["object"] = "chat.completion.chunk"
        return whole, [(None, dict(base, choices=[{"index": 0, "delta": msg, "finish_reason": None}])),
                       (None, dict(base, choices=[{"index": 0, "delta": {}, "finish_reason": end}])),
                       (None, dict(base, choices=[], usage=usage)), (None, "[DONE]")]
    if proto == "responses":
        if not tool:
            item = {"type": "message", "id": "msg_" + call_id, "role": "assistant", "status": "completed",
                    "content": [{"type": "output_text", "text": say, "annotations": []}]}
        elif tool[2] == "tool_search":
            item = {"type": "tool_search_call", "id": "ts_" + call_id, "call_id": call_id, "execution": "client",
                    "arguments": args, "status": "completed"}
        elif tool[2] == "custom":
            item = {"type": "custom_tool_call", "id": "ctc_" + call_id, "call_id": call_id, "name": tool[0], "input": data}
        else:
            item = {"type": "function_call", "id": "fc_" + call_id, "call_id": call_id, "name": tool[0],
                    "arguments": data, "status": "completed"}
        if tool and len(tool) > 3 and tool[3]:
            item["namespace"] = tool[3]
        whole = {"id": "resp_" + call_id, "object": "response", "created_at": 1, "status": "completed", "model": model,
                 "output": [item], "usage": {"input_tokens": USED, "output_tokens": 10, "total_tokens": USED + 10,
                                             "input_tokens_details": {"cached_tokens": 0},
                                             "output_tokens_details": {"reasoning_tokens": 0}}}
        start = dict(whole, status="in_progress", output=[], usage=None)
        ev = [{"type": "response.created", "response": start},
              {"type": "response.output_item.added", "output_index": 0,
               "item": dict(item, **({"content": []} if not tool else {"arguments": ""} if tool[2] == "function" else {}))}]
        if not tool:
            ev.append({"type": "response.output_text.delta", "item_id": item["id"], "output_index": 0, "content_index": 0,
                       "delta": say})
        elif tool[2] == "function":
            ev += [{"type": "response.function_call_arguments.delta", "item_id": item["id"], "output_index": 0, "delta": data},
                   {"type": "response.function_call_arguments.done", "item_id": item["id"], "output_index": 0,
                    "arguments": data}]
        ev += [{"type": "response.output_item.done", "output_index": 0, "item": item},
               {"type": "response.completed", "response": whole}]
        return whole, [(e["type"], dict(e, sequence_number=i)) for i, e in enumerate(ev)]
    part = {"functionCall": {"id": call_id, "name": tool[0], "args": args}} if tool else {"text": say}
    whole = {"candidates": [{"content": {"role": "model", "parts": [part]}, "finishReason": "STOP", "index": 0}],
             "usageMetadata": {"promptTokenCount": USED, "candidatesTokenCount": 10, "totalTokenCount": USED + 10},
             "modelVersion": model, "responseId": call_id}
    return whole, [(None, whole)]


class _Talk(object):
    """One conversation that a script drives."""

    def __init__(self, script):
        self.script, self.id, self.asked, self.over = script, None, None, False
        self.had = 0                                           # results in the request that the last call answered
        self.waits = None                                      # a call that waits for its tool to be found
        self.lock = threading.RLock()                          # one a conversation: a script may sleep


class Model(object):
    """The server. `script` drives the program's main conversation, `sub` (a function that makes a script) each
    conversation whose prompt holds SUB. `log` is a file for the requests as they came, or None."""

    def __init__(self, script, sub=None, log=None):
        self.main, self.sub, self.log, self.window = _Talk(script), sub, log, 1000000
        self.subs, self.lock, self.count = {}, threading.RLock(), 0
        self.asked, self.done, self.failed = [], threading.Event(), None
        outer = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *a):
                pass

            def do_GET(self):
                outer.get(self)

            def do_HEAD(self):
                outer.send(self, {})

            def do_POST(self):
                outer.post(self)

        self.http = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.http.daemon_threads = True
        self.port = self.http.server_port
        threading.Thread(target=self.http.serve_forever, daemon=True).start()

    def close(self):
        self.http.shutdown()
        self.http.server_close()

    # ------------------------------------------------ HTTP

    @staticmethod
    def send(h, obj, code=200):
        data = json.dumps(obj, ensure_ascii=False).encode()
        h.send_response(code)
        h.send_header("Content-Type", "application/json")
        h.send_header("Content-Length", str(len(data)))
        h.end_headers()
        if h.command != "HEAD":
            h.wfile.write(data)

    def get(self, h):
        path = h.path.split("?")[0].rstrip("/")
        self.asked.append("GET " + path)
        if "/models" not in path:
            return self.send(h, {"error": {"message": "not here", "type": "not_found_error"}}, 404)
        one = {"id": "cs-model", "object": "model", "type": "model", "display_name": "cs-model", "owned_by": "cs",
               "created": 1, "created_at": "2026-01-01T00:00:00Z", "context_length": self.window,
               "name": "models/cs-model", "inputTokenLimit": self.window, "outputTokenLimit": 8192,
               "supportedGenerationMethods": ["generateContent", "countTokens"]}
        self.send(h, one if not path.endswith("/models") else {"object": "list", "data": [one], "models": [one],
                                                             "has_more": False})

    def post(self, h):
        if "chunked" in (h.headers.get("Transfer-Encoding") or ""):
            raw = b""
            while True:
                size = int(h.rfile.readline().split(b";")[0], 16)
                raw += h.rfile.read(size)
                h.rfile.readline()
                if not size:
                    break
        else:
            raw = h.rfile.read(int(h.headers.get("Content-Length") or 0))
        if h.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
        path = h.path.split("?")[0].rstrip("/")
        self.asked.append("POST " + path)
        try:
            body = json.loads(raw.decode("utf-8")) if raw else {}
        except ValueError:
            return self.send(h, {"error": {"message": "no JSON"}}, 400)
        if self.log:
            with self.lock, open(self.log, "a", encoding="utf-8") as fh:
                fh.write(json.dumps({"path": h.path, "body": body}) + "\n")     # ASCII: a cut may leave half a character
        if re.search(r"(count_tokens|:countTokens)$", path):
            n = len(texts(body.get("messages") or body.get("contents")
                          or (body.get("generateContentRequest") or {}).get("contents"))) // 4
            return self.send(h, {"input_tokens": n, "totalTokens": n})
        for pattern, proto, parse in ROUTES:
            if pattern.search(path):
                break
        else:
            return self.send(h, {"error": {"message": "not here", "type": "not_found_error"}}, 404)
        name = body.get("model") or (re.search(r"models/([^:]+):", path) or [None, "cs-model"])[1]
        tools, results, first = parse(body)
        if json.dumps(body.get("tool_choice") or (body.get("toolConfig") or {}).get("functionCallingConfig")) in NO_TOOLS:
            tools = []
        say, tool, args, call_id = self.next(tools, results, first)
        whole, events = reply(proto, name, call_id, say, tool, args)
        if not (body.get("stream") or "streamGenerateContent" in path):
            return self.send(h, whole)
        h.send_response(200)
        h.send_header("Content-Type", "text/event-stream")
        h.send_header("Cache-Control", "no-cache")
        h.send_header("Connection", "close")
        h.end_headers()
        for kind, data in events:
            head = "event: %s\n" % kind if kind else ""
            data = data if isinstance(data, str) else json.dumps(data, ensure_ascii=False)
            h.wfile.write(("%sdata: %s\n\n" % (head, data)).encode())
        h.wfile.flush()
        h.close_connection = True

    # ------------------------------------------------ the script

    def next(self, tools, results, first):
        """(a word, None, None, id) or (None, the tool, its arguments, id): what a request is answered with."""
        with self.lock:
            self.count += 1
            new = "call_%d" % self.count
            talk = self.main
            if SUB in first and self.sub:
                talk = self.subs.setdefault(first[:3000], _Talk(None))
        if not tools:                                          # a title, a summary, a check of the login
            return "ok", None, None, new
        with talk.lock:
            return self.step(talk, new, tools, results)

    def step(self, talk, new, tools, results):
        if talk.over:
            return "done", None, None, new
        talk.script = talk.script or self.sub()
        answer = None
        talk.had = min(talk.had, len(results))                 # fewer after a summary of the conversation
        if talk.id is not None:
            came = [r for r in results if r[0] == talk.id] or results[talk.had:]      # some programs give ids of their own
            if not came:                                       # the same request again, or one beside the conversation
                return (None,) + talk.asked + (talk.id,)
            answer = Answer(texts(came[-1][1]), came[-1][1])
        while True:
            call, talk.waits = talk.waits, None
            found = bool(call)
            try:
                call = call or talk.script.send(answer)
                way = call.way(tools)
            except Exception as e:                             # noqa: BLE001 - its own mistake: the series has failed
                if not isinstance(e, StopIteration):
                    self.failed = "the stand's own error: %r" % e
                talk.over = True
                if talk is self.main:
                    self.done.set()
                return "done", None, None, new
            if not way and not found:                          # tools that are not listed until they are looked for
                way = Call("^(tool_search(_tool)?|ToolSearch)$", {"query": "read_url readpage"}).way(tools)
                talk.waits = call if way else None
            if way:
                break
            answer = Answer(missing=[t[0] for t in tools])
        talk.id, talk.asked, talk.had = new, way, len(results)
        return (None,) + way + (new,)
