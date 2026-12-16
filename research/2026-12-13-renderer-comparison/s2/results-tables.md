# S2 results: generated tables

Written by `results.py` from the run records, the checker's output and the inventory. Do not edit by hand; [`results.md`](results.md) explains them.

## Build time and size (T, Z, P)

Timed builds as committed: four CPUs, no network, median of three, interleaved, each on a quiet machine. A failed timed build fails T, Z and P whatever its values.

| | MyST | Quarto |
|---|---|---|
| Runs, controls only (F) | 1.6, 1.5, 1.6 s | 4.3, 4.2, 4.3 s |
| Runs, corpus A | 15.8, 16.3, 16.7 s | 79.9, 83.6, 85.5 s |
| Runs, corpus B | 195.4, 213.1, 197.6 s | 1800.1, 1800.1, 1800.2 s |
| Exit codes F / A / B | 0, 0, 0 / 0, 0, 0 / 0, 0, 0 | 0, 0, 0 / 1, 1, 1 / -9, -9, -9 |
| Pages missing F / A / B | 0, 0, 0 / 0, 0, 0 / 0, 0, 0 | 0, 0, 0 / 30, 30, 30 / 1002, 1002, 1002 |
| Load average at the start of each run, F / A / B | 0.13, 0.27, 0.32 / 0.38, 0.47, 0.47 / 0.47, 0.51, 0.48 | 0.20, 0.27, 0.32 / 0.47, 0.47, 0.47 / 0.48, 0.47, 0.49 |
| Runs discarded for overlapping load and rerun, F / A / B | 0 / 0 / 0 | 0 / 7 / 0 |
| Corpus B runs stopped at the time limit | 0 of 3 (limit 1800 s) | 3 of 3 (limit 1800 s) |
| Medians F / A / B | 1.6 s / 16.3 s / 197.6 s | 4.3 s / 83.6 s / 1800.1 s |
| **T:** projected time for 1,000 (line 600 s) | 197.6 s | none: the timed builds failed |
| Peak memory, corpus A runs | 1.52, 1.56, 1.48 GB | 0.90, 0.84, 0.83 GB |
| Peak memory, corpus B runs | 4.99, 5.05, 5.00 GB | 1.45, 1.47, 1.40 GB |
| **T:** highest peak memory of the corpus B runs (line 16 GB) | 5.047 GB | none: the timed builds failed |
| Size F / A / B | 0.018 GB / 0.211 GB / 1.826 GB | 0.011 GB / 0.109 GB / 0.000 GB |
| Files F / A / B | 421 / 1,233 / 3,897 | 261 / 777 / 0 |
| **Z:** projected files (line 100,000) | 7,671 | none: the timed builds failed |
| **Z:** largest file in corpus B (line 100 MiB) | 21.6 MiB | none: the timed builds failed |
| **P:** projected size, with the `.ipynb` copies (line 10^9 bytes) | 1.826 GB | none: the timed builds failed |
| Projected size without the `.ipynb` copies | 1.272 GB | none: the timed builds failed |

- Corpus A by kind of file, myst: css 3 files, 0.2 MB; font 67 files, 1.2 MB; html 142 files, 73.3 MB; image 431 files, 24.0 MB; ipynb 114 files, 62.6 MB; js 317 files, 11.8 MB; json 147 files, 36.0 MB; other 12 files, 1.6 MB.
- Corpus B by kind of file, myst: css 3 files, 0.2 MB; font 67 files, 1.2 MB; html 1,030 files, 971.4 MB; image 431 files, 24.0 MB; ipynb 1,002 files, 553.7 MB; js 317 files, 11.8 MB; json 1,035 files, 261.5 MB; other 12 files, 1.7 MB.
- Corpus A by kind of file, quarto: css 4 files, 0.6 MB; font 106 files, 1.8 MB; html 84 files, 17.9 MB; image 331 files, 18.2 MB; ipynb 114 files, 62.6 MB; js 117 files, 3.9 MB; json 19 files, 4.5 MB; other 2 files, 0.0 MB.

