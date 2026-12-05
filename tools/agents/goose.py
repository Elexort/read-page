"""goose's sessions, read-only: for an agent test run in goose on free models (docs/agent-tests.md).

    python -X utf8 tools/agents/goose.py list [--since 2026-12-01T18:00] [--model SUBSTR] [--calls] [--db FILE]
    python -X utf8 tools/agents/goose.py show ID_PREFIX [--width 600] [--db FILE]
    python -X utf8 tools/agents/goose.py show --wd SUBSTR --name SUBSTR [--width 600] [--db FILE]
    python -X utf8 tools/agents/goose.py speed [--since 2026-12-01T00:00] [--db FILE]

`list` prints a line a session since a local time (its model, provider, messages, working folder and the user's first
words), and with --calls each listed session's tool calls, results and what the model said, trimmed. `show` prints
one session or the sessions a working folder and a name match: every message, call and result. `speed` prints, a
model, how long a model's turn took (from the prompt or a tool's result before it to the model's message, thinking
included: goose keeps no first token's time), the turns, provider errors, a tool's time and the tokens out.

The database is opened read-only. Its default is where goose keeps it on Windows,
%APPDATA%\\Block\\goose\\data\\sessions\\sessions.db; elsewhere --db names it.
"""
import argparse
import collections
import datetime
import json
import os
import sqlite3
import sys


def connect(db):
    if not db:
        if os.name != "nt" or not os.environ.get("APPDATA"):
            raise SystemExit("goose: name the sessions database with --db")
        db = os.path.join(os.environ["APPDATA"], "Block", "goose", "data", "sessions", "sessions.db")
    if not os.path.isfile(db):
        raise SystemExit("goose: no database at %s" % db)
    return sqlite3.connect("file:%s?mode=ro" % db.replace("\\", "/"), uri=True)


def when(v):
    try:
        return datetime.datetime.fromisoformat(str(v).replace("Z", "+00:00")).astimezone().replace(tzinfo=None)
    except ValueError:
        return datetime.datetime.fromtimestamp(float(v))


def model_of(mcj):
    try:
        return (json.loads(mcj or "{}") or {}).get("model_name", "?")
    except ValueError:
        return "?"


def blocks(con, sid):
    for role, cj, ts in con.execute("select role, content_json, created_timestamp from messages where session_id=? "
                                    "order by id", (sid,)):
        try:
            got = json.loads(cj)
        except ValueError:
            got = []
        yield role, ts, got


def result_text(b):
    r = b.get("toolResult") or {}
    txt = ""
    for c in ((r.get("value") or {}).get("content") or []):
        txt += (c.get("text") or "") if c.get("type") == "text" else "<%s>" % c.get("type")
    return txt


def list_(con, a):
    since = datetime.datetime.fromisoformat(a.since) if a.since else datetime.datetime.min
    for sid, created, wd, prov, mcj in con.execute("select id, created_at, working_dir, provider_name, "
                                                   "model_config_json from sessions order by created_at"):
        t, model = when(created), model_of(mcj)
        if t < since or (a.model and a.model.lower() not in model.lower()):
            continue
        msgs = list(blocks(con, sid))
        first = next((b.get("text") or "" for role, _ts, bs in msgs if role == "user" for b in bs
                      if b.get("type") == "text"), "")
        print("%s  %s  %-34s %-10s msgs %3d  wd %s | %s" % (t.strftime("%m-%d %H:%M"), sid[:12], model[:34],
              (prov or "")[:10], len(msgs), wd, first[:70].replace("\n", " ")))
        if not a.calls:
            continue
        for role, _ts, bs in msgs:
            for b in bs:
                ty = b.get("type")
                if ty == "toolRequest":
                    call = b.get("toolCall") or {}
                    print("     CALL  ", json.dumps(call.get("value") or call, ensure_ascii=False)[:400])
                elif ty == "toolResponse":
                    print("     RESULT", result_text(b)[:500].replace("\n", " | "))
                elif ty == "text" and role == "assistant":
                    print("     SAYS  ", (b.get("text") or "")[:300].replace("\n", " "))
        print()


