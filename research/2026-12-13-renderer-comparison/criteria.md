# Renderer comparison: pass criteria

Written on 13 December 2026, before any notebook was rendered with either tool, for
step S2 of QuantEcon/project-notes#12. S2 measures each tool against these criteria as
written. Every threshold here is a proposal for the owner and is listed at the end; S2
does not change one after rendering starts.

The result is advice for the owner's decision in QuantEcon/project-notes#43. It is not a
ruling.

## 1. What is compared

- **MyST:** `mystmd` with the thinnest theme that works, starting from
  `QuantEcon/quantecon-theme.mystmd` at `ba1781f`, built as a static site with
  `myst build --html`. S2 picks the theme on the control notebook (section 2) and records
  why. Two facts from the workspace bear on the choice. The manual theme already sanitises
  output HTML against JupyterLab's allowlist (`themes/manual/app/outputHtml.server.ts`),
  and the shared search lives in `packages/common`. The manual theme's README asks for
  mystmd 1.11.0 or later and Node 22.22 or later.
- **Quarto:** a Quarto website project that renders the `.ipynb` files as they are, with
  its default notebook rendering, and has one listing page of all notebooks.
- **Corpus A:** the 112 legacy notebooks of `QuantEcon/notebook-gallery` at `22e3922`, as
  counted in [`inventory-summary.md`](inventory-summary.md). All 112 parse.
- **Corpus B:** 1,000 notebooks made by copying corpus A (section 2, rule 6).

Nothing is executed in either tool.

## 2. Ground rules for S2

1. **Fixed before results.** If a criterion cannot be measured as written, S2 records
   the deviation and why, and takes the nearest measurement on both tools.
2. **One configuration per tool, settled on a control notebook.** S2 writes a control
   notebook of its own, not a legacy one. It contains:
   - a heading and inline and display maths (`$`, `$$`, `\begin{align}`);
   - stdout and stderr streams;
   - a `text/plain` result, an HTML table, a PNG, an SVG and a `text/latex` output;
   - an error with an ANSI-coloured traceback;
   - an HTML output with a `<script>` and an `onclick` attribute;
   - an `application/javascript` output and a widget output, each with a `text/plain`
     fallback;
   - a word to search for.

   Each tool's configuration is settled on this notebook before any legacy notebook is
   rendered: theme, settings, maths method, any post-build step, and the page selectors
   the checker uses to find outputs and maths. S2 records it with exact versions of the
   tools, Node, Chrome and the theme commit. Every measurement below uses that one
   configuration.
3. **No execution.** MyST runs without `--execute`. Quarto has execution turned off in the
   project (`execute: enabled: false`). Both build in an environment with no Jupyter
   kernel installed, so nothing can run. S2 records the commands.
4. **Index numbers only.** Inputs are copied under index names (`001.ipynb` to
   `112.ipynb`) using the private index map, never committed. Results are keyed by
   index. Nothing rendered from a legacy notebook enters the repository: no page, no
   screenshot, no page text. They carry author names and the notebooks' own text. The
   built sites reach the owner outside this repository.
5. **No legacy text to a model.** Until the owner decides whether notebook text may be
   sent to a model provider (design, section 5.3), no legacy notebook, rendered page or
   screenshot is passed to a model. The checker records counts and fault codes only.
6. **Corpus B.** Copy *k*, for *k* from 1 to 1,000, is a byte-for-byte copy of legacy
   notebook ((*k* − 1) mod 112) + 1, saved as `c0001.ipynb` to `c1000.ipynb`.
7. **Same inputs, same checker.** One checker script, driving headless Chrome, runs on
   both tools' output. Only the selectors fixed in rule 2 differ.

## 3. Fault taxonomy

The checker gives each legacy page in corpus A a count for each fault code below.
Expected counts come from the notebook's JSON, using the rules in `inventory.py` where
they apply. *Visible text* means the rendered text of the notebook's content area,
excluding code input blocks, read after the page's maths engine has finished (a wait set
per tool on the control notebook).

**Expected outputs.** Each output in a notebook expects one block on the page, with two
exceptions. Consecutive streams of the same name in one cell count as one block. An
output expects nothing when it has no `text/plain`, image or safe HTML fallback and all
its types are ones the design removes: `application/javascript`, widget views, and other
JavaScript-library types (Plotly, Bokeh, Vega).

