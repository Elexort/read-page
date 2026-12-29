# The last check: our own answers read in every program (the second part of the task, as given)

1. A series `own` in `tools/callers/run.py`: each program (its shell, its MCP; the sub-agent and the program's own sandbox
   where the stand has them) really reads generated pages with the skill of this checkout: local .html files of 5 000,
   20 000, 28 000 and 100 000 characters, English and Russian (paragraphs of 300-600 characters, plain words), for a longer
   one the first answer and then the command or call under `next:`, twice. Over MCP the server under the program's own client
   name, `read_url` then `read` as `next:` says. If the server refuses a file outside its cache, the pages are served on
   127.0.0.1 in the container. Recorded for each answer: whom callers.py named, bytes and characters sent, whether the model
   got it whole, whether the page came whole in one answer, whether `--chars`/`chars=` stands in it.
2. It passes when every answer came whole in every program, a recognised one's `next:` names no size, a program with a `+`
   or no row gets at most 7 900 characters and the size named. Anything else is a finding: say where the fault is, do not
   mend `scripts/`.
3. `signs` and `sandbox` again on the new callers.py, and the counts of the report's column "`callers.py` today" anew.
4. `docs/callers.md` for the series; own files committed by name; images removed; `state.md`. Results into `own.md` here: one
   table (program, way, whom it named, pages of the four sizes en / ru: answers needed, largest answer in the program's own
   unit against its limit, whole or not) and the findings, short.

The last line of `state.md`: DONE, only when all of this is committed. At most three containers at once.
