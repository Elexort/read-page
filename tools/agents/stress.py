"""The stress round: small-model agents do research tasks with the skill, then each reviews how the skill served it.

    python -X utf8 tools/agents/stress.py TASKS.md OUT --skill DIR [--parallel 4] [--only 1,3] [--model haiku]
                                          [--claude PATH] [--dry]

TASKS.md is a numbered list, a task an item: `1. **Title.** The question, which may run on over lines indented by
three spaces.` Each task runs as a headless Claude Code session in the sandbox of sandbox.py: web search, Read in its
own folder, the skill copy and the round's cache (--add-dir), and Bash for the skill's own command on an http(s)
address alone (never a local file, never --setup or --dir). The skill is the copy in DIR: the candidate unpacked as
users install it (docs/release.md). Then the questionnaire is a second turn of the same session (--resume).

OUT/run.log gets the CLI's version and the names of the variables the agents' environment leaves out; then one short
ask shows that the CLI answers in that environment, or the round stops. OUT gets, a task: t<N>-answer.jsonl and
t<N>-review.jsonl (every event, every tool call run or refused) and t<N>.json (the question, the answer, the calls,
the refusals, the review, and `failed` when the CLI exited with an error or the agent's first event lacked Bash, Read
or WebSearch: such a task read nothing and has no review). The last line counts the failed tasks. The round's reads
share one cache, OUT/cache, so that every manifest of the round can be read afterwards. --dry prints the tasks and the
first agent's command and starts nothing. docs/agent-tests.md has the procedure: how tasks are made up, and what the
report holds.
"""
import argparse
import concurrent.futures
import json
import os
import re
import sys
import time

sys.dont_write_bytecode = True               # no __pycache__ in tools/agents for the sibling imported below
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sandbox  # noqa: E402

TOOLS = ["Bash", "Read", "WebSearch"]
PROMPT = """You have a skill for reading web pages and documents, read-page, installed at {skill}.
Read its SKILL.md first and use it as it says; its command here is: python -X utf8 "{skill}/scripts/readpage.py" URL
(with the flags SKILL.md names). Find sources with web search; read every page and document ONLY with the skill (no
other reader). No paid service may be used (their keys are not set here). In this session Bash runs the skill's
command on a web address alone - any other command is refused, which says nothing of the skill's: read files,
SKILL.md and the skill's saved pages included, with the Read tool.

Task: {task}

Answer with your sources (their URLs). At the end list every command you ran, one per line."""

QUESTIONNAIRE = """Now review how the read-page skill served you on this task. Be concrete: quote what you saw.

1. Pages read: for each URL, the status and engine its header gave; did the text look whole and right - not a
   fragment, not cut, not garbled, not menus or a cookie banner in place of the content?
2. Statuses and advice: which statuses did you get? Did you follow each `advice:` line, and did it help? Was any
   advice unclear, wrong or impossible to follow?
3. Long texts: which pages needed more than one answer? How did you go on (`next:`, `--chars`, `--from "text"`, the
   outline)? Did your tool cut an answer, and how did you notice and recover?
4. Pictures, tabs, tables, files: did you need any (`--ocr`, `page.md`, `--screenshots`, a PDF's tables)? Were the
   markers clear?
5. Mistakes: where did you make a wrong call, waste a call, read something twice or misread an answer? What in the
   skill's text or its answer led you there?
6. Missing: what did you need that the skill did not give? Which pages could it not read, and what did you do
   instead?
7. Trust: did anything in an answer look off or contradict itself (sizes, line numbers, a status against the text)?
8. SKILL.md: which parts did you use? Which were unclear, could be read two ways, or misled you at first?
9. Time: did a read feel slow or hit a time limit?
10. The one change to the skill that would have helped you most; and a grade from 1 to 5 for this task.
11. What else, not asked above, would be useful to know or to have?"""


