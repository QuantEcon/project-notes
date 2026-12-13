# Renderer comparison: pass criteria

Written on 13 December 2026, before any notebook was rendered with either tool, for
step S2 of QuantEcon/project-notes#12. These criteria are the rules S2 follows. A change
before S2 starts is a commit to this file that states its reason. A change after S2
starts is recorded as a deviation in the results, with its reason. Every threshold here
is a proposal for the owner and is listed in section 7.

The result is advice for the owner's decision in QuantEcon/project-notes#43. It is not a
ruling.

## 1. What is compared

- **MyST:** `mystmd` with the thinnest theme that works, starting from
  `QuantEcon/quantecon-theme.mystmd` at `ba1781f`, built as a static site with
  `myst build --html`. S2 picks the theme on the control notebooks (section 2) and records
  why. Two facts from the workspace bear on the choice. The manual theme already sanitises
  output HTML against JupyterLab's allowlist (`themes/manual/app/outputHtml.server.ts`),
  and the shared search lives in `packages/common`. The manual theme's README asks for
  mystmd 1.11.0 or later and Node 22.22 or later. MyST has no built-in listing, so its
  listing is the minimum one defined in section 2, rule 2.
- **Quarto:** a Quarto website project that renders the `.ipynb` files as they are, with
  its default notebook rendering and its built-in listing page of all notebooks.
- **Reference:** each notebook rendered with `jupyter nbconvert --to html` (its `lab`
  template), which draws stored outputs and never executes. It is not a candidate. It
  stands for what Jupyter shows, wherever a rule compares a page with that (section 3).
- **Corpus A:** the 112 legacy notebooks of `QuantEcon/notebook-gallery` at `22e3922`, as
  counted in [`inventory-summary.md`](inventory-summary.md). All 112 parse.
- **Corpus B:** 1,000 notebooks made by copying corpus A (section 2, rule 6).

The corpus A and corpus B sites each also carry the two control notebooks of section 2,
so that criterion C tests them on the same site. A build of the two controls alone gives
the fixed cost that T and Z subtract. Nothing is executed in any of the three renderings.

## 2. Ground rules for S2

1. **Fixed before results.** If a criterion cannot be measured as written, S2 records
   the deviation and why in the results, and takes the nearest measurement on both
   tools.
2. **One configuration per tool, settled on control notebooks.** S2 writes two
   notebooks of its own, neither a legacy one. The *plain control* has no active content.
   It contains:
   - a heading;
   - inline and display maths: `$x$`, `$ x $`, `$$...$$`, and a bare `\begin{align}` and
     `\begin{pmatrix}`; and a broken-maths cell, with an undefined macro and an
     unbalanced brace;
   - stdout and stderr streams, one with ANSI colour codes (as in 8 legacy notebooks), and
     a stream over 25,000 characters (as in index 47; mystmd stores longer output content
     in a file of its own, which the manual theme's loader reads on the server up to
     1 MiB);
   - a `text/plain` result, an HTML table, a PNG, an SVG and a `text/latex` output;
   - a result whose only content is a one-line repr in angle brackets, such as
     `<object at 0x7f00>`, and a result whose `text/plain` is empty;
   - an error with an ANSI-coloured traceback;
   - a word to search for.

   The *active control* is the plain control plus five outputs:
   - an HTML output with a `<script>` and an `onclick` attribute;
   - an `application/javascript` output whose `text/plain` fallback is a one-line repr;
   - a widget output with a `text/plain` fallback that is not a repr;
   - a Plotly figure as Plotly's notebook renderer saves it, with
     `application/vnd.plotly.v1+json` and a `text/html` loader (10 legacy notebooks
     carry a Plotly, Bokeh or Vega MIME type);
   - a chart saved only as `text/html` that a `<script>` draws, with no static content
     (as index 49 has 11 Bokeh plots).

   Each tool's configuration is settled before any legacy notebook is rendered, on a
   *settling site* of 112 notebooks: the two controls and 110 copies of them, so that a
   listing that splits into pages at corpus A's size does so here too. What is settled:
   the changes from defaults allowed below; and, for each tool's pages and the
   reference's, the selectors the checker uses to find markdown, outputs and maths,
   the elements that show a maths error (from the broken-maths cell), and the wait
   before a page is read. S2 records it with exact versions of the tools, nbconvert,
   Node, Chrome and the theme commit. Every measurement below uses that one
   configuration.

   *Allowed changes from defaults*, and only these: the minimum project configuration
   each tool needs to build a site from the notebooks as they are; execution off (rule
   3); the listing and search below; the tool's default maths engine served from the
   site; the policy tag, script hashes and self-hosting of criterion C; one downloadable
   `.ipynb` per notebook (criterion Z); and, for MyST, the theme and its listing
   generator. The *thinnest theme that works* is the stock theme in the workspace that
   builds the settling site with listing and search and needs the fewest of these
   changes; it is used unpatched. No other change is made: a filter, a theme or template
   patch, an HTML rewrite or a setting that changes how notebooks render is instead
   estimated under W6, in the commit of rule 8 when the controls show the need.

   Each site has a listing page and search, and one rule covers both tools. Search is
   the tool's built-in search: Quarto's, and for MyST the shared search of the theme
   workspace (`packages/common`), so the MyST theme S2 picks must include it. The listing
   is Quarto's built-in listing page. MyST has none, so its listing is the thinnest page
   that works: for example, an index page generated before the build with a link to every
   notebook. The generator counts as W1 work. Without the policy, the settled listing
   reaches every notebook and search finds the plain control, on both sites.
