# A weak laptop: what the emulation gave, to hold a real one against

The profiles, the model and what the emulation cannot show: `docs/deadline.md`, A weak laptop. Recorded on 2026-11-23.

Measured under the emulation, five reads one at a time, two and four at once, two rounds: nothing failed and nothing
crawled under 4 GB; four reads at once held 2.1 GB of commit and 1.8 GB of RAM, the PDF layout model 1.0 GB alone, and
8 GB changed no time. One read at a time no step reached its bound on `e4` or `e2c`. Warm, the eMMC cap changed
nothing; a cold first read took 0.1-6.1 s more under it, the browser's 182 MB in 7 900 disk reads the most.