def tasks(path):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    return [(int(m.group(1)), m.group(2).strip(), " ".join(m.group(3).split()))
            for m in re.finditer(r"(?m)^(\d+)\. \*\*(.+?)\*\* (.+(?:\n   .+)*)", text)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tasks")
    ap.add_argument("out")
    ap.add_argument("--skill", required=True, help="the skill's folder, as users install it")
    ap.add_argument("--parallel", type=int, default=4)
    ap.add_argument("--only", help="task numbers, comma-separated")
    ap.add_argument("--model", default="haiku")
    ap.add_argument("--effort", default="high")
    ap.add_argument("--claude", help="the Claude Code CLI (default: claude on PATH)")
    ap.add_argument("--dry", action="store_true", help="print the tasks and a command, start nothing")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    skill = sandbox.slash(a.skill)
    if not os.path.isfile(os.path.join(skill, "SKILL.md")):
        sys.exit("stress: no SKILL.md in %s" % skill)
    only = {int(x) for x in a.only.split(",")} if a.only else None
    todo = [t for t in tasks(a.tasks) if not only or t[0] in only]
    if not todo:
        sys.exit("stress: no task in %s (a task is `N. **Title.** question`)" % a.tasks)
    out = os.path.abspath(a.out)
    cache = os.path.join(out, "cache")
    allowed = ["Read", "WebSearch"] + sandbox.skill_rules(skill)

    def cmd(prompt, resume=None):
        return sandbox.command(prompt, TOOLS, allowed, sandbox.NO_SETUP, a.model, a.effort, resume=resume,
                               dirs=[skill, cache], cli=a.claude)

    if a.dry:
        for n, title, q in todo:
            print("t%d %s: %s" % (n, title, q[:150]))
        first = cmd(PROMPT.format(skill=skill, task=todo[0][2]))
        print("\nthe first agent, in %s:" % os.path.join(out, "work", "t%d" % todo[0][0]))
        print(json.dumps(first, ensure_ascii=False, indent=1))
        return
    os.makedirs(cache, exist_ok=True)
    sandbox.log_start(out, a.claude, a.model)
    env = sandbox.agent_env(READ_PAGE_CACHE=cache)

    def run(task):
        n, title, question = task
        work = os.path.join(out, "work", "t%d" % n)
        t0 = time.time()
        ans = sandbox.run(cmd(PROMPT.format(skill=skill, task=question)), work,
                          os.path.join(out, "t%d-answer.jsonl" % n), env)
        lacking = sandbox.lacks(ans, TOOLS)
        why = ("exit %s" % ans["rc"] if ans["rc"] else "") or ("lacks %s" % ", ".join(lacking) if lacking else "")
        if why or not ans["session"]:
            rev = {"rc": -2, "result": "", "denials": []}
        else:
            rev = sandbox.run(cmd(QUESTIONNAIRE, resume=ans["session"]), work,
                              os.path.join(out, "t%d-review.jsonl" % n), env)
        rec = {"n": n, "title": title, "question": question, "seconds": round(time.time() - t0), "failed": why,
               "answer": ans, "review": {k: rev.get(k) for k in ("rc", "result", "denials")}}
        with open(os.path.join(out, "t%d.json" % n), "w", encoding="utf-8") as fh:
            json.dump(rec, fh, ensure_ascii=False, indent=1)
        return rec

    bad = []
    with concurrent.futures.ThreadPoolExecutor(max(1, a.parallel)) as ex:
        for rec in ex.map(run, todo):
            ans = rec["answer"]
            print("t%d %s: %ds, answer rc=%s calls=%d refused=%d, review rc=%s%s" % (
                rec["n"], rec["title"], rec["seconds"], ans["rc"], len(ans["calls"]), len(ans["denials"]),
                rec["review"]["rc"], "  FAILED: " + rec["failed"] if rec["failed"] else ""), flush=True)
            if rec["failed"]:
                bad.append("t%d" % rec["n"])
    print("%d tasks, %d failed%s" % (len(todo), len(bad), " (%s)" % ", ".join(bad) if bad else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