3. **No execution.** MyST and nbconvert run without `--execute`. Quarto has execution
   turned off in the project (`execute: enabled: false`). All three run in an environment
   with no Jupyter kernel installed, so nothing can run. S2 records the commands.
4. **Index numbers only.** Inputs are copied under index names (`001.ipynb` to
   `112.ipynb`) using the private index map, never committed. Results are keyed by
   index. Nothing rendered from a legacy notebook enters the repository: no page, no
   screenshot, no page text. They carry author names and the notebooks' own text. The
   built sites reach the owner outside this repository.
5. **No legacy text to a model.** Until the owner decides whether notebook text may be
   sent to a model provider (design, section 5.3), no legacy notebook, rendered page,
   screenshot or build log is passed to a model. Build logs and checker output are parsed
   by script, and the checker records counts and fault codes only. No committed result
   quotes notebook text, or a log line that contains it.
6. **Corpus B.** Copy *k*, for *k* from 1 to 1,000, is a byte-for-byte copy of legacy
   notebook ((*k* − 1) mod 112) + 1, saved as `c0001.ipynb` to `c1000.ipynb`.
7. **Same inputs, same checker.** One checker script, driving headless Chrome, runs on
   both tools' output and on the reference. Only the selectors, error elements and wait
   fixed in rule 2 differ.
8. **Commit order.** Before it builds any legacy notebook, S2 commits these to this
   folder:
   - the two control notebooks;
   - each tool's configuration, and the reference's command;
   - the checker, with its fixtures and their known answers (section 3);
   - the W1–W5 estimates, and W6 estimates for fixes the controls show (criterion W).

   Results follow in later commits, so the history shows the order.

## 3. Fault taxonomy

The checker gives each legacy page in corpus A a count for each fault code below.
*Markdown text* means the rendered text of the notebook's markdown cells only: no code
input, no outputs, no code spans or code blocks, and no rendered maths (maths elements
are left out with their hidden annotations and assistive MathML). Where a page does not
wrap each markdown cell, as Quarto does not, it is the content area's text outside code
cells and their outputs. A *markdown run* is the markdown between two code cells, or
between a code cell and either end of the page. *Output text* is the rendered text of a
code cell's outputs. Text is compared after removing ANSI codes, applying
carriage-return overwrites and normalising whitespace, on both sides. Pages are read
once the maths engine has finished and outputs fetched after load are in place, a wait
set per renderer on the settling site (rule 2).

