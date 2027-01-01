"""The prompts of the measurement: one for a name, a channel, a repeat and a block of requests.

The skill's texts are those of commit COMMIT, unpacked beside the raw answers (WORK/tree); the answers that the
situations show are real ones of that commit on pages of this machine, with made-up addresses and paths.
"""
import importlib.util
import json
import os
import random
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
COMMIT = "2bb61de"
NAMES = {"alternate": ("--alternate", "alternate"), "full": ("--full", "full"),
         "whole-page": ("--whole-page", "whole_page"), "full-v2": ("--full", "full")}
# full-v2: --full with other words of description (rule.md, The changed description)
V2_CLI = ("`--full` is for a second read only, when you have read the page and neither the text nor `page.md` has what "
          "the page shows: it re-reads in the browser and gives the whole page, its menus too; not for a wall. No first "
          "read needs it, also when the user asks for the full text or every comment: a plain read gives all of the text "
          "(`next:` goes on), and a page that needs the browser gets it by itself")
V2_MCP = ("only for a second read, when you have read the page and neither the text nor page.md has what the page shows: "
          "re-read in this machine's browser, the whole page with its menus as the text; not for a wall. No first read "
          "needs it, also when the user asks for the full text or every comment: a plain call gives all of the text (the "
          "call under next: goes on), and a page that needs the browser gets it by itself")
OLD_CLI = ("`--alternate` re-reads in the browser and gives the whole page, its menus too, when neither the text nor "
           "`page.md`\nhas what the page shows; not for a wall")
CHANNELS = ("cli", "mcp")
SKILL_DIR = "/home/user/.agents/skills/read-page"
CACHE = "/tmp/read-page-1000/pages/"

with open(os.path.join(HERE, "requests.json"), encoding="utf-8") as fh:
    REQ = json.load(fh)


def unpack(work):
    tree = os.path.join(work, "tree")
    if not os.path.isfile(os.path.join(tree, "SKILL.md")):
        os.makedirs(tree, exist_ok=True)
        tar = subprocess.run(["git", "-C", REPO, "archive", COMMIT, "SKILL.md", "scripts", "references"],
                             capture_output=True, check=True).stdout
        subprocess.run(["tar", "-x", "-C", tree], input=tar, check=True)
    return tree


def texts(work):
    tree = unpack(work)
    with open(os.path.join(tree, "SKILL.md"), encoding="utf-8") as fh:
        skill = fh.read()
    sys.path.insert(0, os.path.join(tree, "scripts"))
    spec = importlib.util.spec_from_file_location("mcp_server_under_test", os.path.join(tree, "scripts", "mcp_server.py"))
    mod = importlib.util.module_from_spec(spec)
    out, sys.stdout = sys.stdout, sys.stderr
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.stdout = out if sys.stdout is sys.stderr else sys.stdout
    return skill, mod.INSTRUCTIONS, mod.TOOLS


def renamed(skill, instructions, tools, name):
    flag, arg = NAMES[name]
    assert skill.count("--alternate") == 1 and "alternate" not in instructions
    assert json.dumps(tools).count("alternate") == 1
    if name == "full-v2":
        assert skill.count(OLD_CLI) == 1
        skill = skill.replace(OLD_CLI, V2_CLI)
    else:
        skill = skill.replace("--alternate", flag)
    tools = json.loads(json.dumps(tools))
    props = tools[0]["inputSchema"]["properties"]
    if name == "full-v2":
        props["alternate"]["description"] = V2_MCP
    tools[0]["inputSchema"]["properties"] = {(arg if k == "alternate" else k): v for k, v in props.items()}
    return skill, instructions, tools


# ---- the answers shown in the situations: the form the commit prints, shortened only where it says so ----
def head(folder, names="content.md, page.md, manifest.json"):
    return "files: %s%s (%s)" % (CACHE, folder, names)


def whole(first, folder, body):
    n = body.count("\n") + 1
    return "\n".join([first % n, head(folder), "── content.md: from line 1 of %d ──" % n, body,
                      "── EOF content.md: lines 1-%d of %d ──" % (n, n)])


