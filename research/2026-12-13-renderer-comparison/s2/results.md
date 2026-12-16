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
| P: projected size ≤ 10^9 bytes | **not met:** 1.826 GB (margin −0.826 GB); 1.272 GB without the `.ipynb` copies; remote images not included (see P) | **not met:** the timed builds fail |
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
checker read that build as first made, untimed (its tagged copy). The last timed build
of it, tagged the same way, has the same 901 files; by hash, 889 are identical, and 12
pages (012, 021, 027, 038, 042, 050, 054, 065, 083, 088, 100, 110) differ in one line
each, their `<title>`. On those 12 notebooks Quarto titles the page after its temporary
input file, `quarto-input` and a random suffix, so the title changes with every build;
no fault code judges a page's `<title>`. The reads without the policy in the latest
checker run (see the corrections) used that timed build. Timed in three runs of Quarto
alone, under the same guard and limit, it took 121.7, 126.1 and 129.5 s.

**Fault counts,** over the 110 distinct notebooks (78 and 88 counted under 10 and 12),
under the reference policy: notebooks affected / instances. The full tables, by kernel
language too, are in `results-tables.md`, and per notebook in `results.csv`.

| Code | MyST | Quarto (without 008, 098, 104) |
|---|---|---|
| B1 No page | 0 / 0 | 3 / 3 (the three left out); in the failed corpus A build itself, 110 / 110, since a build that exits non-zero gives every notebook B1 |
| B2 Broken page | 1 / 1 (023: an uncaught error, with and without the policy) | 0 / 0 (041 and 048 were 1 each before the correction of the results review) |
| M1 Raw TeX | 5 / 13 | 16 / 388 |
| M2 Maths error | 5 / 18 | 2 / 4 |
| M3 Maths missing | 14 / 22 | 1 / 2 |
| D1 Markdown text dropped | 7 / 7 | 27 / 104 |
| D2, D3 | 0 | 0 |
| O1 Output missing | 11 / 44 | 9 / 28 |
| O2 Output broken | 0 | 0 |
| O3 Output downgraded | 1 / 4 | 1 / 4 |
| O4 Active content kept | 0 / 0 | 15 / 98 |
| O5 Fallback blocked | 0 / 0 | 3 / 9 |
| L1 Page scrolls sideways | 3 / 3 | 72 / 72 |
| L2, L3 | 0 | 0 |
| L4 Markdown not converted | 1 / 4 | 9 / 35 |

Quarto's counts cover the 107 distinct notebooks with a page in that build. Of the three
left out, 008 and 098 hold active content, so its O4 and O5 are probably understated.

On the controls, the tools' own faults are as recorded in `settled.md`: MyST one M2 and
one O3 on each; Quarto one M1 on each, and six O4 and one O5 on the active control. No
reference page failed. MyST keeps no active content on any page (no O4 or O5): the manual
theme already sanitises outputs. Quarto keeps it on 15 notebooks.

**Build logs,** counted by script (errors / warnings / notebooks with a line, by the
final count): MyST corpus A 121 / 271 / 38, corpus B 1,057 / 2,327 / 332 (of its
1,002 files); Quarto corpus A 1 / 140 / 20 (the build stops), corpus A without the three
0 / 144 / 22, corpus B 0 / 90 / 3 (up to the time limit). 36 of MyST's corpus A error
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
  −0.826 GB. Without the `.ipynb` copies, 1.272 GB (1.183 GB scaled). These sizes leave
  out remote images in markdown. MyST tried to download them into the site and failed
  only because the builds had no network: 36 error lines naming 21 distinct URLs in
  corpus A. Built with a network, MyST would save every one it could fetch, while
  Quarto leaves them remote. At 1,000 notebooks that is about 190 images (about 320
  counting each line as its own); at an assumed 100 to 300 KB each, which S2 could not
  measure, about 0.02 to 0.1 GB more.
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
rest 0.027 GB; on this scaling the site reaches 10^9 bytes at about 570 notebooks (843
without the copies). With the page list growing as above and images as in corpus A, it
reaches 10^9 bytes at about 520 notebooks (about 690 without the copies), and about
2.1 GB at 1,000, more than corpus B's 1.826 GB mostly because corpus B's copies share
their images. Corpus B as built: HTML 0.971 GB, JSON 0.262 GB, `.ipynb` copies 0.554 GB,
images 0.024 GB (the copies share their images), the rest 0.015 GB. Three things make it
large:
- the downloadable `.ipynb` copies, as for any tool;
- the list of the site's pages in every page, above;
- each page's data is written twice: once as the page's JSON file, which the theme
  fetches for previews of cross-references to other pages, and once inline in the
  page's HTML, for hydration. By script, 36.6 MB of the 64.2 MB of HTML in the 112
  legacy pages (57%) is that inline data.

