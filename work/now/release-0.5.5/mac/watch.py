"""watch.py: waits for the tries on the branch ci-mac and ends with a line on what happened: a Mac was given and its job
has finished, a try ended and started no other, or one has gone on for six hours. It looks every ten minutes.
`--seen ID`, as often as needed, leaves out a job already read; `--once` looks once."""
import datetime
import json
import subprocess
import sys
import time

REPO = "Elexort/read-page"


def api(path):
    p = subprocess.run(["gh", "api", "repos/%s/%s" % (REPO, path)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8")
    return json.loads(p.stdout) if p.returncode == 0 else None       # no network for a while: look again later


def look(seen):
    runs = api("actions/runs?branch=ci-mac&event=workflow_dispatch&per_page=10")
    if runs is None:
        return ""
    runs = runs["workflow_runs"]
    for r in runs:
        for j in (api("actions/runs/%d/jobs" % r["id"]) or {}).get("jobs", []):
            if j["name"].startswith("suites (macos") and j["steps"] and j["status"] == "completed" and j["id"] not in seen:
                return "GIVEN: %s, %s, job %d of run %d (%s)" % (j["name"], j["conclusion"], j["id"], r["id"], r["display_title"])
    if runs and runs[0]["status"] == "completed":
        ended = datetime.datetime.strptime(runs[0]["updated_at"], "%Y-%m-%dT%H:%M:%SZ")
        if datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) - ended > datetime.timedelta(minutes=20):
            return "STOPPED: %s ended at %s and started no other" % (runs[0]["display_title"], runs[0]["updated_at"])
        return ""
    if runs and datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) \
            - datetime.datetime.strptime(runs[0]["created_at"], "%Y-%m-%dT%H:%M:%SZ") > datetime.timedelta(hours=6):
        return "STUCK: %s has gone on since %s" % (runs[0]["display_title"], runs[0]["created_at"])
    return ""


if __name__ == "__main__":
    skip = {int(b) for a, b in zip(sys.argv, sys.argv[1:]) if a == "--seen"}
    while True:
        said = look(skip)
        if said:
            print(said)
            break
        if "--once" in sys.argv:
            print("nothing yet")
            break
        time.sleep(600)
