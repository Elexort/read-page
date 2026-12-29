# The signs by which a program can be told: a search, and a matrix

A second task for whoever built the stand (`tools/callers/`). Point 3 of `../brief.md` was made wider: read it again,
it lists what to try and the method. The developer wants tricks by which more programs are told with certainty, where
there is no obvious way.

`scripts/callers.py` stays mine; I have taken your corrections of the table and am changing the code beside you. You
propose, and commit your own files by name.

## What to do

1. `tools/callers/look.py`: records the whole fingerprint of a process that the program started: everything of point 3's
   list that exists on Linux. Each process above with its command line; what the standard streams are and who holds or
   made their other end; what the program changed in PATH and in the environment against a clean start (names, and the
   values of those that hold no private thing: PAGER, GIT_PAGER, TERM, NO_COLOR, COLUMNS and the like); cgroup,
   namespaces, session, process group, terminal and its size, user; the script's path as given. For the MCP server: its
   parent, the holder of its stdin, and the raw first requests (`initialize` with its capabilities and protocol version,
   the order of the first ones, the form of ids, `_meta`).
2. The stand records it (a series `signs`) in every program it can run, in the foreground, in the background and in a
   sub-agent where there is one; and outside every program: a login shell on a terminal, `sh -c` with pipes, cron-like
   with nothing, tmux.
3. The hard cases, for every program where they can be had:
   - one inside another: inner programs that set no variable (Cline CLI, Droid, Aider) and some that do, with the
     outer's variables in the environment and an outer process above. A stand-in for the outer process (a shell copied to
     a file named `claude`, with its variables) is enough; say so;
   - the program's own sandbox where it has one that runs in a container (Codex, Claude Code with bubblewrap, Gemini):
     the chain ends early there. Try to give the container what it needs; no longer than it deserves;
   - a command that detaches itself (`setsid`, `nohup ... &`, tmux) and one whose output is piped or sent to a file.
4. The matrix, programs x signs: a sign counts only if it is there in its own program in every case and nowhere else. For
   each program the least set of signs that tells it for certain in all cases, and what no sign tells. Above all: which
   signs still work where the chain ends early AND variables are inherited or missing.
5. Count: of the programs of the table, how many are told for certain by variables alone, how many by the chain and the
   variables as `callers.py` does today, how many with the signs you propose; for each one left out, what was tried.
6. What each sign costs in milliseconds (finding the holder of a pipe among all of `/proc` may cost too much: measure it
   with some 500 processes).

The programs that ask for a login start at least their process: what can be told of them from their files (names of
processes, wrappers in the bundle) goes in, marked as read and not seen. Of Windows and macOS say only what follows from
the programs' code that you have at hand.

Limits of what will be built: some 20 ms in all, never raises, no walk through folders, of other programs' files names and
dates alone, never what they hold.

## The result

`work/caller-size/signs/report.md`, at most some 100 lines: the matrix, the counts, the proposed signs with the exact
text to look for, in the order of their worth. Constraints of the first brief hold (containers `cs-*`, at most three
processes, nothing personal in git). When you are done, and not before, write the last line `DONE` into
`work/caller-size/signs/state.md`: I wait for that line. Commit all of it.