| Code | Fault | Detected by |
|---|---|---|
| B1 | No page | The build reports an error for the notebook, or produces no page for it. |
| B2 | Broken page | HTTP error; empty content area; or an uncaught error from the site's own JavaScript on load. |
| M1 | Raw TeX | Visible text contains `$$`, `\(`, `\[`, `\begin{`, or a `$...$` pair that meets the inventory's inline rule. |
| M2 | Maths error | The maths engine's error marker in the page (KaTeX `.katex-error`; MathJax `merror` or `mjx-merror`), or a maths warning in the build log naming the notebook. |
| M3 | Maths missing | Rendered maths elements in the markdown, plus M1 instances, are fewer than the notebook's markdown maths markers (`md_math_inline` + `md_math_display`). |
| O1 | Output missing | Fewer output blocks than expected outputs. |
| O2 | Output broken | An image that does not load (failed request, or zero natural width). Markup shown as text: a literal `<table`, `<div`, `<img` or `<svg` in an output that carries it as `text/html` or `image/svg+xml`. Visible ANSI escape codes (such as `[0;31m`). A U+FFFD replacement character the notebook does not contain. |
| O3 | Output downgraded | The output carries an allowed rich type but the page shows only its `text/plain`. Allowed rich types: `text/html` with visible content once scripts are removed, `text/markdown`, `text/latex`, PNG, JPEG, GIF, SVG. |
| O4 | Active content kept | A `<script>`, `on...=` attribute, `javascript:` URL or `<iframe>` from the notebook reaches the built page or the data files it loads, or a JavaScript or widget output is wired to run. The control page is the baseline, so the tool's own scripts are not counted. |
| L1 | Page scrolls sideways | The document is wider than the viewport by more than 1 px. A scroll box inside the page is not a fault. |
| L2 | Content clipped | An output or display-maths block is wider than its box and its overflow is hidden or clipped, so part of it can neither be seen nor scrolled to. |
| L3 | Unstyled | A stylesheet or font request fails, or the page loads without the tool's stylesheet. |
| L4 | Markdown not converted | Visible text has a line starting `# ` to `###### `, a `**` pair or `](`, or a literal tag (such as `<br`) that the notebook's markdown uses as markup outside code. |

Layout codes are checked at two viewport sizes: 1280 × 800 and 390 × 844.

A notebook is **clean** when it has no B, M, O1–O3 or L fault. O4 is counted apart: the
design requires a render-time sanitiser whichever tool is chosen. Its count shows how much
the sanitiser must remove, and its cost goes under W6. Raw cells (three, in one notebook)
are not judged.

**Checking the checker.** S2 validates the checker on the control notebook, which must
give no faults, and on deliberately broken versions of it. For example, an expression
with an undefined macro must give M2, and a built page with one of its image files
deleted must give O2. The owner's check of the
verification sample (section 6) is the check on legacy pages. A checker error found there
is fixed, the checker is rerun on both tools, and the change is recorded. Thresholds do
not move.

## 4. Criteria

| ID | Criterion | Pass rule (proposals) |
|---|---|---|
| R | Faults in maths, outputs and layout | Every notebook gets a page (no B1), and at least 95% of corpus A (107 of 112) is clean. |
| T | Build time at 1,000 notebooks | Clean build of corpus B in at most 10 minutes on a standard GitHub-hosted runner, within its memory. |
| Z | Output size and file count at 1,000 | At most 100,000 files; no file over 100 MiB. Size feeds P. |
| P | Fit within GitHub Pages' 1 GB limit | Projected size of the 1,000-notebook site at most 10^9 bytes. |
| C | Works under a CSP set by meta tag | No violation caused by the tool's own pages, and the functional checks pass, under the reference policy. |
| W | Work for the gallery, search and discussion panel | Likely total for W1–W4 at most 15 person-days, with no item depending on an upstream change. |

### R. Faults in maths, outputs and layout

- **Measured:** fault counts per code for each page of corpus A (section 3), with the
  reference policy of criterion C in place, as the site would ship. S2 also reports R
  without the policy, for information.
- **Reported:** clean count; count of notebooks with each code; the same by kernel
  language (python 73, julia 26, matlab 10, r 3); O4 counts.

### T. Build time

- **Measured:** wall-clock time of a full build of each corpus, from notebooks to the
  folder that would be deployed, including the listing page and search index. Peak
  memory is recorded too.
- **How:** remove outputs and caches first (MyST `_build`; Quarto `_site`, `.quarto`,
  `_freeze`). Time each build with `/usr/bin/time -v`, taking elapsed time and maximum
  resident set size. Run three times and report the median. Use a GitHub-hosted
  `ubuntu-latest` runner, as a public repository gets it, and record its CPU count and
  memory. Any local run is reported separately with the machine's specification.