**The Jupyter reference.** Where a rule compares a page with what Jupyter shows, it
compares it with the reference page of the same notebook (section 1), read by the same
checker. The reference page is loaded offline under a policy that lets only its locally
served maths engine run, so no notebook script runs and nothing depends on the network.
A fault is counted only where the reference shows something the tool's page does not,
or where the tool's page shows as raw text what the reference renders. This covers
error text, literal markdown markers, maths typeset or not, which type of an output is
shown, and images. Outputs the design removes are judged by their static fallback
(below), and repr-only outputs by proposal 5. The checker pairs code cells on the two
pages in order, after setting aside on both any code cell with empty source and no
outputs, which a tool may drop; markdown runs are bounded by the paired cells. If a
notebook's reference page fails and S2 cannot fix the
reference build, the notebook is left out of R for both tools and listed; R's line stays
at 95% of the notebooks judged.

The inventory's Jupyter-rule maths columns predict what the reference typesets, and S2
reports per notebook where the reference differs from them. Its Pandoc-rule columns show
where a Pandoc-based tool is likely to differ.

**Expected outputs.** What the tool's page must show of each output is what the
reference shows of it. A wrapper element alone never counts as showing anything.

- *Stream:* the reference's text for it appears in its cell's output text. Streams are
  checked by text, not by counting blocks, because a tool may merge adjacent streams
  (`out_stream_switches`: 2,173 switches between stdout and stderr, in 16 notebooks).
- *Error:* the reference's text for it appears in its cell's output text: the traceback
  without ANSI codes, or `ename: evalue` where there is no traceback.
- *Rich output:* one the reference shows as an image, typeset maths, or markup beyond
  preformatted text. It needs a block of its own in its cell's output area showing an
  element of one of the output's rich types (an image for PNG, JPEG, GIF or SVG; a maths
  element for `text/latex`; markup for `text/markdown` or `text/html`) or the text of
  its `text/plain`. Blocks are matched to outputs in order; a block with no visible
  element and no text matches nothing.
- *Plain output:* one the reference shows as preformatted text only. Its text appears in
  its cell's output text.
- *Output the design removes:* one carrying `application/javascript`, a widget view, a
  JavaScript-library type such as Plotly, Bokeh or Vega, or markup with a `<script>` or
  an `on...=` attribute. Its *static fallback* is what is left of its other types once
  scripts and handlers are removed: a non-empty `text/plain`, an image, `text/latex`, or
  markup with visible content. It is judged as a rich or plain output by that fallback,
  and expects nothing if it has none, as for index 49's script-drawn Bokeh charts. A
  chart the site draws with its own code from one of the output's JavaScript-library
  types also counts as showing it.
- *Nothing expected:* an output the reference shows as empty, such as an empty
  `text/plain` (`out_plain_empty`: 6 outputs, all in index 87).
- *Not judged:* an output whose only content to show, or only static fallback, is a
  `text/plain` of one line in angle brackets, an object's default repr. This rule comes
  before the others. `out_repr_only` counts 49 such outputs without HTML, in 13
  notebooks, among them 14 `application/javascript` outputs in indices 7, 14 and 57.
  Showing it and leaving it out are both correct, for both tools
  (section 7, proposal 5). The reference shows it; the manual theme leaves it out by
  design (`isBareRepr` in `themes/manual/app/outputs.ts`).