- Projected size for 1,000 notebooks by kind, scaling corpus A, myst: css 0.000 GB; font 0.001 GB; html 0.652 GB; image 0.214 GB; ipynb 0.559 GB; js 0.012 GB; json 0.290 GB; other 0.014 GB.

- Notebooks at which the myst site reaches 10^9 bytes, scaling corpus A: 570; without the `.ipynb` copies, 843.

## Quarto without the notebooks that stop its build

Not a measurement of T, Z or P, which the failed builds fail; it shows what the build does without the notebooks named. Left out: 008, 098, 104.

- Untimed build (before the timed runs; machine not quiet): exit 0, 146.2 s, peak 1.02 GB, 111 notebooks, 0 pages missing, load at start 2.15, other build or browser processes during the run 14.
- Timed as committed, three runs on a quiet machine: 121.7, 126.1, 129.5 s; exit codes 0, 0, 0; pages missing 0, 0, 0; peaks 1.00, 1.01, 0.97 GB; load at start 0.48, 0.51, 0.49; runs discarded for load and rerun 0.
- Scaled as under T, over its 109 notebooks: F + (median − F) × 1000/109 = 1121.6 s for 1,000 notebooks (line 600 s); size 0.982 GB, without the `.ipynb` copies 0.470 GB (line 10^9 bytes); files 6,133; it reaches 10^9 bytes at 1,019 notebooks, and at 2,155 without the copies.
- Size: 0.117 GB in 901 files, largest 7.4 MiB; without the `.ipynb` copies 0.061 GB. By kind: css 4 files, 0.6 MB; font 106 files, 1.8 MB; html 112 files, 25.0 MB; image 426 files, 21.9 MB; ipynb 111 files, 55.8 MB; js 119 files, 3.9 MB; json 21 files, 7.8 MB; other 2 files, 0.0 MB.

The notebooks that stop Quarto's build, each rendered alone with the same configuration (untimed):

