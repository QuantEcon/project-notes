# Renderer comparison: pass criteria

Written on 13 and 14 December 2026, before any notebook was rendered with either tool,
for step S2 of QuantEcon/project-notes#12. These criteria are the rules S2 follows.

- **Before S2 starts,** they change only by the owner's decision, in a commit to this
  file that states the reason.
- **S2 starts** with its first build of any kind, the settling site of section 2 included.
- **After S2 starts,** criteria, thresholds and rules do not change, and results are
  reported against them as committed. The only deviation allowed is the one in section
  2, rule 1, applied to both tools.

Frozen for S2 at this commit.

Thresholds are proposals for the owner (section 7). The result is advice for the owner's
decision in QuantEcon/project-notes#43. It is not a ruling.

## 1. What is compared

- **MyST:** `mystmd` with the thinnest theme that works (section 2, rule 2), starting
  from `QuantEcon/quantecon-theme.mystmd` at `ba1781f`, built with `myst build --html`.
  The manual theme already sanitises output HTML against JupyterLab's allowlist
  (`themes/manual/app/outputHtml.server.ts`).
- **Quarto:** a Quarto website project that renders the `.ipynb` files as they are, with
  its default notebook rendering and its built-in listing page of all notebooks.
- **Reference:** each notebook rendered with `jupyter nbconvert --to html` (its `lab`
  template), which draws stored outputs and never executes. It is not a candidate; it
  stands for what Jupyter shows (section 3).
- **Corpus A:** the 112 legacy notebooks of `QuantEcon/notebook-gallery` at `22e3922`, as
  counted in [`inventory-summary.md`](inventory-summary.md). All 112 parse.
- **Corpus B:** 1,000 notebooks made by copying corpus A (section 2, rule 6).

The corpus A and corpus B sites also carry the two control notebooks of section 2, so
that criterion C tests them on the same site. A build of the two controls alone gives
the fixed cost that T and Z subtract. Nothing is executed in any of the three renderings.

## 2. Ground rules for S2

1. **Fixed before results.** If a criterion cannot be measured as written, S2 records
   the deviation and why in the results, and takes the nearest measurement on both
   tools. Once S2 has started, this is the only deviation allowed.
2. **One configuration per tool, settled on control notebooks.** S2 writes two
   notebooks of its own. The *plain control* has no active content. It holds:
   - h1, h2 and h3 headings, each followed by a paragraph, and a word to search for;
   - maths: `$x$`, `$ x $`, `$$...$$`, a bare `\begin{align}` and `\begin{pmatrix}`, and
     a broken-maths cell with an undefined macro and an unbalanced brace;
   - stdout and stderr streams, one with ANSI colour codes and one over 25,000
     characters, past which mystmd stores output in a file of its own (as in index 47);
   - a `text/plain` result, an HTML table, a PNG, an SVG, a `text/latex` output, a
     one-line repr in angle brackets such as `<object at 0x7f00>`, an empty
     `text/plain`, and an error with an ANSI-coloured traceback.

   The *active control* adds five outputs: HTML with a `<script>` and an `onclick`
   attribute; `application/javascript` whose `text/plain` is a one-line repr; a widget
   with a `text/plain` fallback that is not a repr; a Plotly figure as Plotly's notebook
   renderer saves it (`application/vnd.plotly.v1+json` with a `text/html` loader); and a
   chart saved only as `text/html` that a `<script>` draws, like index 49's Bokeh plots.

   Each tool's configuration is settled before any legacy notebook is rendered, on a
   *settling site* of 114 notebooks, the two controls and 112 copies of them, as many as
   the corpus A site, so that a listing that splits into pages there does so here too.
   What is settled: the changes from defaults allowed below; and, for each tool and the
   reference, the checker's selectors for markdown, code input, outputs and maths, the
   renderer-added elements they leave out (section 3), the elements that show a maths
   error, and the wait before a page is read. S2 records these, the theme picked and
   why, and exact versions of the tools, nbconvert, Node, Chrome and the theme commit.

   *Allowed changes from defaults*, and only these: the minimum project configuration
   to build a site from the notebooks as they are; execution off (rule 3); the listing
   and search below; the tool's default maths engine served from the site; the policy
   tag, script hashes and self-hosting of criterion C; one downloadable `.ipynb` per
   notebook (criterion Z); for MyST, the theme and its listing generator; and runtime
   limits, such as Node's `--max-old-space-size`, the open-file limit, or their Deno and
   Quarto equivalents, set by the same rule for both tools and no higher than T's memory
   line (anything not set stays at its default). The *thinnest theme that works* is the
   stock theme in the workspace that builds the settling site with listing and search
   and needs the fewest of these changes, used unpatched. Any other change, such as a
   filter, a template patch, an HTML rewrite or a setting that changes how notebooks
   render, is estimated under W6 instead. Search is
   Quarto's built-in search, and for MyST the theme workspace's shared search
   (`packages/common`). The listing is Quarto's built-in listing page and, for MyST, the
   thinnest page that works, such as an index page generated before the build. Without
   the policy, the listing reaches every notebook and search finds the plain control.
