# S2 results: MyST and Quarto on the legacy notebooks

Written on 14 December 2026 for step S2 of QuantEcon/project-notes#12. Results are
reported against [`criteria.md`](../criteria.md) as frozen at `3384c8c`, with the
configurations, selectors and checker of [`settled.md`](settled.md). Notebooks are named
by index only. This is advice for the owner's decision in QuantEcon/project-notes#43, not
a ruling. The pick at the end stays provisional until the owner has looked at the
verification sample (`criteria.md`, section 6).

The tables are generated: [`results-tables.md`](results-tables.md) (all the values below,
and more) and [`results.csv`](results.csv) (one row per legacy notebook), both written by
[`results.py`](results.py) from the run records, the checker's output and the inventory.

## Hard lines

| Line | MyST | Quarto |
|---|---|---|
| R: a page for every notebook, build exits 0 | **met** | **not met:** every corpus A and corpus B build fails (see below) |
| T: projected time ≤ 600 s, corpus B peak ≤ 16 GB | **met:** 197.6 s (margin 402.4 s); peak 5.047 GB (margin 10.953 GB) | **not met:** the timed builds fail: corpus A exits 1 in every run, and every corpus B run was stopped at the 1,800 s limit |
| Z: ≤ 100,000 files, no file over 100 MiB | **met:** 7,671 files (margin 92,329); largest 21.6 MiB (margin 78.4 MiB) | **not met:** the timed builds fail |
| P: projected size ≤ 10^9 bytes | **not met:** 1.826 GB (margin −0.826 GB); 1.272 GB without the `.ipynb` copies | **not met:** the timed builds fail |
| C: no tool violation, functional checks pass | **met:** no violation of any class on any page; all four checks pass | **not met:** 381 tool violations on 113 pages; all four checks pass |

**Neither tool meets every hard line.** MyST misses one, P. Quarto misses all five: its
builds stop on three of the 112 notebooks, which fails R, T, Z and P, and its template
breaks the reference policy, which fails C.

## How the builds were run

As settled before the first legacy build (`settled.md`): mystmd 1.15.0 with the manual
theme, unpatched; Quarto 1.11.9; nbconvert 7.18.0 for the reference. No notebook was
executed and no kernel could be used. Corpus A is the 112 legacy notebooks plus the two
controls (114); corpus B is the 1,000 copies of rule 6 plus the two controls (1,002); the
controls-only build (F) has the two controls. Each timed build ran with `build.py`: four
CPUs (`taskset -c 0-3`), no network, `/usr/bin/time -v`, peak memory as the summed
resident set size of the process tree every 100 ms, after the clean of criterion T. Three
runs of each, tools interleaved (MyST 1, Quarto 1, MyST 2, ...), each started only once
the 1-minute load average was below 0.5 and no other build or browser process ran; a run
during which one ran was discarded and run again (see "Discarded runs"). From corpus B on,
each timed build had a wall-clock limit of 1,800 s (rule 1 deviation 2). S2 read no legacy
page, log line or screenshot: pages and logs were parsed by script, so the causes of the
faults below are counted, not examined.

After measuring, each corpus B build was deleted.

## R: pages and faults

**MyST** builds every page of corpus A and corpus B, exit 0 in every timed run.

**Quarto** fails every corpus A and corpus B build. It renders the files of a site one
after another in directory order and stops at the first that fails. Three notebooks stop
it; each was rendered alone, with the same configuration, untimed:

- **098:** exit 1 after 1.1 to 1.5 s, with or without the listing page: one error line, a
  YAML parse error raised while Quarto reads the notebook's metadata. In the corpus A
  build this stops the build at the listing page, which reads every notebook's metadata,
  so the listing page and the 30 files after it (29 notebooks and the plain control) get
  no page, and there is no search index. Exit 1 in all three timed runs, 30 pages
  missing each time.
- **104:** exit 1 after 3.9 s: one error line, a TypeError raised while decoding the
  base64 data of an image output, in Quarto's code for image outputs.
- **008:** Pandoc does not finish. Rendered alone, a first attempt was stopped by hand
  after about 1,110 s, and a second, under a one-hour limit, was killed at 3,600 s (exit
  status 124 from `timeout`). Pandoc used about 96% of one CPU throughout, its memory
  rising to about 1.3 GB, and no page was written.