**Does serving downloads from the content repository help?** For MyST, not enough alone:
1.272 GB in corpus B, 1.183 GB scaled. The fixes it needs are under the recommendation.
For Quarto, without the three notebooks and scaling corpus A (no corpus B without them was
built), the projected size is 0.982 GB with the copies and 0.470 GB without. That leaves
out the three, whose `.ipynb` copies are 6.79 MB of corpus A's 62.62 MB (098 alone
5.01 MB). Adding just their copies and scaling over 112 notebooks gives about 1.016 GB;
with pages of average size for them as well, about 1.029 GB. With the copies, Quarto
would probably still miss P once R is fixed; it would meet it only if downloads come
from the content repository.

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
  functional checks pass. No option moves those scripts to the site (`settled.md`). The
  listing reaches 112 entries on a site of 111 notebooks: all 111, and an external link
  in the description on 066's card, which the checker reads as one more page because it
  takes the last part of every link's path.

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
| W6 markdown (D1 27 / 104, L4 9 / 35) | Partly | Quarto reads a notebook's markdown as Pandoc's markdown, not as JupyterLab does. A pre-render conversion or a filter for the differences. Causes not examined. | 2 / 4 / 8 | a pre-render script or filter |
| W6 outputs (O1 9 / 28, O3 1 / 4) | Partly | Causes not examined. | 1 / 2 / 4 | a filter or template partials |
| W6 layout (L1 72 / 72) | Partly | About two pages in three scroll sideways at one of the two widths: styles for wide code and outputs. | 0.5 / 1 / 2 | `styles.css`; `_quarto.yml` |
| W7 inline handler (113 pages) | No | A template partial without it, or a post-render step moving it into a script served from the site. | 0.5 / 1 / 2 | a template partial; `_quarto.yml` |
| W7 scripts from other origins (102 pages) | No | The polyfill: a template partial without it, which current browsers do not need. require.js and jQuery go with the outputs the sanitiser removes. | 0.5 / 1 / 2 | a template partial |
| W7 speech worker from `blob:` (88 pages) | No | MathJax's configuration, served from the site, turning off its speech worker or loading it from a file. | 0.5 / 1 / 2 | the site's MathJax configuration |
| W7 policy tag | Partly | As for MyST. | 0.5 / 1 / 1.5 | a post-build script |

W6 likely 17 (8.5 to 33), and 008 not estimated; W7 likely 4 (2 to 7.5). The row for B2 on
041 and 048 (0.5 / 1 / 2) is gone with the correction that found their cells.

## Recommendation (provisional)

Neither tool meets every hard line, so section 5's third case applies: each tool's missed
lines, whether each is fixable by work or inherent, and a pick.

**MyST misses P.** It can be fixed by work. It needs the first three changes below, of
which no two are enough, and the fourth to keep the margin:
1. **Serve the `.ipynb` downloads from the content repository,** not from the site: the
   notebook header's download link points there, and the copies are left out of the
   deploy. Corpus B 1.826 GB to 1.272 GB; corpus A scaled 1.742 GB to 1.183 GB.
   0.5 / 1 / 2 person-days, alongside W5's download button. **An owner choice:** the
   design's section 6.4 offers download for every notebook, and criterion P counts the
   copies in the site; this changes where the download is served from.
2. **Stop carrying the list of every page in every page:** for example, the navigation
   links to the gallery, which lists the notebooks, and to the previous and next pages,
   and the root loader leaves the list out of the data it puts in each page. That saves
   about 0.44 GB in corpus B (to about 0.83 GB) and about 0.05 GB on corpus A scaled (to
   1.13 GB), where the list is short. 1 / 2 / 4 person-days.