3. **No execution.** MyST and nbconvert run without `--execute`; Quarto has
   `execute: enabled: false`. All three run with no Jupyter kernel installed. S2 records
   the commands.
4. **Index numbers only.** Inputs are copied under index names (`001.ipynb` to
   `112.ipynb`) using the private index map, never committed; results are keyed by
   index. No page, screenshot or page text rendered from a legacy notebook enters the
   repository, since they carry author names; the sites reach the owner outside it.
5. **No legacy text to a model.** Until the owner decides whether notebook text may be
   sent to a model provider (design, section 5.3), no legacy notebook, rendered page,
   screenshot or build log is passed to a model. Logs are parsed by script, the checker
   records only counts and fault codes, and no committed result quotes notebook text.
6. **Corpus B.** Copy *k*, for *k* from 1 to 1,000, is a byte-for-byte copy of legacy
   notebook ((*k* − 1) mod 112) + 1, saved as `c0001.ipynb` to `c1000.ipynb`.
7. **Same checker.** One checker script, driving headless Chrome, runs on both tools'
   pages and the reference's. Only what rule 2 settles per renderer differs.
8. **Commit order.** Before it builds any legacy notebook, S2 commits to this folder the
   controls; each tool's configuration, runtime limits included, and the reference's
   command; the selectors, maths-error elements and waits settled under rule 2; the
   checker, with its fixtures and known answers (section 3); the machine T is measured
   on; and the W1–W5 estimates, with W6 estimates for fixes the controls show. Results
   follow in later commits.

## 3. Fault taxonomy

The checker gives each legacy page in corpus A a count for each fault code below. The
counts are evidence for the owner; apart from B1, they have no pass line (section 4).

**Text compared.** *Markdown text* is the rendered text of the markdown cells only, with
no code, outputs or rendered maths (maths elements are left out with their hidden
annotations and assistive MathML); where a page does not wrap each markdown cell, as
Quarto does not, it is the content area's text outside code cells and their outputs. A
*markdown run* is the markdown between two code cells, or between a code cell and an end
of the page. *Input text* is the rendered text of a code cell's source, and *output
text* that of its outputs. Text is compared after removing ANSI codes, applying
carriage-return overwrites and normalising whitespace, on both sides, once the maths
engine has finished and outputs fetched after load are in place.

