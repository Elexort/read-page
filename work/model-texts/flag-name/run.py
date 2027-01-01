"""Asks every model every prompt: python -X utf8 run.py WORK [--goose PATH] [--reps 4] [--only MODEL] [--limit N]

Claude's models are headless Claude Code with no tools (tools/agents/sandbox.py), the others goose with no extension.
Each answer goes to WORK/raw/<id>.json; a run that stopped goes on where it stopped. Ten asks at once at most.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import threading
import time

sys.dont_write_bytecode = True
import build  # noqa: E402

sys.path.insert(0, os.path.join(build.REPO, "tools", "agents"))
import sandbox  # noqa: E402

CLAUDE = {"haiku": "low", "sonnet": "medium"}
IDS = {"haiku": "claude-haiku-5-5", "sonnet": "claude-sonnet-5-6"}
GOOSE = {"qwen": "qwen/qwen4-35b-a3b", "laguna": "poolside/laguna-xs-2.1", "inkling": "thinkingmachines/inkling-2-mini"}


def jobs(texts, reps):
    for rep in range(reps):
        for b, block in enumerate(build.blocks(rep)):
            for name in build.NAMES:
                for channel in build.CHANNELS:
                    p = build.prompt(texts, name, channel, block)
                    for model in list(CLAUDE) + list(GOOSE):
                        yield {"id": "%s.%s.%s.r%d.b%d" % (model, channel, name, rep, b), "model": model,
                               "channel": channel, "name": name, "rep": rep, "ids": [q["id"] for q in block],
                               "prompt": p}


def answer_of(path):
    """The answer's text in a raw file, or "" (a failed ask)."""
    try:
        with open(path, encoding="utf-8") as fh:
            r = json.load(fh)
    except (OSError, ValueError):
        return ""
    if "messages" in r:                                  # goose
        out = []
        for m in r["messages"]:
            if m.get("role") != "assistant":
                continue
            for c in m.get("content") or []:
                if c.get("type") == "text":
                    out.append(c.get("text") or "")
                elif c.get("type") == "toolRequest":
                    out.append("[tool request] " + json.dumps((c.get("toolCall") or {}).get("value"), ensure_ascii=False))
        text = "\n".join(out)
        return "" if "Ran into this error" in text else text
    if r.get("is_error") or r.get("error") or r.get("subtype", "success") != "success":
        return ""
    return r.get("result") or ""


def ask(job, a, raw):
    work = tempfile.mkdtemp(prefix="w-")                 # no word of the test in the path: goose shows it to the model
    path = os.path.join(raw, job["id"] + ".json")
    asked = None
    if job["model"] in CLAUDE:
        cmd = sandbox.command(job["prompt"], [""], model=IDS[job["model"]], effort=CLAUDE[job["model"]], stream=False)
        env = sandbox.agent_env()
    else:
        asked = os.path.join(work, "ask.txt")
        with open(asked, "w", encoding="utf-8") as fh:
            fh.write(job["prompt"])
        cmd = [a.goose, "run", "--no-session", "--no-profile", "-q", "--provider", "nvidia", "--model",
               GOOSE[job["model"]], "--max-turns", "2", "--output-format", "json", "-i", asked]
        env = dict(os.environ, GOOSE_THINKING_EFFORT="low")
    t0, res, err = time.time(), "", ""
    try:
        p = subprocess.run(cmd, cwd=work, env=env, capture_output=True, stdin=subprocess.DEVNULL, timeout=400)
        res, err = p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")[-400:]
        if job["model"] in GOOSE and "{" in res:
            res = res[res.index("{"):]
    except subprocess.TimeoutExpired:
        err = "timeout"
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(res or json.dumps({"error": err}))
    if asked:
        os.remove(asked)
    try:
        os.rmdir(work)
    except OSError:
        pass
    ok = bool(answer_of(path))
    print(job["id"], "%.0f s" % (time.time() - t0), "ok" if ok else "FAIL", flush=True)
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work")
    ap.add_argument("--goose", default="goose")
    ap.add_argument("--reps", type=int, default=4)
    ap.add_argument("--only", action="append")
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    raw = os.path.join(a.work, "raw")
    os.makedirs(raw, exist_ok=True)
    todo = [j for j in jobs(build.texts(a.work), a.reps)
            if (not a.only or j["model"] in a.only) and not answer_of(os.path.join(raw, j["id"] + ".json"))]
    if a.limit:
        todo = todo[:a.limit]
    print(len(todo), "asks", flush=True)
    # each maker's queue has its own threads, so that a slow free model does not hold the others back
    queues = [([j for j in todo if j["model"] in CLAUDE], 6), ([j for j in todo if j["model"] in GOOSE], 4)]

    def worker(queue, lock, state):
        while True:
            with lock:
                if not queue or state["fails"] >= 15:
                    return
                job = queue.pop(0)
            ok = ask(job, a, raw)
            with lock:
                state["fails"] = 0 if ok else state["fails"] + 1

    threads = []
    for queue, n in queues:
        lock, state = threading.Lock(), {"fails": 0}
        for _ in range(n):
            threads.append(threading.Thread(target=worker, args=(queue, lock, state)))
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print("left:", sum(len(q) for q, _ in queues), flush=True)


if __name__ == "__main__":
    main()