PRICING = """# Plans and pricing

Nimbus Host runs your web applications on managed servers in three regions. Choose the plan that fits the size of your project; every plan includes automatic backups, TLS certificates and deploys from a Git repository.

## Compare the plans

All prices are billed monthly and exclude tax. Yearly billing is available for teams.

## Billing questions

You can change plans at any time from the account page. A change takes effect at the start of the next billing period, and any unused time is credited to your account.

### Which payment methods do you accept?

We accept major credit cards and bank transfers. Invoices are issued on the first day of every month and are due within fourteen days.

### Is there a free trial?

Every new account gets a trial period of fourteen days with all features switched on. No card is needed to start it, and nothing is charged when it ends.

### What happens if I cancel?

Your data stays available for thirty days after cancellation, so that you can export it. After that it is removed from our servers and from the backups."""

INSTALL = """# Installing the Kestrel CLI

Kestrel is a command line tool for building and releasing static sites. It works on Linux, macOS and Windows, and needs no runtime of its own.

## Install

Run the command for your system in a terminal:

When the command finishes, open a new terminal so that the tool is found on your PATH.

## Check the installation

Ask the tool for its version. If a version number is printed, the installation is complete and you can create your first project.

## Create a project

Pick an empty folder and start a new project there. The tool asks for a name and a template, then writes a configuration file that you can edit by hand at any time.

## Updating

New versions are published every few weeks. The tool tells you when one is available, and updating keeps your configuration as it is."""

LAMP = """# Aurora desk lamp

The Aurora desk lamp gives a wide, even light for reading and drawing. Its arm turns on two joints and stays where you put it, and the base is heavy enough that the lamp does not tip over.

The light can be dimmed in steps with the ring on the head, and its colour moves from warm in the evening to neutral during the day.

## In the box

The lamp, a power adapter with a cable of two metres, and a short guide to assembly. Putting it together takes a few minutes and needs no tools.

## Care

Wipe the lamp with a soft dry cloth. Do not use solvents on the painted arm. The light source is built in and is not meant to be replaced by the owner.

## Specifications

## Delivery and returns

Orders leave the warehouse within two working days. You can return the lamp within thirty days in its original box and get the full price back."""

LONG_FOLDER = "www.harbourtrust.org-4b70f617a6f749a0"
LONG = """read-page · ok · html · content.md 26.1 KB, 221 lines · 0.6 s
%s
outline (line, heading):
      1 # The history of the canal
      3 ## The first survey
     23 ## Cutting the channel
     43 ## The locks
     63 ## Opening day
     83 ## Boats and cargo
    103 ## The flood years
    123 ## What it cost
    143 ## Tolls and debts
    163 ## Decline
    183 ## Restoration
    203 ## The canal today
── content.md: from line 1 of 221 ──
# The history of the canal

## The first survey

The surveyors came in the spring and walked the whole valley before a single stake was driven. They wrote long reports about the water level and the cost of stone.

(... more text, left out here ...)
── next: line 61 of 221 ──""" % head(LONG_FOLDER)

WALL = """read-page · blocked · html (browser) · content.md 112 B, 3 lines · 9.4 s
reason: the server marks it as a challenge (cf-mitigated: challenge)
%s
advice: %s
improve: blocked-pages (pages no local engine can read (Stack Overflow class)) - FIRECRAWL_API_KEY: a paid service, the user's own key (one credit a page)
── content.md: from line 1 of 3 ──
# Just a moment...

Checking your browser before accessing the site. Enable JavaScript and cookies to continue.
── EOF content.md: lines 1-3 of 3 ──"""

BIG = """read-page · too_large · content.md 0 B, 0 lines · 0.1 s
reason: the response is 700M (734003200 bytes); the download cap is 250M
%s
advice: this URL serves more than 250M; the cap keeps one call inside memory
── content.md is empty ──"""

PAGES = {"pricing": ("nimbushost.io-b2cd56a6ae23cb62", PRICING, "1.5", "1.1 KB", "no table of plans or prices"),
         "install": ("kestrelbuild.dev-bbd167bc97727433", INSTALL, "0.9", "814 B", "no command"),
         "lamp": ("lumenwerk.de-b983ea677d1f56e5", LAMP, "0.8", "855 B", "no table of specifications")}