3. **Write each page's data once:** leave out the page JSON files after the build. In a
   static build, links already load the next page in full (`reloadDocument` in the
   workspace's `Document.tsx`); the JSON is fetched only by previews of
   cross-references to other pages. That saves 0.229 GB, to about 0.60 GB in corpus B
   and about 0.90 GB on corpus A scaled. 1 / 2 / 4 person-days, lowered from the 2 / 4 /
   8 first given, which assumed the theme's navigation needed the JSON. Leaving out the
   inline copy instead would save more, but changes how the theme brings its pages to
   life in the browser: larger and less sure.
4. **Keep remote images remote.** mystmd 1.15.0 has no setting for it: its image step
   downloads every remote image in a site build, and the one switch that skips the
   step, `useExistingImages`, is set only by its markdown export. Plugin transforms run
   before that step, so a plugin in the workspace can turn a remote image into a node
   the step does not touch, drawn by the theme as a plain `<img>` with its URL; the
   reference policy allows `img-src https:`. 0.5 / 1 / 2 person-days. Without it, the
   images add about 0.02 to 0.1 GB, which can use up the margin.

**Where the changes fall.** Changes 2 to 4 need no change to mystmd or to the upstream
`@myst-theme` packages: the navigation (`ContentsRail.tsx`), the root loader
(`root.tsx`), the page routes, the renderer map and the plugins are all in QuantEcon's
theme workspace, and removing the JSON files is a post-build step. Two upstream
components lose a feature unless the workspace replaces them: `myst-to-react`'s card for
a link to another page reads the page list, and falls back to a plain link without it;
its cross-reference preview fetches the other page's JSON.

With all four, P is about 0.90 GB (corpus A scaled is now the larger, since corpus B's
copies share their images): under the line by about 0.10 GB, reaching it at about 1,110
notebooks. Without the second, corpus B stays at about 1.04 GB; without the third, corpus
A scaled stays at 1.13 GB. Lossless recompression of the images (0.214 GB scaled) would
add margin.

P for MyST: 3 / 6 / 12 person-days, with a thin margin after it.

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
- **Z:** fails with the builds; probably met once R is. Without the three notebooks,
  scaling corpus A (no corpus B without them was built): 6,133 files; the largest file
  in that corpus A build is 7.4 MiB, but Z's largest file in corpus B was not measured
  for Quarto.
- **P:** fails with the builds; fixable by work, by serving the downloads from the
  content repository, as MyST's fix 1 does (0.5 / 1 / 2 person-days, and the same owner
  choice). Size without the three notebooks 0.982 GB with the copies and 0.470 GB
  without; with the three notebooks' copies added, about 1.016 GB, and about 1.029 GB
  with pages of average size for them (T, Z and P above). So once R is fixed, Quarto
  would probably still miss P with the copies on the site.
- **C:** fixable by work, W7 likely 4 person-days (2 to 7.5), through template partials
  and the site's MathJax configuration.

**Pick: MyST, with the four fixes for P.** The reasons:
- it misses one hard line. Three of the four fixes lie in the theme workspace QuantEcon
  already maintains, with no change upstream; the first, serving downloads from the
  content repository, is the owner's choice. Quarto misses all five, its time is
  inherent to it, and one of its stopping notebooks is unexplained;
- it meets C with no change, and T with a wide margin (402.4 s, and 10.953 GB of memory);
- it has fewer faults on most codes: no page missing, M1 13 against 388, D1 7 against
  104, O4 0 against 98, O5 0 against 9, L1 3 against 72, L4 4 against 35. Quarto has
  fewer on B2 (0 against 1), M2 (4 against 18), M3 (2 against 22) and O1 (28 against
  44), on three fewer notebooks. O3 is level.

**Weakest margins:** P after the fixes, about 0.10 GB, which runs out at about 1,110
notebooks. Without the fourth fix, the remote images alone, at an assumed 0.02 to 0.1 GB,
could use up most or all of it. Then the maths codes M2 and M3. MyST's corpus B time is
also above its corpus A time scaled (197.6 s against 132.3 s), though far under the
line.

**Cost,** likely, low to high, in person-days: W1–W4 11.5 (6 to 18), W5 4 (2 to 6), W6 9
(4 to 18), W7 1 (0.5 to 1.5), and the P fixes 6 (3 to 12). That comes to **31.5 (15.5 to
55.5)**; without W6's rows for faults, but with its sanitiser row (0 / 0.5 / 1), for
comparison with the custom renderer below, **23 (11.5 to 38.5)**.

**The custom renderer,** set out as section 5 requires, since neither tool meets every
hard line. Each part is estimated as W is:

