# S2: what was settled before the legacy builds

Step S2 of QuantEcon/project-notes#12, phase 1. This file records what `criteria.md`,
section 2, rule 8 requires before any legacy notebook is built: the controls, each
tool's configuration and the reference's command, the checker with its selectors,
maths-error elements, waits, fixtures and known answers, the machine, and the W1–W5
estimates with W6 estimates for fixes the controls show. Everything here was made and
run on 14 December 2026, on the settling site and the controls only. No legacy notebook
had been copied, built or read when it was first committed. The last section lists the
changes made after the phase 1 review, when the legacy builds had started.

## Files

| Path | Contents |
|---|---|
| `controls/plain-control.ipynb`, `controls/active-control.ipynb` | The two control notebooks of rule 2. Their outputs are written by hand, not executed. The plain control's search word is `quokkaplinth`. |
| `build.py` | Prepares, builds, times and measures a site, and makes the reference pages. Prints only exit codes, times, sizes and counts. |
| `lo-up-exec.py` | Brings up loopback in a new network namespace, so that builds run with no network. |
| `sites/myst/myst.yml`, `sites/quarto/_quarto.yml`, `sites/quarto/index.qmd` | Each tool's whole configuration. |
| `checker/` | The checker (`check.js`, `extract.js`, `notebook.js`, `faults.js`), the policy tag script (`csp-tag.js`), a local server (`serve.js`), the selectors (`selectors.json`), and the list of template scripts served from local copies in reads without the policy (`offline.js`). |
| `classify.py` | Criterion C's classifier: notebook, tool, and tool-triggered-by-content violations. |
| `checker/fixtures/` | The fixtures and their known answers (`fixtures.js`), the runner (`run-fixtures.js`), and the plain control's maths as each renderer draws it (`maths-*.html`, made by `snapshot-maths.js`). |

## Machine and timing method (criterion T)

- **Machine:** a KVM virtual machine with 4 CPUs (Intel Xeon Processor @ 2.10GHz, one
  thread per core), 15.7 GiB of memory (16,868,585,472 bytes), no swap, Ubuntu 24.04.5
  LTS, Linux 6.18.44, about 53 GB of free disk. The cgroup hierarchy is version 1, so
  there is no cgroup v2 `memory.peak`.
- **Command:** each timed build runs in the site folder as
  `/usr/bin/time -v -o FILE taskset -c 0-3 unshare -n python3 -I lo-up-exec.py COMMAND`
  (`build.py run`): GNU time 1.9, the same four CPUs for both tools, and a network
  namespace with only loopback, so that nothing is downloaded during a build.
- **Wall time** is measured around the process with a monotonic clock, and also read
  from `time -v`. **Peak memory** is the summed resident set size of the whole process
  tree (Node, Deno, Pandoc and every child), sampled every 100 ms from `/proc`.
- **Clean:** before each run, `build.py` removes Quarto's `_site`, `.quarto` and
  `_freeze`, and everything in MyST's `_build` except `_build/templates`, and MyST's
  generated `index.md`. Quarto's Sass cache (`~/.cache/quarto/sass`, written by the
  settling builds of 13 December) is not cleared: it persists through every timed Quarto
  run, controls-only, corpus A and corpus B alike. Snapshots of it: five files, 84 KB by
  `du`, at 06:58 on 14 December; 3 files, 41,629 bytes (52 KB by `du`), on 15 December.
  Its folder last changed at 09:20 on 14 December, during the third timed run of Quarto
  without 008, 098 and 104, which ended then.
- **GitHub's runner figures on the day** (docs.github.com, "GitHub-hosted runners
  reference", read 14 December 2026): a standard Linux x64 runner for a public
  repository (`ubuntu-latest`, `ubuntu-24.04`, `ubuntu-22.04`, `ubuntu-26.04`) has
  4 CPUs, 16 GB of memory and 14 GB of SSD.
- **GitHub Pages' limit on the day** (docs.github.com, "GitHub Pages limits", read 14
  December 2026): "Published GitHub Pages sites may be no larger than 1 GB." S2 rereads
  it when it reports P.

## Versions