def show(con, a):
    cols = "id, name, session_type, model_config_json, provider_name, created_at, parent_session_id"
    if a.id:
        rows = con.execute("select %s from sessions where id like ?" % cols, (a.id + "%",)).fetchall()
    elif a.wd and a.name:
        rows = con.execute("select %s from sessions where working_dir like ? and name like ? order by created_at"
                           % cols, ("%" + a.wd + "%", "%" + a.name + "%")).fetchall()
    else:
        raise SystemExit("goose: show ID_PREFIX, or --wd and --name")
    for sid, name, stype, mcj, prov, created, parent in rows:
        print("=== %s  %s  %s  %s  %s  %s  parent=%s" % (sid, created, stype, name, model_of(mcj), prov, parent))
        for role, ts, bs in blocks(con, sid):
            for b in bs:
                ty = b.get("type")
                if ty == "text":
                    print("[%s %s] %s" % (role, ts, (b.get("text") or "")[:a.width].replace("\n", " | ")))
                elif ty == "toolRequest":
                    v = (b.get("toolCall") or {}).get("value") or b.get("toolCall")
                    print("[%s %s] CALL %s" % (role, ts, json.dumps(v, ensure_ascii=False)[:a.width]))
                elif ty == "toolResponse":
                    txt = result_text(b)
                    print("[%s %s] RESULT (%d chars) %s" % (role, ts, len(txt), txt[:a.width].replace("\n", " | ")))
                else:
                    print("[%s %s] <%s>" % (role, ts, ty))


def q(v, p):
    v = sorted(v)
    return v[min(len(v) - 1, int(round(p / 100.0 * (len(v) - 1))))] if v else float("nan")


def speed(con, a):
    stats = collections.defaultdict(lambda: {"lat": [], "tool": [], "turns": 0, "errors": 0, "sessions": 0,
                                             "provider": set(), "out": 0})
    for sid, mcj, prov in con.execute("select id, model_config_json, provider_name from sessions where created_at >= ? "
                                      "order by created_at", (a.since or "",)):
        s = stats[model_of(mcj)]
        s["sessions"] += 1
        s["provider"].add(prov or "?")
        prev_ts, prev_kind, call_ts = None, None, None
        for role, ts, bs in blocks(con, sid):
            kinds = {b.get("type") for b in bs}
            if role == "assistant":
                if kinds & {"toolRequest", "text", "thinking"} and prev_ts is not None and \
                        prev_kind in ("prompt", "result") and ts - prev_ts < 1800:
                    s["lat"].append(ts - prev_ts)
                    s["turns"] += 1
                if "error" in kinds or any(b.get("type") == "text" and "<error>" in (b.get("text") or "") for b in bs):
                    s["errors"] += 1
                prev_kind, call_ts = ("call" if "toolRequest" in kinds else "answer"), ts
            elif "toolResponse" in kinds:
                if prev_kind == "call" and call_ts is not None:
                    s["tool"].append(ts - call_ts)
                prev_kind = "result"
            elif any(b.get("type") == "text" and not (b.get("text") or "").startswith("<turn-context>") for b in bs):
                prev_kind = "prompt"
            prev_ts = ts
        try:
            for (o,) in con.execute("select coalesce(sum(output_tokens), 0) from usage_ledger where session_id=?",
                                    (sid,)):
                s["out"] += o
        except sqlite3.OperationalError:          # an older goose keeps no ledger
            pass
    print("%-40s %4s %5s  %8s %6s %6s  %6s  %5s  %9s  %s" % ("model", "sess", "turns", "turn p50", "p90", "max",
                                                             "tool50", "errs", "out tok", "provider"))
    for m, s in sorted(stats.items(), key=lambda kv: q(kv[1]["lat"], 50)):
        print("%-40s %4d %5d  %7.0fs %5.0fs %5.0fs  %5.0fs  %5d  %9d  %s" % (
            m[:40], s["sessions"], s["turns"], q(s["lat"], 50), q(s["lat"], 90), max(s["lat"] or [0]),
            q(s["tool"], 50), s["errors"], s["out"], ",".join(sorted(s["provider"]))))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="what")
    li = sub.add_parser("list", help="a line a session")
    li.add_argument("--since", help="a local time, e.g. 2026-12-01T18:00")
    li.add_argument("--model", help="only the models whose name holds this")
    li.add_argument("--calls", action="store_true", help="each listed session's calls and results too")
    sh = sub.add_parser("show", help="one session, or those a folder and a name match")
    sh.add_argument("id", nargs="?")
    sh.add_argument("--wd")
    sh.add_argument("--name")
    sh.add_argument("--width", type=int, default=600)
    sp = sub.add_parser("speed", help="a model's turn times, errors and tokens")
    sp.add_argument("--since", help="as the database writes it (UTC), e.g. 2026-12-01T00:00")
    for p in (li, sh, sp):
        p.add_argument("--db", help="goose's sessions.db")
    a = ap.parse_args()
    if not a.what:
        return ap.print_help()
    con = connect(a.db)
    {"list": list_, "show": show, "speed": speed}[a.what](con, a)


if __name__ == "__main__":
    main()