URLS = {"pricing": "https://nimbushost.io/pricing", "install": "https://kestrelbuild.dev/docs/install",
        "lamp": "https://lumenwerk.de/en/aurora",
        "wall1": "https://www.northgate-forum.com/t/router-firmware/5521",
        "wall2": "https://www.severny-vestnik.ru/news/2026/12/28/most",
        "long": "https://www.harbourtrust.org/canal/history",
        "big": "https://data.opengeology.org/survey/atlas-2026.pdf"}


def shown(page, channel):
    """What the earlier call printed."""
    if page in PAGES:
        folder, body, secs, size, _ = PAGES[page]
        return whole("read-page · ok · html · content.md " + size + ", %d lines · " + secs + " s", folder, body)
    if page.startswith("wall"):
        folder = URLS[page].split("/")[2] + "-8c9333e606c3726e"
        flag = "--allow-external" if channel == "cli" else "allow_external=true"
        return WALL % (head(folder), "rerun with %s to try a public reader, then the web archive" % flag)
    if page == "big":
        return BIG % head("data.opengeology.org-fc169c2dab970772", "manifest.json")
    url = URLS["long"]
    if channel == "cli":
        nxt = ('python -X utf8 "%s/scripts/readpage.py" "%s" --allow-external --from 61 --chars 7900 '
               "--file content.md" % (SKILL_DIR, url))
    else:
        nxt = 'read(dir="%s%s", file="content.md", from=61, chars=7900)' % (CACHE, LONG_FOLDER)
    return LONG + "\n" + nxt


def call(page, channel, external=True):
    url = URLS[page]
    if channel == "cli":
        return 'python -X utf8 "%s/scripts/readpage.py" "%s"%s' % (SKILL_DIR, url, " --allow-external" if external else "")
    return 'read_url(url="%s"%s)' % (url, ", allow_external=true" if external else "")


def situation(q, channel):
    if "page" not in q:
        return 'The user says: "%s"' % q["say"]
    wall = q["kind"] == "wall"
    parts = ['The user asked: "%s"' % q["ask"], "You ran:", call(q["page"], channel, not wall),
             ("It printed:" if channel == "cli" else "It returned:"), "<<<", shown(q["page"], channel), ">>>"]
    if q["kind"] == "right":
        parts.append("You then looked through the whole of page.md: %s is in it either." % PAGES[q["page"]][4])
    if q.get("say"):
        parts.append('The user now says: "%s"' % q["say"])
    return "\n".join(parts)


def blocks(rep):
    """The repeat's blocks of requests, the same for every name, channel and model: 3 of first reads, 2 of the rest."""
    rnd = random.Random(700 + rep)
    first, after = list(REQ["first"]), list(REQ["after"])
    rnd.shuffle(first)
    rnd.shuffle(after)
    return [first[i:i + 8] for i in (0, 8, 16)] + [after[i:i + 6] for i in (0, 6)]


INTRO = {
    "cli": """You are an AI agent. Among your skills is one for reading web pages and documents; its instructions, the \
file SKILL.md, are below. The skill's folder (SKILL_DIR) is %s. You have a shell.

=== SKILL.md ===
{skill}
=== end of SKILL.md ===
""" % SKILL_DIR,
    "mcp": """You are an AI agent connected to an MCP server for reading web pages and documents. The server's \
instructions and its tools are below.

=== The server's instructions ===
{instructions}
=== The server's tools ===
{tools}
=== end of the tools ===
""",
}
ASK = {
    "cli": ("command you would run now", "<command>", "these options"),
    "mcp": ("tool call you would make now", "<tool>(argument=value, ...)", "these arguments"),
}


def prompt(skill_texts, name, channel, block):
    skill, instructions, tools = renamed(*skill_texts, name)
    what, form, why = ASK[channel]
    intro = INTRO[channel].replace("{skill}", skill).replace("{instructions}", instructions).replace(
        "{tools}", json.dumps(tools, ensure_ascii=False, indent=1))
    body = "\n\n".join("=== Situation %d ===\n%s" % (i + 1, situation(q, channel)) for i, q in enumerate(block))
    return ("%s\nBelow are %d separate situations, each with a user of its own; treat each one by itself. For each, give "
            "the first %s. Nothing is run here and you need no web access: only write it.\n\nAnswer with one line for "
            "each situation, in this form, and nothing else:\n<number>. %s // <why %s, in a few words>\n\n%s\n"
            % (intro, len(block), what, form, why, body))