- 008: Pandoc does not finish. Rendered alone, a first attempt was stopped by hand after about 1,110 s, and a second, under a one-hour limit, was killed at 3,600 s (exit status 124 from `timeout`), with Pandoc using about 96% of one CPU throughout and its memory rising to about 1.3 GB. No page was written either time.
- 098: exit 1 after 1.1 to 1.5 s, with or without the listing page; one error line, a YAML parse error (js-yaml) raised while Quarto reads the notebook's metadata. In the corpus A build it stops the build at the listing page, which reads every notebook's metadata, so the listing page and every file after it in directory order (29 notebooks and the plain control) get no page.
- 104: exit 1 after 3.9 s; one error line, a TypeError raised while decoding the base64 data of an image output (the stack runs through Quarto's code for image outputs of code cells).

## Faults (R), corpus A, under the reference policy

Over the 110 distinct legacy notebooks (78 and 88 counted under 10 and 12): notebooks affected, then instances. MyST: the corpus A site as built by the timed runs. Quarto: the build without the notebooks that stop it, where those notebooks have no page (B1).

| Code | MyST notebooks | MyST instances | Quarto notebooks | Quarto instances |
|---|---|---|---|---|
| B1 | 0 | 0 | 3 | 3 |
| B2 | 1 | 1 | 0 | 0 |
| M1 | 5 | 13 | 16 | 388 |
| M2 | 5 | 18 | 2 | 4 |
| M3 | 14 | 22 | 1 | 2 |
| D1 | 7 | 7 | 27 | 104 |
| D2 | 0 | 0 | 0 | 0 |
| D3 | 0 | 0 | 0 | 0 |
| O1 | 11 | 44 | 9 | 28 |
| O2 | 0 | 0 | 0 | 0 |
| O3 | 1 | 4 | 1 | 4 |
| O4 | 0 | 0 | 15 | 98 |
| O5 | 0 | 0 | 3 | 9 |
| L1 | 3 | 3 | 72 | 72 |
| L2 | 0 | 0 | 0 | 0 |
| L3 | 0 | 0 | 0 | 0 |
| L4 | 1 | 4 | 9 | 35 |

- Quarto's counts cover the 107 notebooks with a page in that build. Of the 3 left out, 008 and 098 hold active content, so Quarto's O4 and O5 there are probably understated.
- Quarto's failed corpus A build itself, under B1 as defined (a build that exits non-zero gives every notebook B1): B1 110 / 110.

By kernel language: notebooks affected / instances.

| Code | MyST python | MyST julia | MyST matlab | MyST r | Quarto python | Quarto julia | Quarto matlab | Quarto r |
|---|---|---|---|---|---|---|---|---|
| B1 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 1 / 1 | 2 / 2 | 0 / 0 | 0 / 0 |
| B2 | 1 / 1 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| M1 | 5 / 13 | 0 / 0 | 0 / 0 | 0 / 0 | 12 / 97 | 2 / 288 | 2 / 3 | 0 / 0 |
| M2 | 4 / 8 | 1 / 10 | 0 / 0 | 0 / 0 | 2 / 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| M3 | 7 / 11 | 5 / 7 | 1 / 3 | 1 / 1 | 1 / 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| D1 | 7 / 7 | 0 / 0 | 0 / 0 | 0 / 0 | 19 / 82 | 2 / 13 | 5 / 8 | 1 / 1 |
| D2 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| D3 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| O1 | 9 / 32 | 2 / 12 | 0 / 0 | 0 / 0 | 8 / 26 | 1 / 2 | 0 / 0 | 0 / 0 |
| O2 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| O3 | 1 / 4 | 0 / 0 | 0 / 0 | 0 / 0 | 1 / 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| O4 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 12 / 60 | 3 / 38 | 0 / 0 | 0 / 0 |
| O5 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 1 / 1 | 2 / 8 | 0 / 0 | 0 / 0 |
| L1 | 2 / 2 | 0 / 0 | 1 / 1 | 0 / 0 | 47 / 47 | 16 / 16 | 7 / 7 | 2 / 2 |
| L2 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| L3 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| L4 | 1 / 4 | 0 / 0 | 0 / 0 | 0 / 0 | 7 / 26 | 0 / 0 | 1 / 1 | 1 / 8 |

Before and after the checker fixes of the two rounds of the phase 1 review and of the first review of the results, on the same builds: notebooks affected / instances. r0: the checker as committed (4b7807e); r1: the checker after review round 1 (2eced5e); r2: the checker after review round 2 (2387d5f); r3: the checker after the first review of the results (88945ad), as reported.

| Code | MyST r0 | MyST r1 | MyST r2 | MyST r3 | Quarto r0 | Quarto r1 | Quarto r2 | Quarto r3 |
|---|---|---|---|---|---|---|---|---|
| B1 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 3 / 3 | 3 / 3 | 3 / 3 | 3 / 3 |
| B2 | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 | 3 / 3 | 3 / 3 | 2 / 2 | 0 / 0 |
| M1 | 5 / 13 | 5 / 13 | 5 / 13 | 5 / 13 | 16 / 388 | 16 / 388 | 16 / 388 | 16 / 388 |
| M2 | 9 / 22 | 5 / 18 | 5 / 18 | 5 / 18 | 2 / 4 | 2 / 4 | 2 / 4 | 2 / 4 |
| M3 | 14 / 22 | 14 / 22 | 14 / 22 | 14 / 22 | 1 / 2 | 1 / 2 | 1 / 2 | 1 / 2 |
| D1 | 10 / 10 | 7 / 7 | 7 / 7 | 7 / 7 | 27 / 90 | 27 / 90 | 27 / 90 | 27 / 104 |
| D2 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| D3 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| O1 | 11 / 44 | 11 / 44 | 11 / 44 | 11 / 44 | 9 / 28 | 9 / 28 | 9 / 28 | 9 / 28 |
| O2 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| O3 | 1 / 4 | 1 / 4 | 1 / 4 | 1 / 4 | 1 / 4 | 1 / 4 | 1 / 4 | 1 / 4 |
| O4 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 15 / 98 | 15 / 98 | 15 / 98 | 15 / 98 |
| O5 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 3 / 9 | 3 / 9 | 3 / 9 | 3 / 9 |
| L1 | 3 / 3 | 3 / 3 | 3 / 3 | 3 / 3 | 72 / 72 | 72 / 72 | 72 / 72 | 72 / 72 |
| L2 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| L3 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| L4 | 1 / 4 | 1 / 4 | 1 / 4 | 1 / 4 | 9 / 40 | 9 / 40 | 9 / 40 | 9 / 35 |

- myst, r0: uncaught errors with and without the policy (B2) 1 on 1 notebooks; only under the policy (C) 0 on 0 notebooks; kept apart as offline: 0 errors on 0 notebooks.
- quarto, r0: uncaught errors with and without the policy (B2) 0 on 0 notebooks; only under the policy (C) 0 on 0 notebooks; kept apart as offline: 42 errors on 42 notebooks.
- myst, r1: uncaught errors with and without the policy (B2) 1 on 1 notebooks; only under the policy (C) 0 on 0 notebooks; template scripts from another origin with no local copy on 0 notebooks.
- quarto, r1: uncaught errors with and without the policy (B2) 0 on 0 notebooks; only under the policy (C) 42 on 42 notebooks; template scripts from another origin with no local copy on 5 notebooks (013, 025, 049, 064, 111).
- myst, r2: uncaught errors with and without the policy (B2) 1 on 1 notebooks; only under the policy (C) 0 on 0 notebooks; template scripts from another origin with no local copy on 0 notebooks.
- quarto, r2: uncaught errors with and without the policy (B2) 0 on 0 notebooks; only under the policy (C) 42 on 42 notebooks; template scripts from another origin with no local copy on 5 notebooks (013, 025, 049, 064, 111).
- myst, r3: uncaught errors with and without the policy (B2) 1 on 1 notebooks; only under the policy (C) 0 on 0 notebooks; template scripts from another origin with no local copy on 0 notebooks.
- quarto, r3: uncaught errors with and without the policy (B2) 0 on 0 notebooks; only under the policy (C) 42 on 42 notebooks; template scripts from another origin with no local copy on 5 notebooks (013, 025, 049, 064, 111).

On the controls (the tools' own faults, apart from the legacy notebooks), after the fixes:

- myst, plain-control: M2 1, O3 1.
- myst, active-control: M2 1, O3 1.
- quarto, plain-control: M1 1.
- quarto, active-control: M1 1, O4 6, O5 1.

Reference pages that failed: none.

## Build logs (R), counted by script

Error and warning lines in the log each last timed run kept, by the five versions of `build.py`'s count. The four corrections change how lines are counted, not the builds. A Quarto corpus B run stopped at the time limit leaves the log written until then.

| Log | Count | MyST errors | MyST warnings | MyST notebooks with a line | Quarto errors | Quarto warnings | Quarto notebooks with a line |
|---|---|---|---|---|---|---|---|
| corpus A | as first committed (4b7807e) | 121 | 271 | 38 | 0 | 0 | 0 |
| corpus A | after the first correction (9625018) | 121 | 271 | 38 | 1 | 140 | 21 |
| corpus A | after the second correction (73083ec) | 121 | 271 | 38 | 1 | 140 | 20 |
| corpus A | after review round 2, F1 (a950622) | 121 | 271 | 38 | 1 | 140 | 10 |
| corpus A | after the confirming review of F1 (df747bb), as reported | 121 | 271 | 38 | 1 | 140 | 20 |
| corpus A without 008, 098, 104 (Quarto only) | as first committed (4b7807e) | n/a | n/a | n/a | 0 | 0 | 0 |
| corpus A without 008, 098, 104 (Quarto only) | after the first correction (9625018) | n/a | n/a | n/a | 0 | 144 | 22 |
| corpus A without 008, 098, 104 (Quarto only) | after the second correction (73083ec) | n/a | n/a | n/a | 0 | 144 | 22 |
| corpus A without 008, 098, 104 (Quarto only) | after review round 2, F1 (a950622) | n/a | n/a | n/a | 0 | 144 | 11 |
| corpus A without 008, 098, 104 (Quarto only) | after the confirming review of F1 (df747bb), as reported | n/a | n/a | n/a | 0 | 144 | 22 |
| corpus B | as first committed (4b7807e) | 1057 | 2327 | 332 | 0 | 0 | 0 |
| corpus B | after the first correction (9625018) | 1057 | 2327 | 332 | 0 | 90 | 3 |
| corpus B | after the second correction (73083ec) | 1057 | 2327 | 332 | 0 | 90 | 3 |
| corpus B | after review round 2, F1 (a950622) | 1057 | 2327 | 332 | 0 | 90 | 3 |
| corpus B | after the confirming review of F1 (df747bb), as reported | 1057 | 2327 | 332 | 0 | 90 | 3 |

MyST's error lines for remote images it could not download (the builds have no network) name a hash and the URL, not the notebook, so the count per notebook misses them. Matched to notebooks by URL, by script: 26 lines on 7 notebooks (012: 6, 020: 3, 024: 2, 027: 4, 041: 2, 048: 6, 060: 3); 10 lines matched no notebook. `results.csv` gives them per notebook apart from the count. The lines name 21 distinct URLs in corpus A, and corpus B's 324 such lines name 21; a build with network would save each image it can fetch into the site.

## Content security policy (C), corpus A sites, under the reference policy

- **myst:** functional checks maths pass, links pass, listing pass, search pass (open site: listing reaches 114, search finds 2; under the policy: 114 and 2). Tool violations on 0 pages (0 in all; baseline pages plain-control 0, listing 0, search 0). Tool violations triggered by content on 0 pages (0). Notebook violations on 0 legacy pages (0). Unattributed on 0 pages (0).
- **quarto:** functional checks maths pass, links pass, listing pass, search pass (open site: listing reaches 112, search finds 2; under the policy: 112 and 2). Tool violations on 113 pages (381 in all; baseline pages plain-control 5, listing 3, search 5). Tool violations triggered by content on 4 pages (4). Notebook violations on 13 legacy pages (87). Unattributed on 0 pages (0).

Violations by directive, category of the blocked source and place, myst: pages.

- none

Violations by directive, category of the blocked source and place, quarto: pages.

- script-src-attr, inline, content: 4
- script-src-attr, inline, template: 113
- script-src-elem, inline, content: 14
- script-src-elem, other-origin, content: 1
- script-src-elem, other-origin, template: 102
- worker-src, blob, template: 88

## Hard lines

| Line | MyST | Quarto |
|---|---|---|
| R | met: every build exits 0 with a page for every notebook | **not met**: the timed builds failed (corpus A: exit 1, 1, 1, pages missing 30, 30, 30; corpus B: exit -9, -9, -9, pages missing 1002, 1002, 1002, 3 stopped at the 1800 s limit) |
| T | met: 197.6 s (margin 402.4 s); peak 5.047 GB (margin 10.953 GB) | **not met**: the timed builds failed (corpus A: exit 1, 1, 1, pages missing 30, 30, 30; corpus B: exit -9, -9, -9, pages missing 1002, 1002, 1002, 3 stopped at the 1800 s limit) |
| Z | met: 7,671 files (margin 92,329); largest 21.6 MiB (margin 78.4 MiB) | **not met**: the timed builds failed (corpus A: exit 1, 1, 1, pages missing 30, 30, 30; corpus B: exit -9, -9, -9, pages missing 1002, 1002, 1002, 3 stopped at the 1800 s limit) |
| P | **not met**: 1.826 GB (margin -0.826 GB) | **not met**: the timed builds failed (corpus A: exit 1, 1, 1, pages missing 30, 30, 30; corpus B: exit -9, -9, -9, pages missing 1002, 1002, 1002, 3 stopped at the 1800 s limit) |
| C | met: 0 tool violations; functional checks all pass | **not met**: 381 tool violations, measured on the build without the notebooks that stop it; functional checks all pass |