| Item | Version |
|---|---|
| mystmd | 1.15.0 |
| Theme | QuantEcon manual theme 0.2.1, from `QuantEcon/quantecon-theme.mystmd` at `ba1781f`, built with `npm ci` and `make build-manual`, unpatched |
| Quarto | 1.11.9 (from PyPI `quarto-cli`), with its bundled Pandoc 3.10 and Deno 2.9.8 |
| MathJax for Quarto | 4.1.3 (npm `mathjax@4.1.3` and `@mathjax/mathjax-newcm-font@4.1.3`), Pandoc's default `mathjax@4/tex-chtml.js`, served from the site |
| nbconvert (reference) | 7.18.0, lab template, with MathJax 2.7.7 (npm `mathjax@2.7.7`, the version the template names) served from the folder |
| Node, npm | 22.23.5, 10.9.9 |
| Python | 3.13.18 |
| Chrome | Chromium 158.0.8127.88 (Playwright 1.63.0's build 1243), headless |
| Checker dependency | parse5 7.3.0 |

No Jupyter kernel can be used. nbconvert's environment has none (`jupyter kernelspec
list`: no kernels). Quarto finds Python through `QUARTO_PYTHON`, which `build.py` sets
to `/usr/local/bin/python3`, a Python with no Jupyter (`quarto check jupyter` under the
build's environment: "Path: /usr/local/bin/python3, Jupyter: (None)"). The PyPI
`quarto-cli` environment Quarto is installed in held ipykernel 7.4.0 and a `python3`
kernelspec, which Quarto never used. After the phase 1 review, both were removed
(`jupyter kernelspec remove python3`, `pip uninstall ipykernel`), so that no kernel is
installed anywhere: `jupyter kernelspec list` gives none in either environment. The
controls-only and corpus A timed runs predate the removal; the corpus B runs follow it.

## Theme picked, and why

All three stock themes in the workspace (`manual`, `book`, `lecture`) build the settling
site from the same `myst.yml`, and all three have working listing (the generated index
page) and search (the shared search of `packages/common`). The book and lecture themes
load MathJax 2.7.5 from cdnjs on the plain control, which would need a self-hosting
change under C; the manual theme draws maths with KaTeX at build time and loads nothing
from another origin. The **manual theme** needs the fewest allowed changes, so it is the
thinnest theme that works.

## Configurations and commands

Only the changes rule 2 allows are made; everything else is each tool's default.

**MyST.** `myst.yml`: a project title, a table of contents of `index.md` and every
`*.ipynb`, and `site.template` pointing at the manual theme's local bundle. Command:
`build.py listing . && myst build --html`. The listing generator writes `index.md` (a
heading and one `- [](./STEM.ipynb)` link per notebook, controls first) inside the timed
command. MyST does not execute without `--execute`. Maths is KaTeX, rendered at build
time, so there is no engine to serve. The downloadable `.ipynb` is MyST's default copy
in `_public/`. Deployable folder: `_build/html`.

**Quarto.** `_quarto.yml`: a website project; `resources` for the `.ipynb` copies and
the `mathjax/` folder; `execute: enabled: false`; a site title and an empty navbar, which
the built-in search needs for its box; MathJax from `mathjax/tex-chtml.js`, with
`mathjax/config.js` in the header so that MathJax loads its fonts from the site too.
`index.qmd` is the built-in listing of `*.ipynb`. Command: `quarto render`. Deployable
folder: `_site`.

**Reference.** For each notebook, `jupyter nbconvert --to html --template lab
--HTMLExporter.mathjax_url=mathjax2/MathJax.js?config=TeX-AMS_CHTML-full,Safe
--output-dir OUT NOTEBOOK`, in the same no-network namespace, four at a time
(`build.py reference`). nbconvert 7.18's default is
`https://cdnjs.cloudflare.com/ajax/libs/mathjax/2.7.7/latest.js?config=TeX-AMS_CHTML-full,Safe`,
and `latest.js` loads the newest 2.x release from cdnjs, not 2.7.7 itself. The reference
serves MathJax 2.7.7 from the folder, with the same configuration.

**Runtime limits.** None set, for either tool. The defaults on this machine: Node's V8
heap limit is 8,240 MiB; Quarto's own launcher passes Deno
`--max-old-space-size=8192 --max-heap-size=8192`; the open-file limit is 20,000. All are
below T's 16 GB line.

**Policy tag (criterion C).** `csp-tag.js` inserts the reference policy as the first
child of `<head>` in every page of a copy of the deployable folder, adding a
`'sha256-...'` source to `script-src` for each of the tool's inline scripts outside the
content area, never for one inside it. An HTML file with no `<head>` start tag (an
output MyST stores in a file of its own under `_public/`, which a browser still opens as
a page) gets the tag where the parser opens the head, with no hashes. Reference pages get the reference policy with
`'unsafe-eval'` added to `script-src` and no hashes: nbconvert's MathJax 2 evaluates its
inline configuration with `eval`, and without `'unsafe-eval'` it typesets nothing (0 of
7 maths elements on the plain control; 7 with it, as without any policy). No inline
script runs on a reference page, so the reference shows only what Jupyter shows without
running notebook scripts.

## The checker

`check.js` serves each folder on 127.0.0.1 and reads each page in headless Chrome at
1280 × 800, then 390 × 844. Requests to any other origin are aborted, so no count
depends on the network, with one exception: in reads without the policy, the scripts
Quarto's template loads from other origins are answered from local copies
(`offline.js`, fetched by `node checker/offline.js fetch` and checked against the
template's integrity hashes): jQuery 3.5.1 (npm), require.js 2.3.6 (jsDelivr's minified
build of the npm package, the file the template's hash names), the widget embedder
`@jupyter-widgets/html-manager` 1.0.15 (npm; the template's URL names no version), and
an empty script for the es6 polyfill. Under the policy these scripts are blocked
anyway. Each tool page is read twice, with the policy tag and without it; the
reference page once, tagged. It prints and stores only indices, counts, fault
codes, violation categories and hashes; an uncaught error's message is kept only as a
hash. The selectors, maths-error elements and waits are in `checker/selectors.json`:

| | MyST (manual theme) | Quarto | Reference (nbconvert lab) |
|---|---|---|---|
| Content area | `article.qm-doc` | `main#quarto-document-content` | `main` |
| Code cell | `[data-name='outputs-container']`, input in the `.qm-code` before it | `div.cell`; outside one, `div.code-copy-outer-scaffold:has(> .cell-code)` with the output blocks directly after it (added after the first review of the results) | `.jp-CodeCell` |
| Input / output block | `pre` / `.qm-output` | `div.sourceCode pre, pre.sourceCode, div.cell > pre.cell-code` (the last added after round 2 of the phase 1 review) / `.cell-output` | `.jp-InputArea-editor` / `.jp-OutputArea-output` |
| Maths | `.katex` | `mjx-container` | `.MathJax_CHTML` (hidden: `.MathJax_Preview`, `.MJX_Assistive_MathML`) |
| Maths error | `span.text-myst-warning-text` except the placeholders for a cross-reference or citation not found and for an unexecuted inline expression (by their `title`), `pre:has(> .text-myst-error)`, `.katex-error` (the first narrowed after round 1 of the phase 1 review) | `mjx-container` holding `mjx-merror` or a red `mjx-mtext` | `.MathJax_CHTML` holding `.mjx-noError`, `.mjx-merror` or a red `.mjx-mtext` |
| Renderer-added text left out | heading `#` permalinks, equation links, copy buttons, output buttons, title-block items other than the h1 | anchor.js links, copy buttons, title-block metadata and categories | `¶` anchors, `In`/`Out` prompts, collapsers |
| Wait before reading | load, network idle, images, 500 ms | MathJax: until the count of `mjx-container` is unchanged for five checks 200 ms apart and MathJax has started (at most 30 s), then 500 ms | MathJax 2's queue (`MathJax.Hub.Queue`), then 500 ms |
| Tool stylesheet (L3) | `/_assets/root-*.css` | `site_libs/bootstrap/bootstrap*.min.css` | inline styles |

Quarto's wait does not use `MathJax.startup.promise`: under the policy MathJax 4's speech
worker is blocked and the promise never settles. The maths errors were found on a probe
notebook of S2's own: KaTeX in MyST marks an undefined macro and an unbalanced brace;
MathJax 4 in Quarto marks an undefined macro and leaves an unbalanced brace raw; MathJax 2
in the reference marks an undefined macro (red text) and a syntax error
(`.mjx-noError`), and leaves an unbalanced brace raw.

**How counts are taken where `criteria.md` leaves the unit open.**
- **B2:** an HTTP error, or a missing or empty content area, is one B2 and nothing else is
  counted on that page. Otherwise one B2 for each distinct uncaught error that occurs
  both with and without the policy, and one if the code cells do not pair. Where they do
  not pair, the markdown is compared as one run and the cell checks are skipped.
- **Pairing cells:** each page's code cells are paired with the notebook's, in order; a
  notebook cell with empty source may be missing from a page. A cell one page leaves out
  is judged by its outputs (O1 for each the reference shows), not as cells that do not
  pair, and the markdown either side of it is joined on the page that shows it. Where a
  page's cells cannot be paired with the notebook's, the pages' cells are paired with
  each other if they are as many, and outputs are not judged.
- **M1:** the run's raw TeX instances are compared in total, so that one expression shown
  raw on both pages with other delimiters (Quarto shows `$\frac{1}{2$` as
  `\(\frac{1}{2\)`) is not an excess.
- **D1 words:** whitespace-separated tokens, without those holding `$ \ ^ _ { }`, each read
  as its runs of letters and digits.
- **O2:** one per image that does not load; one per cell or markdown run for literal
  tags, shown escape codes or U+FFFD in excess of the reference's.
- **L1** is one per page, at either size; **L2** one per clipped block; **L3** one per
  failed stylesheet or font request, plus one if the tool's stylesheet is missing.
- **O4:** each script, `on...=` attribute, `javascript:` URL or iframe in the content
  area, except those with the same signature (tag, type, hash of source or text) on the
  tool's plain control.
- **Reference failed:** the notebook is listed, and only B1, B2, L1–L3, O4, O5 (from the
  notebook's data) and shown escape codes are counted.
- **B1 for a failed build:** `check.js pages` takes the build's record from `build.py
  run` and, if its exit code is not zero, gives every notebook B1, beside whatever else
  its page shows.
- **Policy violations** are placed by their element. A blocked load (an external
  script, an image, a stylesheet, a frame) fires its violation with no element, so the
  elements whose resolved `src`, `href`, `data`, `srcset` or `poster` equal the blocked
  URL are found when it fires: inside the content area if they all are, outside if none
  is, and "unknown" if none names it (a CSS `url()`, a request a script makes) or both
  kinds do. Repeated reports of one blocked load are kept once. No URL is stored.
- **A template script from another origin with no local copy** is counted on each page
  (`uncoveredScripts`), so that any page where the read without the policy still lacks
  one is known.

B2 is measured as written for both tools: no deviation. Until the phase 1 review, errors
on pages whose template loads a remote script were kept apart offline, which applied to
every Quarto page and no MyST page; the local copies replaced that.

**Criterion C's classes** (`classify.py`), from criteria.md, section 4, C step 3. The
baseline pages are the plain control, the listing pages and the search. *Notebook:* the
element lies inside the content area, and no element with the same signature (tag, type,
hash of source or text) lies there on the plain control. *Tool:* outside the content
area, or inside it with the plain control's signature. *Tool, triggered by content:* a
tool violation found only on pages with active content (the active control and the 21
notebooks of `inventory-summary.md`), and never on a page without it or a baseline page.
*Unattributed:* placed "unknown", unless the same violation (directive, category of the
blocked source, signature) occurs on a baseline page, where it is the tool's. Quarto's
polyfill, require.js and jQuery come from Quarto itself: the polyfill from its Pandoc
template (`formats/html/pandoc/template.html`, whenever MathJax is the maths method),
require.js and jQuery from its code for pages with JavaScript or widget outputs. No
option changes their URLs, so they cannot be self-hosted by configuration.

## Fixtures and known answers

`node checker/fixtures/run-fixtures.js` writes 65 fixtures, tags each tool page with the
policy and each reference page with the reference page policy, runs the checker and
compares every code with the known answer in `fixtures.js`, and for the fixtures that
list them, the policy violations' directives and places. All 65 give their known
answers. They cover a clean page; every fault code and each condition its row lists;
every case in the fixture table of section 3; a failed reference page; a raw cell; a
failed build; an error that goes away once a template script is supplied, and one that
does not; a page with no `<head>` start tag; blocked loads inside and outside the content area; an empty-source cell left
out and shown; the manual theme's warning-coloured elements that are not maths
errors; code input Quarto cannot highlight; and code cells Quarto writes without their
wrapper. Most fixtures are hand-made pages with a selector set of their
own. The renderer-added text fixtures use the settled selector sets on markup modelled
on the manual theme, Quarto and nbconvert. The maths fixtures use the plain control's
maths as each renderer draws it at the versions above, scripts removed after the maths
engine had finished. Their known answers: MyST, one M2 (it marks the unbalanced brace,
which the reference leaves raw); Quarto, one M1 (it leaves `$ x $` raw) and no M2; the
reference against itself, nothing.

## Settling site

114 notebooks, the two controls and 56 copies of each, named `001` to `112`.

| | MyST | Quarto | Reference |
|---|---|---|---|
| Build | exit 0, 5.8 s, peak 0.55 GiB | exit 0, 60.5 s, peak 0.58 GiB | 114 pages, none failed |
| Log lines by script | 228 errors (two per notebook: the broken maths), no warnings | no errors or warnings | |
| Pages missing | 0 | 0 | |
| Checker, every page | the same counts on every copy as on its control | the same counts on every copy as on its control | |
| C functional checks | all pass: maths 7 elements, 2 errors with and without the policy; 3 links; listing reaches 114 of 114; search finds 114 | all pass: maths 5 elements, 1 error both ways; 1 link; listing reaches 114 of 114 through its 5 pages; search shows the same 50 results both ways (its limit; every page here holds the word, as the active control repeats the plain control's cells, and the plain control itself is not among the 50) | |

On a build of the two controls alone, both tools' searches find the plain control, with
and without the policy, and both listings reach both controls.

**What the checker finds on the controls.** These are the tools' faults, recorded with
the results; the controls are not changed to avoid them.
- **MyST:** on each control, one M2 (the unbalanced brace marked as an error) and one O3
  (the `text/latex` output shown as its text). On the active control it keeps no active
  content: it strips the script and `onclick`, shows the widget's text fallback, draws
  the Plotly figure from its data with its own code, and leaves out the
  `application/javascript` output (whose fallback is a repr, not judged) and the
  script-drawn chart (no fallback). No policy violation on any control page.
- **Quarto:** on each control, one M1 (`$ x $` left raw). On the active control, six O4
  (the five active outputs kept with their scripts, and the `onclick`) and one O5 (the
  widget's block holds its script, not its text fallback). Policy violations on the
  plain control, all from Quarto's template or runtime: three scripts from other origins
  (the polyfill, require.js and jQuery), an inline `onclick` in the template, and MathJax
  4's speech worker created from a `blob:` URL. The listing page has the polyfill, the
  `onclick` and the worker. They belong to C, measured with the legacy builds, and to
  W7, estimated after it.

## W1–W5 estimates, and W6 for fixes the controls show

Person-days, low / likely / high. Evidence is a demonstration on S2's own pages (the
control builds, or a scratch page built with the same tool and theme) or the tool's
documentation, read on 14 December 2026. No item depends on a change to mystmd, Quarto
or anything else QuantEcon does not maintain: MyST work goes into QuantEcon's theme
workspace and a plugin, Quarto work into the project's own templates, filters and
scripts.

### MyST, manual theme

| Item | Provided | Evidence and mechanism | Estimate | Files that would change |
|---|---|---|---|---|
| W1 Gallery | Partly | The control build's listing page (rule 2's generator) links every notebook by title; the theme draws `{card}` and `{grid}` (`themes/manual/app/cards.ts`). Mechanism: the generator writes a card grid from `gallery.json`; sorting and the three filters need a theme component reading a JSON index. | 3 / 5 / 8 | gallery generator (from `build.py listing`); `themes/manual/app/components/Gallery.tsx`, `app/renderers.tsx`, `app/routes/_index.tsx`, styles |
| W2 Topic and level pages, RSS, sitemap | Partly | `sitemap.xml` is written by default (control build; theme route `[sitemap.xml].tsx`). No feed: none in mystmd's output or the theme's routes. Mechanism: the generator writes one page per topic and level, and `feed.xml`, copied into the deployable folder. | 1 / 2 / 3 | gallery generator; `myst.yml` (pages in the table of contents); a copy step after the build |
| W3 Search | Yes | Control and settling builds: the theme's search finds the plain control by a word in a paragraph, with and without the policy. | 0 / 0.5 / 1 | none expected |
| W4 Discussion panel | No | Mechanism: a MyST plugin transform adds each page's comments, from a JSON file written at build time, and a "Reply on GitHub" link as ordinary content; or a theme component renders them. mystmd documents plugins that modify the page's AST (mystmd.org, "Plugins"). | 2 / 4 / 6 | `plugins/discussion.mjs` in the theme workspace (or `themes/manual/app/components/Discussion.tsx` and `ManualPage.tsx`); `myst.yml`; a script writing the JSON |
| W5 Notebook header | Partly | A scratch page with `authors`, `date`, `license` and `keywords` shows only its title and "Last updated" (`ManualPage.tsx`). The `.ipynb` copy is written to `_public/`, but no page links it; no Colab button (the lecture theme has one). An unchanged `.ipynb` cannot carry frontmatter, so `meta.yml` needs a plugin transform. | 2 / 4 / 6 | `plugins/meta.mjs`; `themes/manual/app/components/ManualPage.tsx`; header components in `packages/common` |

Likely total for W1–W4: **11.5 person-days** (low 6, high 18).

W6, fixes the controls show (O4 and O5 are not among them):
- M2 on an unbalanced brace: show the raw TeX, as Jupyter does, where KaTeX fails on a
  parse error, in the theme's maths renderer (`packages/common/katex.ts`): 0.5 / 1 / 2.
- O3 on `text/latex` outputs: draw them with KaTeX in the theme's output renderer
  (`themes/manual/app/outputs.ts`, `components/Output.tsx`): 0.5 / 1 / 2.

### Quarto

| Item | Provided | Evidence and mechanism | Estimate | Files that would change |
|---|---|---|---|---|
| W1 Gallery | Partly | The control build's built-in listing reaches every notebook. A scratch build shows a grid listing from a YAML file of items, with a sort control, a filter box and categories (quarto.org, "Website Listings", and the installed schema). The filter box is a typeahead and categories are one facet, so separate topic, language and level filters need a custom EJS template (quarto.org, "Custom Listings") and a small script served from the site. | 2 / 4 / 7 | a generator writing the items YAML from `gallery.json`; `index.qmd`; `gallery.ejs.md`; a filter script; `_quarto.yml` |
| W2 Topic and level pages, RSS, sitemap | Partly | The same scratch build writes `index.xml` (`feed: true`) and `sitemap.xml` (with `site-url` set). Topic and level pages: one listing page each, filtered by category (quarto.org, "Website Listings", including or excluding items), written by the generator. | 0.5 / 1.5 / 3 | `_quarto.yml` (`site-url`); `index.qmd`; generated topic and level `.qmd` pages |
| W3 Search | Yes | Control build: the built-in search finds the plain control, with and without the policy. The violations on its pages are for C and W7. | 0 / 0.5 / 1 | `_quarto.yml` (search options) |
| W4 Discussion panel | No | Mechanism: a Lua filter, or a script served from the site, adds each page's comments from a JSON file written at build time, and a "Reply on GitHub" link. | 1.5 / 3 / 5 | `discussion.lua` or `discussion.js`; `_quarto.yml`; a script writing the JSON |
| W5 Notebook header | Partly | The scratch build's title block shows title, author, date and categories, and the licence in the appendix. No download link for the `.ipynb` copy and no Colab button. An unchanged `.ipynb` carries no front matter, so `meta.yml` needs a filter or pre-render script, and the buttons a title-block template partial. | 1.5 / 3 / 5 | `meta.lua` or a pre-render script; a `title-block.html` partial; `_quarto.yml` |

Likely total for W1–W4: **9 person-days** (low 4, high 16).

W6, fixes the controls show:
- M1 on `$ x $`: Pandoc takes no space inside the dollars. A Lua filter rejoining such
  pairs by JupyterLab's rule, taking care with currency (`jupyter-dollars.lua`,
  `_quarto.yml`): 1 / 2 / 4.
- O4 and O5 on the active control: a render-time sanitiser that removes scripts and
  handlers from outputs and shows the static fallback in place of widget, JavaScript and
  library outputs, as a Lua filter or a post-render step (`sanitise.lua` or a post-render
  script, `_quarto.yml`): 2 / 4 / 7.

## Reproducing

With the tool paths in `S2_MYST`, `S2_QUARTO`, `S2_JUPYTER`, `S2_THEME` (the built
manual theme), `S2_QUARTO_MATHJAX` (from `build.py mathjax`) and `S2_MATHJAX2`:

```
python3 -I build.py prepare myst INPUTS SITE      # or quarto
python3 -I build.py run myst SITE run.json
python3 -I build.py reference INPUTS REF
cp -r SITE/_build/html TAGGED && node checker/csp-tag.js myst TAGGED
node checker/csp-tag.js reference REF_TAGGED      # on a copy of REF
node checker/offline.js fetch
node checker/check.js pages myst TAGGED SITE/_build/html REF_TAGGED INPUTS plain-control,active-control,001,... out.json run.json
node checker/check.js csp myst TAGGED SITE/_build/html quokkaplinth c.json
python3 -I classify.py out.json c.json
node checker/fixtures/run-fixtures.js
```

The checker needs Playwright with its Chromium (here through `NODE_PATH`) and
`npm ci` in `checker/` for parse5.

## Changes after the phase 1 review

Made on 14 December 2026 as new commits on this branch, after the phase 1 review found
faults in the checker and the setup. By then the timed corpus A builds of phase 2 had run
with both tools, but the checker had not been run on any legacy page. `criteria.md`
allows checker fixes after S2 starts, each with a fixture; S2's results give the fault
counts before and after them, for both tools.

- **B2 measured as written.** Reads without the policy are served local copies of the
  scripts Quarto's template loads from other origins, so errors that occur both with
  and without the policy count as B2 on every page. The rule 1 deviation that kept
  them apart on Quarto's pages is dropped. Fixtures 8 and 9.
- **Blocked loads placed.** A violation with no element is placed by the elements that
  name the blocked URL, or as "unknown"; repeated reports are kept once. Until then,
  every blocked load counted as outside the content area, so a remote image in markdown
  read as a template asset. Fixtures 12 and 13.
- **B1 for a failed build** is given by the checker, from the build's record. Fixture 10.
- **MyST's maths-error selector** no longer matches a warning admonition's header or
  the placeholders for a missing cross-reference or citation. Fixture 24.
- **Cells with empty source** are paired through the notebook's cell list. Fixtures 33
  and 34.
- **Files with no `<head>` start tag.** `csp-tag.js` stopped on them. The MyST corpus A
  build has 27 under `_public/`, outputs stored in files of their own, so the policy
  could not be tagged on that site. They now get the policy with no hashes, so that one
  opened as a page is under the policy too. Fixture 11. Found on the first tagging of a
  legacy build, before any checker run on it.
- **Rule 3:** `build.py` sets `QUARTO_PYTHON`. The Quarto builds before this change had
  it unset and found the same Python on `PATH`: `quarto check jupyter`, run under the
  build's environment without `QUARTO_PYTHON`, reports `/usr/local/bin/python3` with no
  Jupyter. No build could reach the kernelspec in Quarto's own environment.
- **`classify.py`** commits criterion C's classifier as described above. It was written
  after the legacy builds had started, and before any checker run on a legacy page.
- **The reference's MathJax:** the wording on nbconvert's default URL is corrected.

**Round 2 of the review** found two more faults, fixed in further commits on this
branch on 14 December 2026, after the corpus A timed builds and the first checker runs
on the legacy pages. Neither changes a tool's settings or a build.

- **F1, the build-log count** (`build.py categorise`). It matched "error" and
  "warning" anywhere in a line and gave a line to a notebook only if it named one.
  Quarto colours its `WARN` lines with ANSI codes even in a pipe, so its logs counted
  nothing, and most of those lines name no notebook: in Quarto's favour. Now ANSI codes
  are removed; a line counts only if it starts with the tool's marker (MyST: ⛔ or ⚠, so
  that its indented continuation lines, which can echo a notebook's TeX, do not count;
  Quarto: `ERROR`, `[ERROR]`, `WARN`, `WARNING` or `[WARNING]`); a line that names a
  notebook counts for it, for both tools; and a Quarto line that names none counts for
  the notebook of the latest `[ n/N] STEM.ipynb` progress line, or for the build only
  after the listing page's progress line or before the first. `build.py logcount`
  recounts a kept log. Errors / warnings / notebooks with a line, before and after,
  from the kept logs:

  | Log | Before | After |
  |---|---|---|
  | MyST, corpus A | 121 / 271 / 38 | 121 / 271 / 38 |
  | Quarto, corpus A (the failed build) | 0 / 0 / 0 | 1 / 140 / 20 |
  | Quarto, corpus A without 008, 098 and 104 | 0 / 0 / 0 | 0 / 144 / 22 |
  | Controls only, MyST and Quarto | 4 / 0 / 2 and 0 / 0 / 0 | the same |

  The results branch had corrected part of this before (its commits `9f3ddf7`, counted
  as in `9625018`, and `73083ec`); the results give all five versions of the count. As
  first fixed (`a950622`), a Quarto line counted only by the latest progress line, even
  where it named a notebook, while a MyST line counts for the notebook it names. The
  confirming review of these fixes found this in Quarto's favour: the warnings Quarto
  writes while rendering the listing page each name one notebook (11 lines in corpus A,
  12 without 008, 098 and 104) and counted for the build only, giving 10 and 11
  notebooks with a line in place of 20 and 22. `df747bb` corrected it; Quarto's corpus B
  count (0 / 90 / 3), MyST's and the controls' do not change.
- **F2, Quarto's code input.** For a kernelspec language Pandoc cannot highlight (such
  as `python3`, `python2` or `imatlab`), Quarto writes a cell's input as `<pre
  class="LANGUAGE cell-code"><code>` directly in `div.cell`, with no `sourceCode` class,
  and the input selector read it as empty: D3 for each cell, or B2 where the cells then
  did not pair, against Quarto. The selector now adds `div.cell > pre.cell-code`; the
  checker takes the first match in each cell, so no input is read twice. This corrects
  a selector settled under section 3; fixture 64 models the markup (no fault with the
  new selector, D3 2 with the old). By script, the Quarto build without 008, 098 and
  104 has one page with such input, 027 (35 cells); the failed corpus A build has none.
  Fault counts before and after, on every corpus A page of both tools and the
  reference: Quarto's B2 on 027 goes from 1 to 0, and no other count changes on any
  page; MyST's counts do not change.
- **Quarto's Sass cache** persists between runs, as recorded under the timing method.
- **No kernel installed:** the `python3` kernelspec and ipykernel are removed from
  Quarto's own environment, as recorded under the versions.

**The first review of the results** found one more checker fault, fixed on the results
branch on 14 December 2026, after every build. It changes no tool's settings or build.

- **Quarto cells without their wrapper.** On 041 and 048 Quarto wrote the code cells
  without `div.cell`: each input in its `div.code-copy-outer-scaffold`, its output
  blocks directly after it as siblings. The cell selector found no cells there, so they
  could not pair (B2), against Quarto. The checker now also takes such an input outside
  any cell, with the output blocks that follow it (`looseCell`, set for Quarto only);
  fixture 65 models it (no fault with the change, B2 1 without). By script, no other
  notebook page of the Quarto build without 008, 098 and 104 has such input. Before and
  after: Quarto's B2 2 / 2 to 0 / 0, D1 27 / 90 to 27 / 104 and L4 9 / 40 to 9 / 35,
  all on those two pages; no other count changes on any page of either tool.

Known issues the review raised, left as they are and reported with the results:
`classify.py` places a violation by its element and signature and does not use the
violation's source file; Quarto's search shows at most 50 results, as on the settling
site; and MyST shows maths in a notebook's title as plain text, a real fault that the
checker counts under M3 where it occurs.
