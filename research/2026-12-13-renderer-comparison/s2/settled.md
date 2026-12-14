# S2: what was settled before the legacy builds

Step S2 of QuantEcon/project-notes#12, phase 1. This file records what `criteria.md`,
section 2, rule 8 requires before any legacy notebook is built: the controls, each
tool's configuration and the reference's command, the checker with its selectors,
maths-error elements, waits, fixtures and known answers, the machine, and the W1–W5
estimates with W6 estimates for fixes the controls show. Everything here was made and
run on 14 December 2026, on the settling site and the controls only. No legacy notebook
had been copied, built or read when it was committed.

## Files

| Path | Contents |
|---|---|
| `controls/plain-control.ipynb`, `controls/active-control.ipynb` | The two control notebooks of rule 2. Their outputs are written by hand, not executed. The plain control's search word is `quokkaplinth`. |
| `build.py` | Prepares, builds, times and measures a site, and makes the reference pages. Prints only exit codes, times, sizes and counts. |
| `lo-up-exec.py` | Brings up loopback in a new network namespace, so that builds run with no network. |
| `sites/myst/myst.yml`, `sites/quarto/_quarto.yml`, `sites/quarto/index.qmd` | Each tool's whole configuration. |
| `checker/` | The checker (`check.js`, `extract.js`, `notebook.js`, `faults.js`), the policy tag script (`csp-tag.js`), a local server (`serve.js`) and the selectors (`selectors.json`). |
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
  generated `index.md`.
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

No Jupyter kernel is installed (`jupyter kernelspec list`: no kernels).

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
(`build.py reference`). The URL replaces the template's cdnjs MathJax 2.7.7 with the
same version and configuration served from the folder.

**Runtime limits.** None set, for either tool. The defaults on this machine: Node's V8
heap limit is 8,240 MiB; Quarto's own launcher passes Deno
`--max-old-space-size=8192 --max-heap-size=8192`; the open-file limit is 20,000. All are
below T's 16 GB line.

**Policy tag (criterion C).** `csp-tag.js` inserts the reference policy as the first
child of `<head>` in every page of a copy of the deployable folder, adding a
`'sha256-...'` source to `script-src` for each of the tool's inline scripts outside the
content area, never for one inside it. Reference pages get the reference policy with
`'unsafe-eval'` added to `script-src` and no hashes: nbconvert's MathJax 2 evaluates its
inline configuration with `eval`, and without `'unsafe-eval'` it typesets nothing (0 of
7 maths elements on the plain control; 7 with it, as without any policy). No inline
script runs on a reference page, so the reference shows only what Jupyter shows without
running notebook scripts.

## The checker

`check.js` serves each folder on 127.0.0.1 and reads each page in headless Chrome at
1280 × 800, then 390 × 844. Requests to any other origin are aborted, so no count
depends on the network. Each tool page is read twice, with the policy tag and without
it; the reference page once, tagged. It prints and stores only indices, counts, fault
codes, violation categories and hashes; an uncaught error's message is kept only as a
hash. The selectors, maths-error elements and waits are in `checker/selectors.json`:

| | MyST (manual theme) | Quarto | Reference (nbconvert lab) |
|---|---|---|---|
| Content area | `article.qm-doc` | `main#quarto-document-content` | `main` |
| Code cell | `[data-name='outputs-container']`, input in the `.qm-code` before it | `div.cell` | `.jp-CodeCell` |
| Input / output block | `pre` / `.qm-output` | `div.sourceCode pre, pre.sourceCode` / `.cell-output` | `.jp-InputArea-editor` / `.jp-OutputArea-output` |
| Maths | `.katex` | `mjx-container` | `.MathJax_CHTML` (hidden: `.MathJax_Preview`, `.MJX_Assistive_MathML`) |
| Maths error | `.text-myst-warning-text`, `pre:has(> .text-myst-error)`, `.katex-error` | `mjx-container` holding `mjx-merror` or a red `mjx-mtext` | `.MathJax_CHTML` holding `.mjx-noError`, `.mjx-merror` or a red `.mjx-mtext` |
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
- **B1 for a failed build** is given to every notebook when the results are gathered,
  from the build's exit code.

**Deviation under rule 1 (both tools): B2's uncaught errors offline.** B2 counts an
uncaught error only if it also occurs without the policy. With requests to other origins
aborted, an error on a page whose template loads a script from another origin cannot be
told apart from one caused by that script being absent offline. On such pages errors
that occur in both runs are recorded as `offlineErrors` and not counted as B2. The
nearest measurement is the same for both tools. Today it applies to every Quarto page
(its template loads a polyfill whenever MathJax is the maths method, and require.js and
jQuery from jsDelivr on pages with HTML or JavaScript outputs) and to no MyST page.

## Fixtures and known answers

`node checker/fixtures/run-fixtures.js` writes 55 fixtures, tags each tool page with the
policy and each reference page with the reference page policy, runs the checker and
compares every code with the known answer in `fixtures.js`. All 55 give their known
answers. They cover a clean page; every fault code and each condition its row lists;
every case in the fixture table of section 3; a failed reference page; a raw cell; and
this file's deviation. Most fixtures are hand-made pages with a selector set of their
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
node checker/check.js pages myst TAGGED SITE/_build/html REF_TAGGED INPUTS plain-control,active-control,001,... out.json
node checker/check.js csp myst TAGGED SITE/_build/html quokkaplinth c.json
node checker/fixtures/run-fixtures.js
```

The checker needs Playwright with its Chromium (here through `NODE_PATH`) and
`npm ci` in `checker/` for parse5.