- In corpus B, a copy of 008 is the 36th file Quarto renders, before the first copy of
  104 (143rd) or 098 (146th). All three corpus B runs were stopped at the 1,800 s limit
  (exit −9), and the log of the last shows it still rendering that copy. The 35 pages it
  had rendered before stayed in the project folder; none reached the site folder, so all
  1,002 pages are missing.

As the criteria require for a failed build, the fault counts for Quarto are taken on a
build of corpus A without 008, 098 and 104 (111 notebooks), which exits 0 with every page,
the listing and the search index. In the fault tables those three have no page (B1). The
checker read that build as first made, untimed; the timed builds of it later wrote the
same files, by hash, for the ten sample pages and all they load, except for a few
hexadecimal digits on one page (050). Timed in three runs of Quarto alone, under the same
guard and limit, it took 121.7, 126.1 and 129.5 s.

**Fault counts,** over the 110 distinct notebooks (78 and 88 counted under 10 and 12),
under the reference policy: notebooks affected / instances. The full tables, by kernel
language too, are in `results-tables.md`, and per notebook in `results.csv`.

| Code | MyST | Quarto (without 008, 098, 104) |
|---|---|---|
| B1 No page | 0 / 0 | 3 / 3 (the three left out) |
| B2 Broken page | 1 / 1 (023: an uncaught error, with and without the policy) | 2 / 2 (041, 048: cells that do not pair) |
| M1 Raw TeX | 5 / 13 | 16 / 388 |
| M2 Maths error | 5 / 18 | 2 / 4 |
| M3 Maths missing | 14 / 22 | 1 / 2 |
| D1 Markdown text dropped | 7 / 7 | 27 / 90 |
| D2, D3 | 0 | 0 |
| O1 Output missing | 11 / 44 | 9 / 28 |
| O2 Output broken | 0 | 0 |
| O3 Output downgraded | 1 / 4 | 1 / 4 |
| O4 Active content kept | 0 / 0 | 15 / 98 |
| O5 Fallback blocked | 0 / 0 | 3 / 9 |
| L1 Page scrolls sideways | 3 / 3 | 72 / 72 |
| L2, L3 | 0 | 0 |
| L4 Markdown not converted | 1 / 4 | 9 / 40 |

On the controls, the tools' own faults are as recorded in `settled.md`: MyST one M2 and
one O3 on each; Quarto one M1 on each, and six O4 and one O5 on the active control. No
reference page failed. MyST keeps no active content on any page (no O4 or O5): the manual
theme already sanitises outputs. Quarto keeps it on 15 notebooks.

**Build logs,** counted by script (errors / warnings / notebooks with a line, by the
final count): MyST corpus A 121 / 271 / 38, corpus B 1,057 / 2,327 / 332 (of its
1,002 files); Quarto corpus A 1 / 140 / 10 (the build stops), corpus A without the three
0 / 144 / 11, corpus B 0 / 90 / 3 (up to the time limit). 36 of MyST's corpus A error
lines are remote images it could not download (the builds have no network); they name a
URL, not a notebook, and are matched to notebooks by URL in `results.csv` (26 lines on 7
notebooks; 10 matched none).

## T, Z and P

Each projection is the larger of corpus B as measured and corpus A scaled to 1,000
notebooks, as criterion T sets out.

- **T, MyST:** 197.6 s, the corpus B median (corpus A scaled gives 132.3 s), margin
  402.4 s. Highest corpus B peak 5.047 GB, margin 10.953 GB.
- **Z, MyST:** 7,671 files, from corpus A scaled (corpus B has 3,897, as its copies share
  their images), margin 92,329. Largest file in corpus B 21.6 MiB, margin 78.4 MiB.
- **P, MyST:** 1.826 GB, the corpus B size (corpus A scaled gives 1.742 GB), margin
  −0.826 GB. Without the `.ipynb` copies, 1.272 GB (1.183 GB scaled).
- **Quarto:** every timed build failed, which fails T, Z and P: corpus A exits 1 in all
  three runs (79.9 to 85.5 s, 30 pages missing), and all three corpus B runs were stopped
  at the 1,800 s limit, with no site written. Peaks: corpus A 0.83 to 0.90 GB, corpus B
  1.40 to 1.47 GB.