**Renderer-added text.** Text and controls that a renderer adds of its own are left out
of markdown, input and output text on every page, the reference's included, through the
selectors settled in section 2, rule 2: heading permalinks (such as the manual theme's
`#` after each h2 and h3, hidden only by `opacity: 0`, and nbconvert's `¶`), prompts
(such as nbconvert's `In [1]:` and `Out[1]:`), copy buttons, line numbers and
title-block metadata. A heading the tool moves into a title block is still markdown.

**The Jupyter reference.** Where a rule compares a page with what Jupyter shows, it uses
the reference page of the same notebook, read by the same checker, offline, under a
policy that lets only its locally served maths engine run. A fault is counted only where
the reference shows something the tool's page does not, or where the tool's page shows
as raw text what the reference renders, except for outputs the design removes (below).
Code cells on the two pages are paired in order, after setting aside any with empty
source and no outputs, which a tool may drop, and markdown runs are bounded by the
paired cells. If a notebook's reference page fails and S2 cannot fix it, the notebook is
listed, and only faults that need no reference are counted for it. The inventory's
maths columns estimate, by JupyterLab's rule, what Jupyter typesets; nbconvert finds
maths with its own parser, so S2 judges against the reference page and reports where
the two differ.

**Expected outputs.** What the tool's page must show of each output is what the
reference shows of it, except for the first two rows below, which come first, in order.
A wrapper element alone never counts as showing anything.

| Output | What the tool's page must show |
|---|---|
| *Repr only:* the only content to show, or only static fallback, is a one-line `text/plain` in angle brackets (49 outputs in 13 notebooks, 14 of them `application/javascript` in indices 7, 14 and 57) | Not judged. The reference shows the repr, except where it ranks `application/javascript` above it, as for those 14; the manual theme leaves such outputs out by design (`isBareRepr` in `themes/manual/app/outputs.ts`). Both are correct. |
| *Removed by the design:* `application/javascript`, a widget view, a JavaScript-library type such as Plotly, Bokeh or Vega, or markup with a `<script>` or `on...=` attribute | Its *static fallback*, whatever the reference shows: what is left of its other types in the output's data once scripts and handlers are removed. An image, `text/latex` or markup with visible content makes it rich; a non-empty `text/plain` alone makes it plain. Nothing if there is none, as for index 49's script-drawn charts. A chart the site draws with its own code from the output's data also counts. This overrides the reference, and the "empty" row below, because nbconvert ranks a widget view and `application/javascript` above `text/html`, above images, above `text/plain`, so for some outputs (in indices 10, 13 and 62, and 78, a copy of 10) the reference shows the active form, which the policy leaves blank. |
| Stream or error | The reference's text for it, in its cell's output text: for an error, the traceback, or `ename: evalue` where there is none. Streams are checked by text, not by counting blocks, because a tool may merge adjacent streams (2,173 switches between stdout and stderr, in 16 notebooks). |
| *Rich:* the reference shows an image, typeset maths, or markup beyond preformatted text | A block of its own in its cell's output area, showing an element of one of the output's rich types (an image for PNG, JPEG, GIF or SVG; maths for `text/latex`; markup for `text/markdown` or `text/html`) or the text of its `text/plain`. Blocks are matched to outputs in order; a block with no visible element and no text matches nothing. |
| *Plain:* the reference shows preformatted text only | Its text, in its cell's output text. |
| Empty on the reference, such as an empty `text/plain` (6 outputs, all in index 87) | Nothing. |

Raw cells (three, all in index 8) are not judged, and a markdown run that holds one is
left out of the M, D1, D2 and L4 checks on both tools, whatever each tool does with it.

| Code | Fault | Detected by |
|---|---|---|
| B1 | No page | The deployable folder has no page for the notebook, or the build exits non-zero, which gives every notebook B1. |
| B2 | Broken page | HTTP error; empty content area; code cells that do not pair with the reference's; or an uncaught error from the site's own JavaScript on load that also occurs without the policy (one that only the policy causes belongs to C). |
| M1 | Raw TeX | In a markdown run, the tool's markdown text holds more raw TeX than the reference's: `$$`, `\(`, `\[`, `\begin{`, or a `$...$` pair by JupyterLab's rule. Instances are the excess, one per delimiter pair (`$$...$$` counts once) or unpaired opener; M3 adds them. |
| M2 | Maths error | An element showing a maths error on the tool's page (settled per renderer, such as KaTeX's `.katex-error` or MathJax's `mjx-merror`), beyond any error the reference shows in the same markdown run. Such elements count as maths, not markdown text. |
| M3 | Maths missing | In a markdown run, the tool's rendered maths elements plus M1 instances are fewer than the reference's rendered maths elements. One M3 per run that falls short. |
| D1 | Markdown text dropped | In a markdown run, a word of the reference's markdown text is missing from the tool's, comparing the two as multisets of words after folding typographic quotes, dashes and ellipses to ASCII. Words holding `$`, `\`, `^`, `_`, `{` or `}` are left to M1–M3. One D1 per run with a missing word. |
| D2 | Markdown image dropped | In a markdown run, the tool's page has fewer images than the reference's, not counting remote ones; this covers attachments, data URIs and local files. One D2 per missing image. |
| D3 | Code dropped | A paired code cell's input text on the tool's page does not contain the reference's input text for that cell. One D3 per cell. |
| O1 | Output missing | An output's expected text is not in its cell's output text, or a rich output matches no block. |
| O2 | Output broken | An image in an output or a markdown cell that does not load (failed request, or zero natural width) where the reference's loads; a literal `<table`, `<div`, `<img` or `<svg` in the output text of an output the reference shows as markup; ANSI escape codes in output text; a U+FFFD the reference does not show. Remote images in markdown (28 in 8 notebooks) are not judged, so that no count depends on the network. |
| O3 | Output downgraded | A rich output's block shows only preformatted text, and no element of any of its rich types. An element of any one of them is enough. |
| O4 | Active content kept | A `<script>`, `on...=` attribute, `javascript:` URL or `<iframe>` inside the notebook's content area (its markdown and outputs) in the live page's DOM after load, or a JavaScript or widget output wired to run. Not counted: data the page loads but does not draw, such as MyST's page JSON; a chart the site draws from an output's data with its own code; anything the tool puts in the plain control's content area. Repr-only outputs are not exempt: O4 applies to the 14 repr-only `application/javascript` outputs in indices 7, 14 and 57. |
| O5 | Fallback blocked | An output the design removes, with a static fallback, whose block holds its active form (script, widget or JavaScript-library markup) instead of the fallback, so that under the policy it shows neither. Counted from the notebooks' JSON, 12 distinct notebooks have outputs the design removes with a fallback that is not a repr: 8, 10, 13, 38, 50, 62, 65, 86, 91, 98, 105 and 110. Counted instead of O1 or O3. A block holding the library's markup with its scripts removed, showing nothing, counts as O5 where the data has such a fallback; where it has none, nothing is expected and there is no fault. O4 and O5 measure the work of the render-time sanitiser the design requires whichever tool is chosen, costed under W6. |
| L1 | Page scrolls sideways | The document is wider than the viewport by more than 1 px, at 1280 × 800 or 390 × 844, the two sizes all layout codes use. A scroll box inside the page is not a fault. |
| L2 | Content clipped | An output or display-maths block is wider than its box and its overflow is hidden or clipped, so part of it can neither be seen nor scrolled to. |
| L3 | Unstyled | A stylesheet or font request fails, or the page loads without the tool's stylesheet. |
| L4 | Markdown not converted | In a markdown run, the tool's markdown text holds more of a literal marker than the reference's, counted anywhere in the text: `#` to `######` followed by a space, a `**` pair, `](`, or a tag such as `<br`. |

**Checking the checker.** Before any legacy notebook is built, S2 tests the checker on
HTML fixtures with known answers and commits them with it (section 2, rule 8). Each
fixture pairs a tool page with a reference page, with a selector set of its own. A clean
page gives nothing; for each fault code, and each condition its row lists, at least one
fixture gives it; and these cases give the answers shown:

| Codes | Fixtures, with their known answers |
|---|---|
| Added text | h1, h2 and h3 headings, each followed by a paragraph, with the manual theme's `#` permalinks on the tool's page and nbconvert's `¶` anchors and `In`/`Out` prompts on the reference's; the same with anchors on one side only (no L4, D1, D3 or O1). |
| B2 | An uncaught error in a tool script that occurs only under the policy (no B2). |
| M | `$x$` and `$ x $` raw in markdown where the reference typesets them (two M1); maths raw on both pages, and TeX in an HTML output and a stream (no M1); the plain control's correct and broken maths as each tool and the reference render it, at the versions in use (nothing for correct maths, hidden annotations included; M2 for each broken expression the reference shows no error for); maths missing from two markdown cells with no code cell between them, on a page that does not wrap markdown cells (one M3). |
| D | A paragraph with curled quotes on one page and straight ones on the other (no D1); an attachment and a data-URI image, one missing (one D2); source split into highlighted spans (no D3); an empty code cell dropped between two markdown cells (nothing, and the cells around it still pair). |
| L4 | A literal `** **` and a link target with spaces, literal on the reference too (no L4); a heading marker inside a paragraph (L4). |
| O | An image failing on both pages (no O2); a U+FFFD the reference does not show (O2); an output with HTML and PNG shown as either (no O3); streams merged, streams alternating, and an error whose `evalue` is not in its traceback shown as its traceback (no O1 each); an empty wrapper where a plain output's text should be (O1); a repr-only output shown, and left out, also as an `application/javascript` output's fallback (nothing); a chart drawn from a Plotly output's data in place of its fallback, with no script in the content area (no O1, no O4); a widget output whose block holds its script and not its text fallback (O4 and O5, not O1); a widget output with a text fallback that the reference shows blank and the tool leaves out (O1); a Plotly output with a PNG whose block holds its library markup with scripts removed, showing nothing (O5, not O1), and the same without the PNG or any other fallback (nothing). |

The checker must give the known answer on every fixture. On the settling site, its
selectors must find all the markdown text, code input and output blocks, and leave out
every renderer-added element, on each tool's pages and the reference's. Once they are
settled, faults on a tool's control pages are that tool's faults, recorded with the
results; neither control notebook is changed to avoid them. If the checker is later
found not to measure a rule as written, for example in the owner's look at the sample
(section 6), a fixture that reproduces the error is added, and the checker is fixed,
rerun on every page of both tools and the reference, and the fix recorded with the
results, with each code's counts for both tools before and after it. That corrects a
measurement; no rule or threshold changes.

## 4. Criteria

| ID | Criterion | Pass rule (proposals) |
|---|---|---|
| R | Faults in maths, outputs and layout | Every notebook gets a page (no B1). Fault counts are reported, with no pass line. |
| T | Build time at 1,000 notebooks | Projected clean build time for 1,000 notebooks at most 10 minutes on the local machine, limited to four CPUs for both tools, and peak memory of the corpus B build at most 16 GB. |
| Z | Output size and file count at 1,000 | At most 100,000 files; no file over 100 MiB. Size feeds P. |
| P | Fit within GitHub Pages' 1 GB limit | Projected size of the 1,000-notebook site at most 10^9 bytes. |
| C | Works under a CSP set by meta tag | No violation from the tool's template or runtime, other than one triggered by a notebook's active content, and the functional checks pass, under the reference policy. |
| W | Work for the gallery, search and discussion panel | An estimate. Proposed line: likely total for W1–W4, committed before the legacy builds, at most 15 person-days, with no item depending on an upstream change. |

R's page for every notebook, T, Z, P and C are the *hard lines*. Section 5 sets out how
they, the fault counts and W's estimate become a recommendation.

### R. Faults in maths, outputs and layout

- **Hard line:** the deployable folder has a page for every notebook, and the build
  exits zero. If a build fails, S2 also reports the fault counts for a build without
  the notebooks that stop it, named by index.
- **Reported:** for each tool and each fault code, the number of notebooks affected and
  the number of instances, with per-notebook counts in the results; the same by kernel
  language (of the 110 distinct notebooks: python 72, julia 26, matlab 10, r 2); errors
  and warnings in each build log, counted per notebook by script; and any notebook whose
  reference failed. Counts are taken under the reference policy, as the site would ship.
  Indices 78 and 88 are identical to 10 and 12: they are built, checked for B1 and
  included in T, Z, P and C, but each pair's faults are counted once, under 10 and 12.

### T. Build time

- **Measured:** wall-clock time and peak memory of a full build of each corpus, from
  notebooks to the folder that would be deployed, listing page and search index
  included; the median of three runs. The memory line applies to the highest peak of
  the three corpus B runs, as measured: 16 GB, the memory of a standard GitHub-hosted
  runner for a public repository when this was written. Ten minutes is where design
  section 7 first considers an incremental cache.
- **How:** on one local machine, not a public runner, so that legacy builds stay out of
  public workflow logs, with each build limited to the same four CPUs (for example with
  `taskset -c 0-3`), as a standard GitHub-hosted runner for a public repository has.
  Nothing installed or downloaded is timed. Before each run, remove Quarto's `_site`,
  `.quarto` and `_freeze`, and what MyST's build writes in `_build`, keeping the theme
  (`_build/templates`). Time with `/usr/bin/time -v`; take peak memory over the whole
  process tree, Node, Deno and Pandoc included, as a cgroup v2 `memory.peak`, or else
  as summed resident set sizes sampled every 100 ms. S2 records the machine, the
  method, and GitHub's runner figures on the day.
- **Failed builds:** if any timed run of the corpus A, corpus B or controls-only build
  does not exit zero with a page for every notebook, that tool fails T, Z and P. S2
  reports the cause and reruns nothing with changed settings.
- **Projection:** the larger of the corpus B median and F + (A − F) × 1000/112, where A
  is the corpus A median and F the median for the two controls alone, which holds the
  fixed cost (start-up, theme bundle, search runtime). Using corpus B whenever it is
  larger means a tool that skips work on identical copies gains nothing.

### Z. Output size and file count

- **Measured:** after the timed build, the total size, the number of regular files and
  the largest file in the deployable folder, uncompressed, for corpus A and corpus B.
  Both sites carry one downloadable `.ipynb` per notebook (design, section 6.4), a
  listing page and a search index; size is reported with and without the copies.
- **Projection:** as under T, with F the same measure for the two controls alone, so
  that shared assets count once. A tool that stores images under a content hash keeps
  one file per image across corpus B's identical copies; the scaled corpus A figure
  stops that from understating its size and file count. The 100 MiB line applies to the
  largest file measured in corpus B, not projected. A failed build fails Z (see T).
- **Why these lines:** 100 MiB is GitHub's limit for one file in a git repository, if
  the site is ever deployed from a branch. The 100,000-file line (100 per notebook)
  keeps the site manageable; no GitHub limit on files in a Pages site is known here.

### P. GitHub Pages' 1 GB limit

- **Measured:** the projected size from Z, with the `.ipynb` copies, against 10^9 bytes,
  the stricter reading of 1 GB. S2 rereads GitHub's page on Pages limits on the day and
  records its wording and date. Corpus B's `.ipynb` copies come to 0.554 GB, leaving
  about 0.45 GB for everything else the tool writes. A failed build fails P (see T).
- **Reported:** each site's size by kind of file; the notebook count at which it reaches
  1 GB; if neither fits, whether serving downloads from the content repository helps.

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

1. A post-build script inserts the tag as the first child of `<head>` in every HTML
   page (a meta policy covers only what follows it), unless the tool places it there.
   The site is served over local HTTP with no policy header.
2. Both controls, the listing pages, a search for the plain control's word, and every
   page of corpus A are loaded in headless Chrome, with a `securitypolicyviolation`
   listener installed before any page script runs; console reports of violations are
   collected too. The plain control, the listing pages and the search are the *baseline
   pages*. Violations are counted per page, by directive and by the category of the
   blocked source (inline, eval, data, the site's own origin, another origin), never by
   URL, since a URL from an output is notebook text. The policy carries no
   `'report-sample'`.
3. Each violation is classified by its target element and source file. *Notebook:* the
   element lies inside the notebook's content area, and the tool does not put it there
   on the plain control. *Tool:* it belongs to the tool's template or runtime, or to
   anything they load. *Tool, triggered by content:* a tool violation that occurs only
   on pages with active content (the active control and the 21 notebooks the inventory
   shows carrying script, widget or JavaScript output), such as a widget loader. A
   violation on a baseline page is never of this last kind.
4. Four functional checks compare each tool's site under the policy with the same site
   without it: the plain control's maths elements and maths errors; links between pages;
   the notebooks reached through the listing and its own page controls; and the search
   results. A check fails only where the policy breaks something that works without it.

- **Pass:** no *tool* violation on any page tested, and every functional check passes,
  under the reference policy unchanged.
- **Allowed, and costed under W7:** per-page hashes (`'sha256-...'`) in `script-src` for
  the tool's own inline scripts outside the content area, written into each page's tag
  by the post-build script; and self-hosting, by configuration, an asset the tool would
  load from another origin. No hashes in `style-src`: a hash or nonce there makes
  browsers ignore the `'unsafe-inline'` the reference policy relies on.
- **Not allowed:** `'unsafe-inline'` or `'unsafe-eval'` for scripts, `'unsafe-hashes'`,
  a nonce, or another origin in `script-src`, `style-src`, `font-src` or `connect-src`.
- **Notebook violations, and tool violations triggered by content,** are reported per
  page and do not fail the tool; they show what the sanitiser must remove (W6). What a
  notebook's script would draw is never expected (section 3), so such a blocked script,
  and any uncaught error that follows from it, causes no B2, O1 or O3 fault (C wins over
  B2); O4 and O5 still count it.

### W. Work for the gallery, search and discussion panel

The parts of the first release's site that the tool does not draw by itself (design,
sections 6.1 to 6.3):

| Item | What is needed |
|---|---|
| W1 | Gallery: a card per notebook (title, summary, level, topics, language, date), read from `gallery.json` or the tool's own metadata. Sort by newest, recently discussed and editor's picks; filter by topic, language and level. For MyST, the listing generator of section 2, rule 2. |
| W2 | Topic and level pages, an RSS feed of new notebooks, a sitemap. |
| W3 | Search: full-text search across notebooks, working under the reference policy. |
| W4 | Discussion panel: on each notebook page, the thread's comments from a JSON file written at build time, and a "Reply on GitHub" button. |
| W5 | Notebook header: title, authors, level, topics, licence, dates, download and Colab buttons, from `meta.yml`. |
| W6 | Render-time sanitising (design, section 7): removing active content (O4) and showing the static fallback in its place (O5). Also fixes for fault codes under R that need theme or template work. |
| W7 | The CSP work found under C. |

S2 estimates W1–W5 from each tool's documentation and its build of the controls only,
commits them before it builds any legacy notebook (section 2, rule 8), and does not
revise them. W6 and W7 are estimated after R and C, apart from W6 fixes the controls
already show. For each item and tool, S2 records whether it is provided out of the box,
partly or not, with evidence (a demonstration in the control build, or the tool's
documentation; a claim with neither counts as not provided), the mechanism, and low,
likely and high estimates in person-days naming the files that would change.

- **Proposed line:** likely total for W1–W4, as committed before the legacy builds, at
  most 15 person-days, with no W1–W4 item depending on a change to a project QuantEcon
  does not maintain, such as upstream mystmd or Quarto. W5–W7 are reported beside it.
  Estimates are judgement, and the owner weighs them as such. Forwarding stubs for old
  addresses are plain static files whichever tool is chosen, and are left out.

## 5. From results to a recommendation

S2 tabulates, for each tool, each hard line as met or not, with its value and margin;
the fault counts by code; and the W estimates against W's proposed line. It then names
one provisional pick, with its reasons: a tool, a tool with listed fixes, or the custom
renderer below.

- **Only one tool meets every hard line:** S2 picks it, naming its weakest margins.
- **Both do:** S2 weighs the fault counts code by code, the likely work for W1–W5 and
  the margins on T and P, without adding the codes into one score, and picks the tool
  ahead on these together. Where they split, it still picks, and says how close the
  call is and what would reverse it.
- **Neither does:** S2 lists each tool's missed lines, says whether each is fixable by
  work (with an estimate) or inherent to the tool, and picks a tool with the fixes it
  needs, or the custom renderer, whichever it judges cheaper and surer.

S2 also reports W6–W7 and factors this comparison does not measure, such as QuantEcon
already maintaining the MyST theme workspace (design, section 6.1) and the skills of
whoever will maintain the site. If neither tool meets every hard line, or the picked
tool's likely W1–W4 is over W's proposed line (the theme work proving too costly, in
design section 6.1's words), S2 sets out what a small custom renderer would need, each
part estimated as W is: HTML for the inventory's output and MIME types; maths for the
constructs it counts; the sanitiser; the page shell, notebook header, card and
discussion panel; gallery pages from `gallery.json`; search; and pages that meet the
reference policy by construction. If the owner's look rejects both tools on rendering
quality and S2 has not set this out, it is written then, in a new file in this folder.

The pick is provisional until the owner's look at the verification sample (section 6),
which decides rendering quality and can overturn it on that ground. Nothing in S2 is a
ruling: the owner decides in QuantEcon/project-notes#43, by their own comment.

## 6. Verification sample

The owner opens the same ten notebooks on each tool's site. They are chosen by a rule
fixed now and computed by `inventory.py`:
1. the three largest notebooks by file size;
2. then, in a fixed pseudo-random order (SHA-256 of `12:<index>`, where 12 is the task's
   issue number), the first notebook of each kernel language other than Python;
3. then the first notebook carrying script, widget or JavaScript output;
4. then further notebooks until there are ten.

The draws in steps 2 to 4 skip notebooks with no stored outputs and later copies of
identical files. The sample is 4, 14, 32, 49, 50, 98, 103, 107, 108 and 111; each one's
reason is in [`inventory-summary.md`](inventory-summary.md).

**The owner's look.** After S2, the owner opens each sample notebook on both tools'
sites beside its nbconvert reference page, at 1280 × 800 and 390 × 844, and checks:
- **Maths:** typeset wherever the reference typesets it, complete and legible, with no
  raw TeX or error the reference lacks; a wide equation scrolls rather than being cut.
- **Outputs:** images present and sharp; tables drawn as tables; text and errors
  complete, with no escape codes or stray characters; active content (scripts, widgets,
  Plotly or Bokeh charts) shown by its static fallback or drawn safely by the site,
  never as code or as an empty box.
- **Layout, at both widths:** no sideways scrolling of the page; text, code and outputs
  readable; the listing, search and links between pages working.
- **Against the reference:** nothing missing or garbled (text, headings, lists, links,
  images, code, outputs), and nothing added, such as raw markup.

The owner notes, for each notebook and tool, what is wrong, if anything, naming cells by
number and quoting no notebook text (section 2, rule 4). A finding the checker missed
may be a checker error (section 3).

## 7. Proposals for the owner

Each of these is a choice made here. Before S2 starts, the owner may change any of them
by a commit to this file that states the reason; after that, none changes (see the head
of this file).

| No. | For | Choice |
|---|---|---|
| 1 | R | Fault counts per code and tool, with no pass line. The one hard line is a page for every notebook. |
| 2 | R | Rendering quality is decided by the owner's look at the sample, with the checklist of section 6. |
| 3 | R | Identical files are counted once, under the lower index; O4 and O5 are reported as sanitiser work (W6); layout is checked at 1280 × 800 and 390 × 844. |
| 4 | R | Pages are judged against nbconvert: a pair Jupyter typesets and a tool leaves raw is a fault; a marker Jupyter leaves literal is not. Outputs the design removes are judged by the static fallback in their data instead. |
| 5 | R | Repr-only outputs are not judged. Under the alternative, the reference's behaviour, the manual theme would have O1 in each of the 13 notebooks that carry one. |
| 6 | R | Code input is checked (D3); raw cells, and the markdown runs that hold them, are not judged. |
| 7 | R, C | An uncaught error that only the policy causes counts under C, not as B2. |
| 8 | T, Z, P, W | The lines in section 4's table: 10 minutes and 16 GB on four local CPUs; 100,000 files and 100 MiB a file; 1 GB read as 10^9 bytes, projected as the larger of corpus B and scaled corpus A; 15 person-days for W1–W4, weighed as an estimate. |
| 9 | C | The reference policy, notably `style-src 'unsafe-inline'` (maths and HTML tables use inline styles) and `img-src https:` (linked images still load); hashes only for the tool's own inline scripts. |