| Code | Fault | Detected by |
|---|---|---|
| B1 | No page | The deployable folder has no page for the notebook, or the build exits non-zero, which gives every notebook B1. Errors and warnings in the build log are counted per notebook by script and reported apart from R. |
| B2 | Broken page | HTTP error; empty content area; code cells that do not pair with the reference's; or an uncaught error from the site's own JavaScript on load. |
| M1 | Raw TeX | In a markdown run, the tool's markdown text holds more raw TeX than the reference's: `$$`, `\(`, `\[`, `\begin{`, or a `$...$` pair by Jupyter's rule. |
| M2 | Maths error | An element that shows a maths error on the tool's page, beyond any error the reference shows in the same markdown run. Which elements these are is settled per renderer on the plain control's broken-maths cell (rule 2): for example KaTeX's `.katex-error`, MathJax's `mjx-merror`, or a theme's own fallback. They count as maths, not markdown text. |
| M3 | Maths missing | In a markdown run, the tool's rendered maths elements plus M1 instances are fewer than the reference's rendered maths elements. One M3 per run that falls short. |
| D1 | Markdown text dropped | In a markdown run, a word of the reference's markdown text is missing from the tool's, comparing the two as multisets of words after folding typographic quotes, dashes and ellipses to ASCII. Words holding `$`, `\`, `^`, `_`, `{` or `}` are left to M1–M3. One D1 per run with a missing word. |
| D2 | Markdown image dropped | In a markdown run, the tool's page has fewer images than the reference's, not counting remote ones; this covers attachments, data URIs and local files. One D2 per missing image. |
| O1 | Output missing | An output's expected text is not in its cell's output text, or a rich output matches no block. |
| O2 | Output broken | An image in an output or a markdown cell that does not load (failed request, or zero natural width) where the reference's loads. Markup shown as text: a literal `<table`, `<div`, `<img` or `<svg` in the output text of an output the reference shows as markup. ANSI escape codes in output text (such as `[0;31m`). A U+FFFD replacement character the reference does not show. Remote images in markdown (`md_images_remote`: 28 in 8 notebooks) are recorded but not judged, so that R does not depend on the network. |
| O3 | Output downgraded | A rich output's block shows only its `text/plain` or other preformatted text, and no element of any of its rich types. An element of any one of them is enough. |
| O4 | Active content kept | A `<script>`, `on...=` attribute, `javascript:` URL or `<iframe>` inside the notebook's content area (its markdown and outputs) in the live page's DOM after load, or a JavaScript or widget output wired to run. Data the page loads but does not draw, such as the raw HTML in MyST's page JSON, is not counted, and nor is a chart the site draws from an output's data with its own code. Elements of these kinds in the content area of the plain control page are the tool's own and are not counted. |
| O5 | Fallback blocked | An output the design removes, with a static fallback, whose block holds its active form (script, widget or JavaScript-library markup) instead of the fallback, so that under the policy it shows neither. Index 10 has a widget output with a text fallback, and index 62 a Plotly output that also carries a PNG. Counted instead of O1 or O3 for that output. |
| L1 | Page scrolls sideways | The document is wider than the viewport by more than 1 px. A scroll box inside the page is not a fault. |
| L2 | Content clipped | An output or display-maths block is wider than its box and its overflow is hidden or clipped, so part of it can neither be seen nor scrolled to. |
| L3 | Unstyled | A stylesheet or font request fails, or the page loads without the tool's stylesheet. |
| L4 | Markdown not converted | In a markdown run, the tool's markdown text holds more of a literal marker than the reference's: `#` to `######` followed by a space, a `**` pair, `](`, or a tag such as `<br`. Markers are counted anywhere in the text, since line breaks do not survive normalisation. |

Layout codes are checked at two viewport sizes: 1280 × 800 and 390 × 844.

A notebook is **clean** when it has no B, M, D, O1–O3 or L fault. O4 and O5 are counted
apart, for one reason: the design requires a render-time sanitiser whichever tool is
chosen, and that sanitiser removes active content and shows the static fallback in its
place. Their counts show how much the sanitiser must do, and its cost goes under W6. Raw
cells (three, in one notebook) are not judged.

**Checking the checker.** S2 tests the checker on fixed HTML fixtures with known
answers, written before any legacy notebook is built and committed with the checker
(section 2, rule 8). Each fixture pairs a tool page with a reference page, and the
fixtures use a selector set of their own. They include:
- a clean page; a page answering HTTP 404, one with an empty content area, and one
  missing a non-empty code cell (B2 each); a page whose stylesheet fails to load (L3);
- `$x$` and `$ x $` left raw in markdown where the reference typesets them (two M1), and
  maths left raw on both pages (no M1);
- the plain control's correct and broken maths as each tool and the reference render
  it, at the versions in use. Correct maths, hidden annotations included, gives nothing;
  each broken expression gives M2 where the reference shows no error for it, and
  nothing where it does;
- an image that fails to load (O2), the same image failing on the reference too (no
  O2), ANSI codes in an output (O2), and a U+FFFD the reference does not show (O2);
- an HTML output shown only as preformatted text (O3), and an output carrying both HTML
  and PNG shown as either one (no O3);
- streams merged into one block, and streams alternating between stdout and stderr
  (no O1);
- an error whose `evalue` is not in its traceback, shown as its traceback (no O1);
- an empty wrapper where a plain output's text should be (O1);
- a repr-only output shown, and the same output left out (no fault either way), also
  as the fallback of an `application/javascript` output;
- a chart drawn in place of a Plotly output's fallback text, with no script in the
  content area (no O1, no O4);
- a widget output whose block holds its script and not its text fallback (O4 and O5,
  not O1);
- maths missing, neither rendered nor raw, from two markdown cells with no code cell
  between them, on a page that does not wrap markdown cells (one M3);
- a tool page that drops an empty code cell between two markdown cells (no fault, and
  the cells around it still pair);
- a literal `** **` and a link whose target has spaces, literal on the reference too (no
  L4); a `**` pair literal on the tool's page but bold on the reference, and a heading
  marker left inside a paragraph (L4 each);
- a raw HTML `<div>` paragraph that the tool drops (D1), the same text with curled
  quotes (no D1), and an attachment and a data-URI image, one missing on the tool's
  page (one D2);
- a script inside an output (O4);
- a page wider than the viewport (L1), and a clipped block (L2);
- TeX inside an HTML output and in a stream, which must give no M1.

The checker must give the known answer on every fixture. On the settling site, its
selectors must find all the markdown text and every output block, on each tool's pages
and on the reference's.

Faults the checker reports on a tool's control pages are that tool's faults. They are
recorded with the results, and neither control notebook is changed to avoid them. A
checker error found later, for example in the owner's check of the verification sample
(section 6), gets a new fixture that reproduces it. The checker is then fixed and rerun
on both tools, and the change is recorded. Thresholds do not move.

## 4. Criteria

| ID | Criterion | Pass rule (proposals) |
|---|---|---|
| R | Faults in maths, outputs and layout | Every notebook gets a page (no B1), and at least 95% of the 110 distinct notebooks of corpus A (105 of 110) are clean. |
| T | Build time at 1,000 notebooks | Projected clean build time for 1,000 notebooks at most 10 minutes on the local machine, limited to four CPUs for both tools, and peak memory of the corpus B build at most 16 GB. |
| Z | Output size and file count at 1,000 | At most 100,000 files; no file over 100 MiB. Size feeds P. |
| P | Fit within GitHub Pages' 1 GB limit | Projected size of the 1,000-notebook site at most 10^9 bytes. |
| C | Works under a CSP set by meta tag | No violation from the tool's template or runtime, other than one triggered by a notebook's active content, and the functional checks pass, under the reference policy. |
| W | Work for the gallery, search and discussion panel | Likely total for W1–W4, committed before the legacy builds, at most 15 person-days, with no item depending on an upstream change. |

### R. Faults in maths, outputs and layout

- **Measured:** fault counts per code for each page of corpus A (section 3), with the
  reference policy of criterion C in place, as the site would ship. S2 also reports R
  without the policy, for information.
- **Duplicates:** corpus A holds two pairs of identical files, indices 10 and 78, and 12
  and 88. Each pair is judged once, under its lower index. Indices 78 and 88 are built,
  checked for B1, and included in T, Z, P and C, but are left out of the clean count, so
  R judges 110 notebooks.
- **Build failures:** a build that exits non-zero gives every notebook B1, so R fails.
  For information, S2 then also reports R for a build without the notebooks that stop
  it, named by index.
- **Reported:** clean count; count of notebooks with each code; the same by kernel
  language (of the 110: python 72, julia 26, matlab 10, r 2); O4 and O5 counts; logged
  errors and warnings per notebook; any notebook left out because its reference failed.

### T. Build time

- **Measured:** wall-clock time of a full build of each corpus, from notebooks to the
  folder that would be deployed, including the listing page and search index, and peak
  memory. The memory line applies to the highest peak of the three corpus B runs, as
  measured, not projected: 16 GB, the memory of a standard GitHub-hosted runner for a
  public repository when this was written. S2 records GitHub's figure on the day.
- **How:** install both tools and fetch or build the theme first; no installation or
  download is timed. Before each run, remove outputs and caches: Quarto's `_site`,
  `.quarto` and `_freeze`, and what MyST's build writes in `_build`. Deleting MyST's
  `_build` also removes a downloaded theme (`_build/templates`), so the site points at a
  theme folder outside `_build`, or the theme is restored before the clock starts. Time
  each build's elapsed time with `/usr/bin/time -v`. Its maximum resident set size
  covers one process, not the Node, Deno or Pandoc processes a build starts, so peak
  memory is taken for the whole process tree: the `memory.peak` of a cgroup v2 group the
  build runs in alone, or, where that is not available, the sum of resident set sizes
  over the build's processes, sampled every 100 ms. The same method is used for both
  tools and recorded. Run three times and report the median.
- **Where:** one local machine for both tools, not a public runner, because legacy
  builds must not appear in public workflow logs. Each build is limited to the same four
  CPUs (for example with `taskset -c 0-3`), as a standard GitHub-hosted runner for a
  public repository has, as GitHub documents it on the day. S2 records the CPU model,
  memory, operating system and the limit. T is judged against this local figure.
- **Projection:** the 1,000-notebook figure is the larger of the corpus B median and
  F + (A − F) × 1000/112. A is the corpus A median and F the median for a build of the
  two control notebooks alone, which holds the fixed cost: start-up, theme bundle,
  search runtime. Fixed costs are counted once, and the real corpus B figure is used
  whenever it is larger, so a tool that skips work on identical copies gains nothing.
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
  F + (A − F) × 1000/112, as for time under T. F is the same measure for a build of the
  two control notebooks alone. It holds what every site carries once, such as theme
  bundles, fonts and the search runtime, so shared assets are counted once. Corpus B's
  copies are identical, so a tool that stores images under a content hash keeps one file
  per image across all its copies; copying alone would understate its size and file
  count.
- **Why these lines:** 100 MiB is GitHub's limit for one file in a git repository, which
  applies if the site is ever deployed from a branch. The 100,000-file line (100 per
  notebook) is a pass rule proposed to keep deploying and checking out the built site
  manageable. This review knows of no GitHub limit on files in a Pages site, so the owner
  may prefer to drop it.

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
4. The pages tested are both control notebooks, the listing pages, a search (type the
   plain control's word and wait for results), and every page of corpus A. The plain
   control, the listing pages and the search are the *baseline pages*: no active content
   is on them.
5. Each violation is classified by the element or request behind it, using the
   violation's target element and source file:
   - *Notebook:* the element lies inside the notebook's content area (a markdown cell or
     an output), and the tool does not put it there on the plain control.
   - *Tool:* the element or request belongs to the tool's template or runtime: the page
     shell, or the tool's own scripts, styles and fonts and anything they load.
   - *Tool, triggered by content:* a tool violation that occurs only on pages with active
     content, such as a widget loader the tool adds when a notebook has widgets. Pages
     with active content are the active control and the 21 notebooks that the inventory
     shows carrying script, widget or JavaScript output.

   The policy carries no `'report-sample'`, so violation reports hold no notebook text.
6. Four functional checks compare each tool's site under the policy with the same
   site without it: the maths elements and maths errors on the plain control; links
   between pages; the notebooks reached through the listing of rule 2, followed through
   its own page controls; and the results of a search for the plain control's word. A
   check fails only where the policy breaks something that works without it; faults
   present without the policy belong to R or rule 2, not to C.

- **Pass:** no *tool* violation on any page tested, and every functional check passes,
  under the reference policy unchanged. A tool violation on a baseline
  page is always a *tool* violation, never one triggered by content.
- **Allowed, and costed under W7:** per-page hashes (`'sha256-...'`) in `script-src` for
  the tool's own inline scripts outside the notebook's content area, written into each
  page's tag by the post-build script (nothing inside the content area is hashed);
  and self-hosting, by configuration, an asset the tool would load from another origin.
  Hashes are not allowed in `style-src`: a hash or nonce there makes browsers ignore the
  `'unsafe-inline'` the reference policy relies on.
- **Not allowed:** `'unsafe-inline'` or `'unsafe-eval'` for scripts, `'unsafe-hashes'`,
  a nonce, or another origin in `script-src`, `style-src`, `font-src` or `connect-src`.
- **Notebook violations, and tool violations triggered by content,** are reported per
  page. They do not fail the tool. They show what the sanitiser must remove (W6). A
  fallback they leave unshown is O5. What a script would draw is never expected
  (section 3), so a blocked script causes no other fault.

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
| W6 | Render-time sanitising (design, section 7): removing active content (O4) and showing the static fallback in its place (O5). Also fixes for any fault codes under R that need theme or template work. |
| W7 | The CSP work found under C. |

For MyST, the listing generator of section 2, rule 2 is part of W1.

S2 estimates W1–W5 for both tools from each tool's documentation and its build of the
control notebooks only. It commits the estimates before it builds any legacy notebook
(section 2, rule 8), and does not revise them after. W6 and W7 depend on the results of
R and C, so they are estimated afterwards and marked as such, apart from W6 fixes the
controls already show (section 2, rule 2).

For each item and tool, S2 records four things:
- what is provided out of the box: provided, partly, or not provided;
- the evidence: a working demonstration in S2's build of the control notebooks, or the
  tool's documentation for the version used. A claim with neither counts as not
  provided;
- the mechanism: configuration, a template or theme component, a plugin or filter, or a
  separate build script;
- an estimate in person-days, as low, likely and high, naming the files or components
  that would change.

- **Pass:** likely total for W1–W4, as committed before the legacy builds, at most 15
  person-days, with no W1–W4 item depending
  on a change to a project QuantEcon does not maintain, such as upstream mystmd or
  Quarto. W5–W7 are reported and feed the recommendation, but do not decide W.
- Estimates are judgement, and the owner weighs them as such. Forwarding stubs for old
  addresses are left out: they are plain static files whichever tool is chosen.

## 5. From results to a recommendation

S2 tabulates pass or fail for each criterion and tool, with the measured values and the
margin to each line. Then:

- **One tool passes every criterion:** S2 recommends it, naming its weakest margins.
- **Both pass:** S2 compares the clean count (R), the likely work for W1–W5 as
  committed before the legacy builds, and the margins on T and P. It recommends the tool
  that is ahead on R and W1–W5 together, and reports W6–W7 beside them. If they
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
identical files. The sample is 4, 14, 32, 49, 50, 98, 103, 107, 108 and 111; each one's
reason is in [`inventory-summary.md`](inventory-summary.md).

## 7. Proposals for the owner

Each of these is a choice made here. The owner may change any of them before S2 begins,
by a commit to this file that states the reason.

1. R: at least 95% of corpus A's 110 distinct notebooks clean (105 of 110), with each
   pair of identical files judged once under its lower index, and every notebook built.
2. R: active content kept (O4) and fallbacks lost to it (O5) are counted apart from the
   clean count, and costed as sanitiser work (W6).
3. R: layout checked at 1280 × 800 and 390 × 844.
4. R: maths, markdown, errors and outputs judged against Jupyter's own rendering
   (nbconvert), so a pair Jupyter typesets and a tool leaves raw is a fault, and a
   marker Jupyter leaves literal is not.
5. R: an output whose only content to show is a one-line repr in angle brackets is not
   judged; showing it and leaving it out are both correct, for both tools. The
   alternative is the reference's behaviour, under which it must show: a tool that leaves
   such outputs out, as the manual theme does, would then have an O1 fault in each of
   the 13 notebooks that carry one.
6. T: at most 10 minutes for 1,000 notebooks, projected as for size, measured on one
   local machine limited to four CPUs for both tools; corpus B's peak memory at most
   16 GB.
7. Z: at most 100,000 files at 1,000 notebooks, and no file over 100 MiB.
8. P: 1 GB read as 10^9 bytes; the projection is the larger of the corpus B figure and
   the control-only build plus the legacy increment scaled to 1,000.
9. C: the reference policy, especially `style-src 'unsafe-inline'` (maths output and
   HTML tables commonly use inline styles) and `img-src https:` (images linked from
   other sites still load); per-page hashes are allowed for the tool's own inline
   scripts only.
10. W: at most 15 person-days of likely work for the gallery, topic and level pages,
    search and discussion panel (W1–W4).