**Why MyST's corpus B is larger than its corpus A scaled.** Every page of a MyST site
carries the list of all the site's pages: in its navigation, and again in its inline data.
By script, each control page grew by 48,868 and 49,132 bytes from the controls-only build
to corpus A, which lists 112 pages more: about 437 bytes on each page for each page
listed. So the HTML grows with the square of the number of pages, and about 0.44 GB of
corpus B's 0.971 GB of HTML is that list. A model built on this from corpus A's page
sizes predicts 972.4 MB of HTML for corpus B; the build wrote 971.4 MB. Quarto's pages
carry no such list: its control pages are the same size in every build, so scaling
corpus A holds for it.

**GitHub Pages' limits, reread on 14 December 2026** (docs.github.com, "GitHub Pages
limits"): "Published GitHub Pages sites may be no larger than 1 GB."; "GitHub Pages
source repositories have a recommended limit of 1 GB."; "GitHub Pages deployments will
timeout if they take longer than 10 minutes."; "GitHub Pages sites have a *soft*
bandwidth limit of 100 GB per month." GitHub's runner figures on the day are in
`settled.md` (4 CPUs, 16 GB, 14 GB of SSD).

**Size by kind,** MyST. Corpus A scaled to 1,000 notebooks: HTML 0.652 GB, JSON 0.290 GB
(0.229 GB of it the pages' data files), `.ipynb` copies 0.559 GB, images 0.214 GB, the
rest 0.027 GB; on this scaling the site reaches 10^9 bytes at about 570 notebooks.
Corpus B as built: HTML 0.971 GB, JSON 0.262 GB, `.ipynb` copies 0.554 GB, images
0.024 GB (the copies share their images), the rest 0.015 GB. Three things make it large:
- the downloadable `.ipynb` copies, as for any tool;
- the list of the site's pages in every page, above;
- each page's data is written twice: once as the page's JSON file, which the theme
  fetches for client-side navigation, and once inline in the page's HTML, for
  hydration. By script, 36.6 MB of the 64.2 MB of HTML in the 112 legacy pages (57%) is
  that inline data.

**Does serving downloads from the content repository help?** For MyST, not enough alone:
1.272 GB in corpus B, 1.183 GB scaled. The fixes it needs are under the recommendation.
For Quarto, without the three notebooks and scaling corpus A (no corpus B without them was
built), the projected size is 0.982 GB with the copies and 0.470 GB without.

## C

Under the reference policy, with each tool's own inline scripts hashed:

- **MyST:** no violation on any page, of any class; the four functional checks pass
  (maths; links; the listing reaches all 114 notebooks; the search finds the plain
  control), with and without the policy.
- **Quarto** (the build without the three, see rule 1 deviations): tool violations on
  113 pages, the baseline pages included (plain control 5, listing 3, search 5), of three
  kinds, all from Quarto's template or runtime: an inline event handler in the template
  on every page (`script-src-attr`, 113 pages); scripts from other origins in the
  template (`script-src-elem`, 102 pages), the polyfill Quarto's template adds whenever
  MathJax is the maths method, and require.js and jQuery on pages with widget or
  JavaScript outputs; and MathJax 4's speech worker created from a `blob:` URL
  (`worker-src`, 88 pages). Tool violations triggered by content on 4 pages; notebook
  violations on 13 legacy pages (87 in all), which the sanitiser would remove. The four
  functional checks pass. No option moves those scripts to the site (`settled.md`).

## W

W1–W5 were estimated before the legacy builds (`settled.md`) and are not revised. Likely
W1–W4: **MyST 11.5 person-days** (6 to 18), **Quarto 9** (4 to 16), both under the
proposed line of 15, neither depending on an upstream change. W5: MyST 4 (2 to 6), Quarto
3 (1.5 to 5).

W6 and W7, estimated now from the counts above. Person-days, low / likely / high. The
causes of the legacy faults were not examined (rule 5), so these estimates are wide.

**MyST, manual theme.**

| Item | Provided | Evidence and mechanism | Estimate | Files that would change |
|---|---|---|---|---|
| W6 sanitiser (O4, O5) | Yes | No O4 or O5 on any legacy page or the active control: the theme sanitises output HTML against JupyterLab's allowlist. Keep it, with tests. | 0 / 0.5 / 1 | `themes/manual/app/outputHtml.server.ts` |
| W6 maths (M1 5 / 13, M2 5 / 18, M3 14 / 22) | Partly | KaTeX marks as errors some maths the reference's MathJax typesets; mystmd leaves some dollar maths raw that JupyterLab's rule finds; titles show maths as plain text. Show the raw TeX where KaTeX fails (the control fix, 0.5 / 1 / 2, included), add macros, typeset titles, and apply JupyterLab's dollar rule in a plugin transform. A parser case no plugin can reach would need a change upstream in mystmd. | 1.5 / 3 / 6 | `packages/common/katex.ts`; `ManualPage.tsx`; `plugins/jupyter-maths.mjs` |
| W6 outputs (O1 11 / 44, O3 1 / 4) | Partly | Causes not examined. Candidates: output types the theme's renderer leaves out, and outputs mystmd stores in files of their own (27 in corpus A). `text/latex` drawn with KaTeX (the control fix, 0.5 / 1 / 2, included). | 1 / 2 / 4 | `themes/manual/app/outputs.ts`, `components/Output.tsx` |
| W6 markdown (D1 7 / 7, L4 1 / 4) | Partly | Causes not examined; differences from JupyterLab's markdown, such as raw HTML. | 0.5 / 1.5 / 3 | a plugin transform; the theme's renderers |
| W6 layout (L1 3 / 3) | Partly | Three pages scroll sideways at one of the two widths: styles for wide content. | 0.5 / 1 / 2 | the theme's styles |
| W6 broken page (B2 1 / 1) | Partly | One uncaught error, on 023, with and without the policy. | 0.5 / 1 / 2 | the theme's components |
| W7 policy | Yes, with the tag | No violation remains once the post-build script tags each page with the policy and hashes the theme's own inline scripts (`checker/csp-tag.js`). Make it a build step. | 0.5 / 1 / 1.5 | a post-build script; the deploy workflow |

W6 likely 9 (4 to 18); W7 likely 1 (0.5 to 1.5).

**Quarto.**

| Item | Provided | Evidence and mechanism | Estimate | Files that would change |
|---|---|---|---|---|
| W6 sanitiser (O4 15 / 98, O5 3 / 9; notebook violations on 13 pages) | No | As estimated from the controls: a Lua filter or a pre-render step that removes scripts and handlers and shows the static fallback. Done before the render, it also removes the widget and JavaScript outputs for which Quarto adds require.js and jQuery. | 2 / 4 / 7 | `sanitise.lua` or a pre-render script; `_quarto.yml` |
| W6 notebooks that stop the build (008, 098, 104) | No | A pre-render step that checks each notebook and repairs or reports what Quarto cannot render: metadata that does not parse as YAML (098), image data that is not valid base64 (104). 008's cause is not known: Pandoc runs for more than an hour on it alone. It may need a change upstream in Pandoc or Quarto, which no estimate here covers. | 1.5 / 3 / 6, and 008 not estimated | a pre-render script; `_quarto.yml` |
| W6 maths (M1 16 / 388, M2 2 / 4, M3 1 / 2) | Partly | The control fix, a Lua filter for JupyterLab's dollar rule (1 / 2 / 4), at larger scope; 288 of the M1 instances are in two Julia notebooks. | 1.5 / 3 / 6 | `jupyter-dollars.lua`; `_quarto.yml` |
| W6 markdown (D1 27 / 90, L4 9 / 40) | Partly | Quarto reads a notebook's markdown as Pandoc's markdown, not as JupyterLab does. A pre-render conversion or a filter for the differences. Causes not examined. | 2 / 4 / 8 | a pre-render script or filter |
| W6 outputs (O1 9 / 28, O3 1 / 4) | Partly | Causes not examined. | 1 / 2 / 4 | a filter or template partials |
| W6 layout (L1 72 / 72) | Partly | About two pages in three scroll sideways at one of the two widths: styles for wide code and outputs. | 0.5 / 1 / 2 | `styles.css`; `_quarto.yml` |
| W6 broken pages (B2 2 / 2) | Partly | Cells that do not pair, on 041 and 048. | 0.5 / 1 / 2 | not known |
| W7 inline handler (113 pages) | No | A template partial without it, or a post-render step moving it into a script served from the site. | 0.5 / 1 / 2 | a template partial; `_quarto.yml` |
| W7 scripts from other origins (102 pages) | No | The polyfill: a template partial without it, which current browsers do not need. require.js and jQuery go with the outputs the sanitiser removes. | 0.5 / 1 / 2 | a template partial |
| W7 speech worker from `blob:` (88 pages) | No | MathJax's configuration, served from the site, turning off its speech worker or loading it from a file. | 0.5 / 1 / 2 | the site's MathJax configuration |
| W7 policy tag | Partly | As for MyST. | 0.5 / 1 / 1.5 | a post-build script |

W6 likely 18 (9 to 35), and 008 not estimated; W7 likely 4 (2 to 7.5).

## Recommendation (provisional)

Neither tool meets every hard line, so section 5's third case applies: each tool's missed
lines, whether each is fixable by work or inherent, and a pick.

**MyST misses P.** It can be fixed by work, and needs three changes; no two of them are
enough:
1. **Serve the `.ipynb` downloads from the content repository,** not from the site: the
   notebook header's download link points there, and the copies are left out of the
   deploy. Corpus B 1.826 GB to 1.272 GB; corpus A scaled 1.742 GB to 1.183 GB.
   0.5 / 1 / 2 person-days, alongside W5's download button.
2. **Stop carrying the list of every page in every page:** for example, the navigation
   links to the gallery, which lists the notebooks, and to the previous and next pages,
   and the list is left out of the inline data. That saves about 0.44 GB in corpus B (to
   about 0.83 GB) and about 0.05 GB on corpus A scaled (to 1.13 GB), where the list is
   short. 1 / 2 / 4 person-days in QuantEcon's theme workspace.
3. **Write each page's data once:** leave out the page JSON files, and have the theme load
   the next page in full when a link is followed, instead of fetching its JSON. That
   saves 0.229 GB, to about 0.60 GB in corpus B and about 0.90 GB on corpus A scaled.
   2 / 4 / 8 person-days in the theme workspace; uncertain, since the theme's router
   expects the JSON. Leaving out the inline copy instead would save more, but changes how
   the theme brings its pages to life in the browser: larger and less sure.

With all three, P is about 0.90 GB (corpus A scaled is now the larger, since corpus B's
copies share their images): under the line by about 0.10 GB, reaching it at about 1,110
notebooks. Without the second, corpus B stays at about 1.04 GB; without the third, corpus
A scaled stays at 1.13 GB. Lossless recompression of the images (0.214 GB scaled) would
add margin.

P for MyST: 3.5 / 7 / 14 person-days, with a thin margin after it.

**Quarto misses R, T, Z, P and C.**
- **R:** 098 and 104 can be handled by a pre-render check (W6 above). 008 is not
  understood: Pandoc runs past an hour on it alone. Until its cause is found, it is
  inherent.
- **T:** inherent to Quarto as configured. Without the three notebooks, the timed build
  took 126.1 s (median), a projected 1,121.6 s for 1,000 notebooks, nearly twice the
  line. Quarto renders one file at a time: its progress lines come one by one, and the
  1-minute load average at the end of each run was about 1.0 on four CPUs. S2 found no
  option to render in parallel. Rendering parts of the site side by side and joining
  them was not tried; the listing page and the search index need the whole site.
- **Z and P:** they fail with the builds. Without the three notebooks, scaling corpus A
  (no corpus B without them was built): 6,133 files, largest file 7.4 MiB; 0.982 GB with
  the copies, under the line by 0.018 GB and reaching it at 1,019 notebooks; 0.470 GB
  without them. Met once R is.
- **C:** fixable by work, W7 likely 4 person-days (2 to 7.5), through template partials
  and the site's MathJax configuration.

**Pick: MyST, with the three fixes for P.** The reasons:
- it misses one hard line, and the fixes lie in the theme workspace QuantEcon already
  maintains; Quarto misses all five, its time is inherent to it, and one of its stopping
  notebooks is unexplained;
- it meets C with no change, and T with a wide margin (402.4 s, and 10.953 GB of memory);
- it has fewer faults on most codes: no page missing, B2 1 against 2, M1 13 against
  388, D1 7 against 90, O4 0 against 98, O5 0 against 9, L1 3 against 72, L4 4
  against 40. Quarto has fewer on M2 (4 against 18), M3 (2 against 22) and O1 (28
  against 44). O3 is level.

**Weakest margins:** P after the fixes, about 0.10 GB, which runs out at about 1,110
notebooks; then the maths codes M2 and M3. MyST's corpus B time is also above its corpus A
time scaled (197.6 s against 132.3 s), though far under the line.

**Cost,** likely, low to high, in person-days: W1–W4 11.5 (6 to 18), W5 4 (2 to 6), W6 9
(4 to 18), W7 1 (0.5 to 1.5), and the P fixes 7 (3.5 to 14). That comes to **32.5 (16 to
57.5)**.

**The custom renderer,** set out as section 5 requires, since neither tool meets every
hard line. Each part is estimated as W is:

| Part | What it needs | Estimate |
|---|---|---|
| HTML for the inventory's output and MIME types | Markdown cells as JupyterLab renders them; streams and errors, with ANSI colours; `text/plain`, `text/html`, `text/markdown`, `text/latex`, PNG, JPEG, GIF and SVG; the static fallback for the outputs the design removes. nbconvert's exporters could be its core. | 4 / 7 / 12 |
| Maths for the constructs it counts | MathJax served from the site, maths found by JupyterLab's rule, the constructs the inventory counts. | 1 / 2 / 4 |
| The sanitiser | JupyterLab's allowlist; scripts and handlers removed; the static fallback shown. | 2 / 3 / 5 |
| Page shell, notebook header, card and discussion panel | Layout at both widths; the header from `meta.yml`, with download and Colab buttons; the card; comments from a JSON file with "Reply on GitHub". | 4 / 6 / 10 |
| Gallery pages from `gallery.json` | Sort and filter; topic and level pages; RSS; sitemap. | 2 / 4 / 6 |
| Search | An index written at build time and a script served from the site, working under the policy. | 2 / 3 / 5 |
| Pages that meet the policy by construction | No inline scripts or handlers, every asset served from the site, the tag in each page. | 0.5 / 1 / 2 |

That comes to likely **26 (15.5 to 44)**. It covers building it, not the faults a first
build of it would show, which MyST's W6 counts for MyST. Its size, judged from MyST's own
markup without the inline data and without a list of the site in each page, plus the
images, would be about 0.46 GB for 1,000 notebooks without the copies: P with a wide
margin once downloads come from the content repository. Z and C would be met by
construction. T would have to be designed for: nbconvert, untimed and run as one process
per notebook with four at a time, wrote the corpus A reference in 77 s, which scales to
about 680 s for 1,000 notebooks. Much of that may be starting a process for each notebook,
which a renderer of its own need not do, but S2 did not measure it.

**How close the call is, and what would reverse it.** On likely estimates the custom
renderer (26) is cheaper than MyST with its fixes (32.5), and the two are within each
other's spread. MyST is the surer of the two because it is built and measured: its T, Z
and C and its fault counts are known, and only the second and third P fixes are unproven.
Every part of the custom renderer is unbuilt and unmeasured, its time included. Three
things would reverse the pick, in favour of the custom renderer:
- the theme proving unable to drop the page list or the page JSON cheaply;
- the gallery expected to grow well past about 1,100 notebooks;
- the owner's look rejecting MyST's rendering.

**W6, W7 and what S2 does not measure.**
- W6 and W7 are above: MyST 9 and 1, Quarto 18 (with 008 not estimated) and 4.
- QuantEcon already maintains the MyST theme workspace (design, section 6.1), which
  favours MyST.
- The skills of whoever maintains the site matter:
  - MyST's work is TypeScript and React in the theme;
  - Quarto's is Lua filters, EJS templates and Pandoc;
  - a custom renderer would most likely be Python, like nbconvert.
- How the pages look is for the owner's look at the sample, which can overturn this
  pick on rendering quality.

## Rule 1 deviations

1. **C for Quarto, on the build without the notebooks that stop it.** C is measured on
   each tool's corpus A site, and its baseline pages are the plain control, the listing
   pages and the search. Quarto's corpus A build stops before it writes the plain
   control's page, the listing page and the search index, so C cannot be measured on it
   as written. The nearest measurement, for both tools, is C on the build without the
   notebooks that stop it: for MyST, whose build stops on none, its corpus A build, as
   written; for Quarto, the build without 008, 098 and 104.
2. **A wall-clock limit of 1,800 s for each timed build,** three times T's line, the same
   for both tools. A Quarto corpus B build reaches a copy of 008 early and may never end,
   so its time cannot be measured as written. A build stopped at the limit is a failed
   build: it fails T, Z and P, and the cause is reported. The limit was added after the
   controls-only and corpus A runs, all of which ended within 90 s, so it could not have
   acted on them; every later timed run had it.

No build came near T's memory line, and none was stopped for memory.

## Corrections after S2 started

None of these changes a tool's settings or a build; each corrects a measurement, and
each is listed with its counts before and after.

- **The build-log count, corrected three times.** As first committed, it missed Quarto's
  warning lines, which Quarto colours with ANSI codes even in a pipe, and gave Quarto's
  lines to no notebook. `9f3ddf7` removed ANSI codes and gave each Quarto line to the
  notebook being rendered; `73083ec` stopped giving the listing page's lines to a
  notebook; `a950622` (the phase 1 review's F1, on the rendering branch) counts only
  lines that start with the tool's own markers. Quarto's corpus A log went from 0 errors
  and 0 warnings to 1 and 140; MyST's stayed at 121 and 271. All four versions, for both
  tools and both corpora, are in `results-tables.md`.
- **Checker fixes from round 1 of the phase 1 review** (`2eced5e`, recorded in
  `6e9d871`): B2 measured as written, with local copies of the scripts Quarto's template
  loads from other origins in the reads without the policy; blocked loads placed by the
  elements that name them; B1 from the build's exit code; MyST's maths-error selector
  narrowed; empty-source cells paired through the notebook. On corpus A, MyST's M2 went
  from 22 instances on 9 notebooks to 18 on 5, and its D1 from 10 to 7; no other MyST
  count changed. No Quarto count changed; the 42 uncaught errors that the first checker
  kept apart as offline on Quarto's pages are now counted under C, as errors only the
  policy causes, and none as B2.
- **Checker fix from round 2** (`2387d5f`, F2): Quarto's input selector now reads the
  input of cells Pandoc cannot highlight. Quarto's B2 on 027 went from 1 to 0; nothing
  else changed on any page of either tool.
- **The policy tag** (`7f5efff`): HTML files with no `<head>` start tag now get the
  policy. Tagging stopped on 27 such files in MyST's corpus A site, before any checker
  run on a legacy page.
- **No kernel.** `build.py` sets `QUARTO_PYTHON` (`a43108a`); the builds before found the
  same Python, which has no Jupyter. After round 2, the `python3` kernelspec and
  ipykernel were removed from the environment Quarto is installed in, which no build
  had used; the corpus B runs and the timed runs of Quarto without the three notebooks
  came after this.
- **The time limit** (`fa0f4b9`): see rule 1 deviation 2.
- **Quarto's Sass cache** persists through every timed Quarto run; recorded, not changed.

Each table in `results-tables.md` gives the counts before and after for both tools.

## Discarded runs

- **Before the load guard:** the first controls-only runs (three for each tool) and a first
  MyST corpus A run, with a second stopped part way, ran before the guard was added. All
  were discarded and run again under it; none of their values is used.
- **Corpus A, under the guard:** seven Quarto runs were discarded because another build or
  browser process ran during them, and run again: six attempts at its second run (with 4,
  6, 2, 6, 16 and 13 such processes) and one at its third (4). These came from other work
  on the machine, not from S2's builds. No MyST run was discarded.
- **Corpus B and Quarto without the three:** none discarded.
- **Load at the start:** MyST's second corpus B run and the second timed run of Quarto
  without the three record a load of 0.51. The guard had read the load below 0.5 just
  before each started; the record reads it a moment later. No other build or browser
  process ran during either, so both were kept.
- **Not timed runs:** the first build of Quarto without the three, on a machine that was
  not quiet (load 2.15 at its start), whose time is not used; and the attempts at 008
  alone, which are reported for their exit status and time only.

## Known issues

From the phase 1 review, left as they are: `classify.py` places a violation by its element
and does not use its source file; Quarto's search shows at most 50 results; and MyST
shows maths in a notebook's title as plain text, a real fault, counted under M3 where it
occurs. The checker found, on 5 Quarto pages with active content (013, 025, 049, 064,
111), template scripts from another origin with no local copy; they were not loaded in
the read without the policy, are blocked under it, and no uncaught error occurred in both
reads on those pages, so no B2 depends on them.

## The owner's sample

One zip per renderer of the ten sample pages (004, 014, 032, 049, 050, 098, 103, 107,
108, 111) with what they load, for the owner's look, kept outside the repository. The tool
zips hold each site as it would ship, with the reference policy (the pages the checker
counted), and as the tool wrote it; the reference zip holds nbconvert's pages with MathJax
2.7.7. Quarto has no page for 098, since rendering it stops the build; its zip is of the
build without the three notebooks as the checker read it (see R). Each zip says how to
open it; nobody in S2 opened them.