| Part | What it needs | Evidence | Estimate | What would change |
|---|---|---|---|---|
| HTML for the inventory's output and MIME types | Markdown cells as JupyterLab renders them; streams and errors, with ANSI colours; `text/plain`, `text/html`, `text/markdown`, `text/latex`, PNG, JPEG, GIF and SVG; the static fallback for the outputs the design removes. | The inventory's counts of output and MIME types; nbconvert wrote a reference page for every corpus A notebook, none failing, so its exporters could be the core. | 4 / 7 / 12 | a new renderer module and its templates |
| Maths for the constructs it counts | MathJax served from the site, maths found by JupyterLab's rule, the constructs the inventory counts. | The reference typesets the legacy maths with MathJax; the M codes above are measured against it. | 1 / 2 / 4 | the templates; the site's MathJax and its configuration |
| The sanitiser | JupyterLab's allowlist; scripts and handlers removed; the static fallback shown. | Quarto's O4 15 / 98 and O5 3 / 9 show the work with no sanitiser; the manual theme's sanitiser (`outputHtml.server.ts`) shows the approach. | 2 / 3 / 5 | a sanitiser module, with tests |
| Page shell, notebook header, card and discussion panel | Layout at both widths; the header from `meta.yml`, with download and Colab buttons; the card; comments from a JSON file with "Reply on GitHub". | The design's section 6; W1–W5 for the tools (`settled.md`), where each tool provides part of this. | 4 / 6 / 10 | page templates, styles and a small script |
| Gallery pages from `gallery.json` | Sort and filter; topic and level pages; RSS; sitemap. | The design's section 6.3; both tools' listings reached every notebook. | 2 / 4 / 6 | a gallery generator and its templates |
| Search | An index written at build time and a script served from the site, working under the policy. | Both tools' searches work under the policy; Quarto's shows at most 50 results. | 2 / 3 / 5 | an index builder and a search script |
| Pages that meet the policy by construction | No inline scripts or handlers, every asset served from the site, the tag in each page. | Every tool violation under C came from a tool's template or runtime, some triggered by content. | 0.5 / 1 / 2 | the templates; `csp-tag.js` as a build step |

That comes to likely **26 (15.5 to 44)**. It covers building it, not the faults a first
build of it would show, which MyST's W6 counts for MyST. Its size, judged from MyST's own
markup without the inline data and without a list of the site in each page, plus the
images, would be about 0.46 GB for 1,000 notebooks without the copies: P with a wide
margin once downloads come from the content repository. Z and C would be met by
construction. T would have to be designed for: nbconvert, untimed and run as one process
per notebook with four at a time, wrote the corpus A reference's 114 pages in 77 s
(timed by the shell around `build.py reference`, which keeps no run record; no table
holds it), which scales to about 690 s for 1,000 notebooks over the 112 legacy ones
(about 675 s over all 114 pages). Much of that may be starting a process for each
notebook, which a renderer of its own need not do, but S2 did not measure it.

**How close the call is, and what would reverse it.** Like for like, leaving out the
fixing of faults on both sides but counting each one's sanitiser, MyST costs 23 (11.5
to 38.5) against the custom renderer's 26 (15.5 to 44). Counting MyST's W6 for the
faults it already shows, MyST costs 31.5 (15.5 to 55.5), and the custom renderer's own
faults are not counted. Either way the spreads overlap. The custom renderer, too, needs
the downloads served from the content repository to meet P. MyST is also the surer of
the two because it is built and measured: its T, Z and C and its fault counts are known,
and only the P fixes are unproven. Every part of the custom renderer is unbuilt and
unmeasured, its time included. Four things would reverse the pick, in favour of the
custom renderer:
- the owner keeping the downloads on the site (fix 1). Then every option misses P, and
  MyST by the most: after fixes 2 to 4, about 1.46 GB on corpus A scaled (1.742 GB less
  about 0.05 and 0.229), against about 1.02 GB for the custom renderer (0.46 plus
  0.559 GB of copies) and about 1.02 to 1.03 GB for Quarto. The custom renderer, about
  0.02 GB over, would be as close as Quarto, which misses T for reasons inherent to it,
  and might get under with lossless recompression of its images; otherwise the owner
  would need to revisit P itself;
- the theme proving unable to drop the page list or the page JSON, or to keep remote
  images remote, cheaply;
- the gallery expected to grow well past about 1,100 notebooks;
- the owner's look rejecting MyST's rendering.

**W6, W7 and what S2 does not measure.**
- W6 and W7 are above: MyST 9 and 1, Quarto 17 (with 008 not estimated) and 4.
- QuantEcon already maintains the MyST theme workspace (design, section 6.1), which
  favours MyST.