- **Why ten minutes:** design section 7 considers an incremental cache only once a
  measured build exceeds ten minutes.

### Z. Output size and file count

- **Measured:** after the timed build, the sum of file sizes and the number of regular
  files in the deployable folder, and the largest file, for corpus A and corpus B. No
  compression.
- **Same contents:** both sites carry one downloadable `.ipynb` per notebook (design,
  section 6.4), a listing page and a search index. Size is reported with and without the
  `.ipynb` copies.
- **Projection:** the 1,000-notebook figure is the larger of the corpus B measurement and
  corpus A × 1000/112. Corpus B's copies are identical, so a tool that stores images
  under a content hash keeps one file per image across all its copies; copying alone
  would understate its size and file count.
- **Why these lines:** 100 MiB is GitHub's limit for one file in a git repository, which
  applies if the site is ever deployed from a branch. The 100,000-file line (100 per
  notebook) only flags an unusual count; this review knows of no GitHub limit on files in
  a Pages site.

### P. GitHub Pages' 1 GB limit

- **Measured:** the projected size from Z, with the `.ipynb` copies, against 10^9 bytes,
  the stricter reading of 1 GB. S2 rereads GitHub's page on Pages usage limits on the day
  and records its wording and date.
- **Context:** the legacy notebooks average 0.56 MB, so 1,000 of them come to about
  0.56 GB before any rendering. With one downloadable copy of each, everything else the
  tool writes must come to under about 0.44 GB: HTML, extracted images, page data, the
  search index and theme assets. That is about 0.8 times the notebooks' own size.
- **Reported:** the split of each site's size into notebook copies, images, page HTML and
  data, search index, and assets; and the number of notebooks of mean legacy size at
  which each site reaches 1 GB. If neither tool fits, S2 says how much of the size is
  the notebooks' own content, and whether serving downloads from the content repository
  would bring the site under the limit. The pass rule does not change.

### C. Content security policy by meta tag

GitHub Pages sends no custom headers, so the site sets its policy with a
`<meta http-equiv="Content-Security-Policy">` tag (design, section 7). The reference
policy, a proposal:

```
default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline';
img-src 'self' data: https:; font-src 'self' data:; connect-src 'self';
media-src 'self' data:; manifest-src 'self'; worker-src 'self';
object-src 'none'; frame-src 'none'; base-uri 'self'; form-action 'self'
```

How the test is done:

1. A post-build script inserts the tag as the first child of `<head>` in every HTML page,
   because a meta policy only covers what follows it. If the tool can place it there
   itself, S2 records that instead.
2. The site is served over local HTTP by a server that sends no policy header, such as
   `python3 -m http.server`.
3. Each page is loaded in headless Chrome, driven by Playwright or Puppeteer. A
   `securitypolicyviolation` listener is installed before any page script runs, and
   console messages reporting policy violations are collected as well. Violations are
   counted per page, by directive and by blocked source.
