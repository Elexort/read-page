"""After a try: start the next one for the runners that were not given. Nothing is started once every kind of Mac was given,
when the branch has moved on (its new head has started tries of its own), or past the last day."""
import datetime
import json
import os
import subprocess


def gh(*args):
    return subprocess.run(("gh",) + args, check=True, stdout=subprocess.PIPE, universal_newlines=True).stdout


def left(jobs):
    """The runners to try again. One Mac of a kind is enough: a second with Apple's processor would check the same."""
    tried = [(j["labels"][0], bool(j["steps"])) for j in jobs if j["name"].startswith("suites")]
    given = {"intel" in os_ for os_, got in tried if got}
    return [os_ for os_, got in tried if ("intel" in os_) not in given]


def main():
    env = os.environ
    repo, branch = env["GITHUB_REPOSITORY"], env["GITHUB_REF_NAME"]
    run = json.loads(gh("api", "repos/%s/actions/runs/%s/jobs?per_page=100" % (repo, env["GITHUB_RUN_ID"])))
    todo = left(run["jobs"])
    if not todo:
        return print("every kind was given: nothing to try again")
    if json.loads(gh("api", "repos/%s/commits/%s" % (repo, branch)))["sha"] != env["GITHUB_SHA"]:
        return print("the branch has moved on: its own tries go on")
    if datetime.datetime.now(datetime.timezone.utc).date().isoformat() > env["LAST_DAY"]:
        return print("past the last day")
    gh("workflow", "run", "mac.yml", "--ref", branch, "-f", "os=" + json.dumps(todo), "-f", "try=%d" % (int(env["TRY"]) + 1))
    print("next: " + ", ".join(todo))


if __name__ == "__main__":
    main()