- The skills of whoever maintains the site matter:
  - MyST's work is TypeScript and React in the theme;
  - Quarto's is Lua filters, EJS templates and Pandoc;
  - a custom renderer would most likely be Python, like nbconvert.
- How the pages look is for the owner's look at the sample, which can overturn this
  pick on rendering quality.

## Rule 1 deviations and other departures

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
   acted on them; every later timed run had it. It changed no outcome: no MyST run came
   near it (the longest took 213.1 s), and corpus B holds copies of 104 and 098, each of
   which exits 1 when rendered alone, so a Quarto corpus B build without the limit would
   either never end or fail at one of them, after the 008 copy.

No build came near T's memory line, and none was stopped for memory.

**A departure from rule 3, which rule 1 does not cover: a kernel installed but not used
in the first Quarto runs.** The controls-only and corpus A Quarto runs ran with a
`python3` kernelspec and ipykernel installed in Quarto's own environment. No build used
them: no notebook was executed, and the builds ran Quarto with a Python that has no
Jupyter (see "No kernel" under the corrections). They were removed after round 2 of the
phase 1 review, before the corpus B runs.

## Corrections after S2 started

None of these changes a tool's settings or a build; each corrects a measurement, and
each is listed with its counts before and after.

- **The build-log count, corrected three times.** As first committed, it missed Quarto's
  warning lines, which Quarto colours with ANSI codes even in a pipe, and gave Quarto's
  lines to no notebook. `9f3ddf7` (counted as in `9625018`) removed ANSI codes and gave
  each Quarto line to the notebook being rendered; `73083ec` stopped giving the listing
  page's lines to a notebook; `a950622` (the phase 1 review's F1, on the rendering
  branch) counts only lines that start with the tool's own markers. Quarto's corpus A
  log went from 0 errors and 0 warnings to 1 and 140; MyST's stayed at 121 and 271.
- **The build-log count, a fourth time** (`df747bb`, from the confirming review of the
  rendering branch): a Quarto line that names a notebook now counts for it, as a MyST
  line does. Before, the warnings Quarto writes while rendering the listing page, each
  naming one notebook (11 lines in corpus A, 12 without the three), counted for the
  build only, in Quarto's favour. Quarto's notebooks with a line went from 10 to 20 in
  corpus A and from 11 to 22 without the three; its error and warning totals, its
  corpus B count (0 / 90 / 3), MyST's counts and the controls' did not change. In
  `results.csv`, `quarto_log_warnings` rose by one on 12 notebooks. All five versions of
  the count, for both tools and both corpora, are in `results-tables.md`. Nothing in the
  pick changes: the log counts are reported under R, not part of its hard line.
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
- **Checker fix from the first review of the results** (`88945ad`): on 041 and 048
  Quarto wrote the code cells without their `div.cell` wrapper, each input in its
  copy-button scaffold with its output blocks directly after it, and the cell selector
  found no cells there (by script: 44 and 13 inputs, and 0 and 11 outputs, outside any
  cell; no other notebook page has such input). The checker now also takes such an
  input with the output blocks that follow it; fixture 65. Before and after, Quarto:
  041 B2 1 to 0, D1 1 to 15 and L4 9 to 4, as its markdown is now compared run by run
  between cells; 048 B2 1 to 0. In all, B2 2 / 2 to 0 / 0, D1 27 / 90 to 27 / 104, L4
  9 / 40 to 9 / 35. No other count changed on any page of either tool, nor any policy
  violation; MyST's counts did not change. The reads without the policy in this run
  used the timed build of Quarto without the three, which differs from the one read
  before only in 12 pages' titles (see R). Both sites were re-checked in full, pages
  and C; MyST's page results and both tools' C results came out byte-identical to the
  previous run's. Each tool's run also re-read all 114 reference pages with the same
  checker, as section 3 of the criteria requires (the tagged copy of the reference,
  unchanged since it was made).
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

In `build.py`, left as they are, since every timed run used it as committed:
- peak memory includes `build.py`'s own process, a small Python process, the same for
  both tools;
- the processes that count as other builds (`TOOL_COMM`) leave out `python` and
  `jupyter`, so other Python work on the machine would not have discarded a run (the
  load guard still applied);
- a discarded run's time is not recorded, only its load at the start and the number of
  other processes.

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