4. The pages tested are the control notebook, the listing page, a search (type the
   control notebook's word and wait for results), and every page of corpus A.
5. A violation is the tool's own when it also occurs on the control or listing page, or
   when its source is one of the site's own files or inline code the tool emits. Any
   other violation comes from a notebook.
6. With the policy in place, four functional checks must pass: maths renders on the
   control page (no M1 or M2), links between pages work, search finds the control
   notebook, and the listing shows every notebook.

- **Pass:** no violation of the tool's own, and all four functional checks pass, under
  the reference policy unchanged.
- **Allowed, and costed under W7:** per-page hashes (`'sha256-...'`) for the tool's own
  inline scripts and styles, written into each page's tag by the post-build script; and
  self-hosting, by configuration, an asset the tool would load from another origin.
- **Not allowed:** `'unsafe-inline'` or `'unsafe-eval'` for scripts, `'unsafe-hashes'`,
  a fixed nonce, or another origin in `script-src`, `style-src`, `font-src` or
  `connect-src`.
- **Violations from notebooks** are reported per notebook. They are expected in the 21
  notebooks that the inventory shows carrying script, widget or JavaScript output, and
  they show what the sanitiser must remove. They do not fail the tool, but any fault they
  cause on the page counts under R.

### W. Work for the gallery, search and discussion panel

These are the parts of the first release's site that the tool does not draw by itself
(design, sections 6.1 to 6.3):

| Item | What is needed |
|---|---|
| W1 | Gallery: a card per notebook (title, summary, level, topics, language, date), read from `gallery.json` or the tool's own metadata. Sort by newest, recently discussed and editor's picks; filter by topic, language and level. |
| W2 | Topic and level pages, an RSS feed of new notebooks, a sitemap. |
| W3 | Search: full-text search across notebooks, working under the reference policy. |
| W4 | Discussion panel: on each notebook page, the thread's comments from a JSON file written at build time, and a "Reply on GitHub" button. |
| W5 | Notebook header: title, authors, level, topics, licence, dates, download and Colab buttons, from `meta.yml`. |
| W6 | Render-time sanitising (design, section 7), and fixes for any fault codes under R that need theme or template work. |
| W7 | The CSP work found under C. |

For each item and tool, S2 records four things:
- what is provided out of the box: provided, partly, or not provided;
- the evidence: a working demonstration in the S2 build, or the tool's documentation for
  the version used. A claim with neither counts as not provided;
- the mechanism: configuration, a template or theme component, a plugin or filter, or a
  separate build script;
- an estimate in person-days, as low, likely and high, naming the files or components
  that would change.

- **Pass:** likely total for W1–W4 at most 15 person-days, with no W1–W4 item depending
  on a change to a project QuantEcon does not maintain, such as upstream mystmd or
  Quarto. W5–W7 are reported and feed the recommendation, but do not decide W.
- Estimates are judgement, and the owner weighs them as such. Forwarding stubs for old
  addresses are left out: they are plain static files whichever tool is chosen.

## 5. From results to a recommendation

S2 tabulates pass or fail for each criterion and tool, with the measured values and the
margin to each line. Then:

- **One tool passes every criterion:** S2 recommends it, naming its weakest margins.
- **Both pass:** S2 compares the clean count (R), the likely work for W1–W7, and the
  margins on T and P. It recommends the tool that is ahead on R and W together. If they
  split, S2 states the trade-off and leaves it to the owner. S2 also lists factors this
  comparison does not measure, such as QuantEcon already maintaining the MyST theme
  workspace (design, section 6.1), and the skills of whoever will maintain the site.
- **Neither passes:** for each tool, S2 lists the criteria failed, and says whether each
  failure is fixable by work (with an estimate) or inherent to the tool. S2 then sets out
  what a small custom renderer would need (design, section 6.1):
  - conversion to HTML for the output and MIME types in the inventory;
  - maths for the constructs the inventory counts;
  - the sanitiser;
  - the page shell, notebook header, card and discussion panel;
  - gallery pages from `gallery.json`;
  - search;
  - pages that meet the reference policy by construction.

  Each part is estimated in the same three-point form as W.

The owner decides in QuantEcon/project-notes#43, by their own comment. S2 advises; it
does not rule on or close the decision.

## 6. Verification sample

The owner opens the same ten notebooks in each tool's output. They are chosen by a rule
fixed now and computed by `inventory.py`:
1. the three largest notebooks by file size;
2. then, in a fixed pseudo-random order (SHA-256 of `12:<index>`, where 12 is the task's
   issue number), the first notebook of each kernel language other than Python;
3. then the first notebook carrying script, widget or JavaScript output;
4. then further notebooks until there are ten.

The draws in steps 2 to 4 skip notebooks with no stored outputs and later copies of
identical files. The sample is 13, 14, 30, 32, 33, 43, 50, 69, 91 and 107; each one's
reason is in [`inventory-summary.md`](inventory-summary.md).

## 7. Proposals for the owner

Each of these is a choice made here, open to the owner's change before S2 begins:

1. R: at least 95% of corpus A clean (107 of 112), and every notebook built.
2. R: active content kept (O4) is counted apart from the clean count, and costed as
   sanitiser work (W6).
3. R: layout checked at 1280 × 800 and 390 × 844.
4. T: at most 10 minutes for 1,000 notebooks on a standard GitHub-hosted runner.
5. Z: at most 100,000 files at 1,000 notebooks, and no file over 100 MiB.
6. P: 1 GB read as 10^9 bytes, and the projection taken as the larger of the measured
   and the linear figure.
7. C: the reference policy, especially `style-src 'unsafe-inline'` (maths output and
   HTML tables commonly use inline styles) and `img-src https:` (images linked from
   other sites still load); per-page hashes for the tool's own inline code are allowed.
8. W: at most 15 person-days of likely work for the gallery, topic and level pages,
   search and discussion panel (W1–W4).
