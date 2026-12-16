# Renderer comparison, 13 December 2026

Dated evidence for the choice of renderer (design, section 6.1). This folder holds step
S1 of QuantEcon/project-notes#12: the pass criteria for comparing MyST with a thin theme
and Quarto, and a static inventory of the legacy notebooks. The owner's decision is
QuantEcon/project-notes#43.

The criteria and the inventory were committed before any notebook was rendered with
either tool. The criteria are the rules S2 follows. Before S2 starts, they change only by
the owner's decision, in a commit to `criteria.md` that states the reason. S2 starts with
its first build of any kind, the settling site included. After that, criteria,
thresholds and rules do not change, and results are reported against them as committed;
the only deviation allowed is for a criterion that cannot be measured as written, applied
to both tools (`criteria.md`, section 2, rule 1). S2's results go in this folder too, in
new files, as `criteria.md` section 2 sets out. This folder is a dated research record,
not a status log.

## Files

| File | Contents |
|---|---|
| [`criteria.md`](criteria.md) | The pass criteria, the fault taxonomy, the method S2 follows, how results become a provisional recommendation, the owner's checklist for the verification sample, and the thresholds proposed for the owner. |
| [`inventory.py`](inventory.py) | The script that reads each notebook as JSON and writes the two files below. Python standard library only. |
| [`inventory.csv`](inventory.csv) | One row per notebook, keyed by index number. Columns are defined below. |
| [`inventory-summary.md`](inventory-summary.md) | Aggregates, the three largest notebooks, duplicates and the verification sample. Generated; do not edit by hand. |
| [`s2/`](s2/) | Step S2: the two control notebooks, each tool's configuration, the build and checker scripts with the checker's fixtures, and what was settled before any legacy notebook was built ([`s2/settled.md`](s2/settled.md)). |
| [`s2/results.md`](s2/results.md) | S2's results against each criterion and the provisional recommendation for QuantEcon/project-notes#43, with the generated tables ([`s2/results-tables.md`](s2/results-tables.md)), one row per legacy notebook ([`s2/results.csv`](s2/results.csv)) and the script that writes both ([`s2/results.py`](s2/results.py)). |

## Sources

- `QuantEcon/notebook-gallery` at `22e3922ebe475f39a99a1df9bb953f42722eeaa1`
  (2025-09-23): the 112 `.ipynb` files in `ipynb/`. The design's "about 106" is
  superseded by this count.
- `QuantEcon/quantecon-theme.mystmd` at `ba1781fbfc8866f24bd5061abf1c63aefe97fe8a`:
  read for the MyST method in `criteria.md`; not built.

## Reproducing the inventory

```
git -C path/to/notebook-gallery checkout 22e3922ebe475f39a99a1df9bb953f42722eeaa1
python3 -I research/2026-12-13-renderer-comparison/inventory.py \
    path/to/notebook-gallery research/2026-12-13-renderer-comparison \
    --map /a/path/outside/this/repository/notebook-index-map.csv
```

The script needs Python 3.8 or later; it was run with Python 3.13. With the map present,
two runs gave byte-identical files. The script prints nothing about a notebook but its
index: an unreadable or unparsable notebook is reported by index, and an unexpected
error only by its type and the line in the script, never with a traceback.

**Indices and the private map.** Each notebook's index, from 1 to 112, comes from a
random permutation made with Python's `secrets` module. The permutation is stored only in
the private map from index to path. If the file named by `--map` exists, the script
reads it and reproduces the committed files exactly. If it does not, the script makes a
new permutation and writes it there, so anyone without the map gets the same counts under
different indices. Legacy filenames are `author-title.ipynb`, so the map never enters a
repository. The script refuses a map path inside the output folder, the gallery
checkout, or any git repository. The map belongs to whoever ran S1; S2 needs it to name
its inputs by index.

**What this protects, and what it does not.** The random indices and rounded sizes only
stop a reader from matching rows to files by eye or by sort order. Before, consecutive
indices followed sorted filenames, and so grouped each author's notebooks. They do not
stop matching by computation. Anyone can run `inventory.py` on the public gallery without
the map and join its rows to these on the counts. A reviewer who did so matched 106 of
the 112 rows to exactly one file, all correctly; only the two duplicate pairs and one
other pair stayed ambiguous. The code and markdown cell counts alone single out 100
rows. Anyone can therefore match most rows, and S2's results by index, to filenames and
so to authors. The largest notebooks can also be picked out by size, as the task's own
check ("open the three largest") requires. The scheme keeps names out of this
repository's text; it does not make the notebooks anonymous. Keeping the per-notebook
rows private and committing only aggregates is the alternative, and the owner's to
choose.

**What it reads.** Each file is parsed as JSON. From notebook metadata it reads only
`kernelspec`, `language_info` and whether `widgets` is present, so author and title
fields are never touched. No code is executed, imported or evaluated. Python imports
are found with `ast.parse`, which builds a syntax tree without running anything. If a
cell does not parse, the script first blanks IPython magics, shell escapes and help
lines, and failing that uses a regular expression. Julia `using` and `import` lines and
R `library()` and `require()` calls are found by regular expression. MATLAB notebooks get
no module names.

**Module names withheld.** Some notebooks import a helper module named after the
notebook itself. A module name is therefore withheld when at most three notebooks import
it and it repeats a word of an importing notebook's filename. Seven names were withheld,
from ten notebooks.

## Columns of `inventory.csv`

| Column | Meaning |
|---|---|
| `index` | Index number (see above). |
| `parse_status` | `ok`; `unreadable` (the file could not be read); `invalid-json`; `not-a-notebook`; `unsupported-nbformat` (anything but nbformat 4); or `error` (the script failed on it, reported by index only). |
| `nbformat` | Format version, major.minor. |
| `language`, `language_version` | Kernel language from `language_info.name`, else `kernelspec.language`, lower case (`python3` is read as `python`); version as major.minor. |
| `file_bytes_2sf` | File size in bytes, to two significant figures. |
| `cells_code`, `cells_markdown`, `cells_raw`, `cells_other` | Cells by type. |
| `cells_with_tags` | Cells with a non-empty `tags` list in their metadata. |
| `out_stream`, `out_execute_result`, `out_display_data`, `out_error`, `out_other` | Outputs by output type. |
| `output_bytes_2sf` | Size of all outputs, serialised as compact JSON, to two significant figures. |
| `text/plain` ... `application/vnd.vegalite.v3+json` | For each MIME type, the number of `execute_result` and `display_data` outputs carrying it. Eighteen types always have a column; any other type found gets one too. |
| `out_repr_only` | `execute_result` and `display_data` outputs with no HTML, image, LaTeX or markdown whose `text/plain` is one line in angle brackets, an object's default repr (the manual theme's `isBareRepr` test). |
| `out_plain_empty` | The same outputs, but with an empty `text/plain`. |
| `out_stream_ansi` | Stream outputs that contain ANSI escape codes. |
| `out_stream_long` | Stream outputs over 25,000 characters, the length past which mystmd stores output content in a file of its own. |
| `out_stream_switches` | Stream outputs that directly follow a stream of the other name (stdout after stderr, or the reverse) in the same cell. |
| `mime_malformed` | Output data keys that are not a MIME type. |
| `widget_state` | 1 if the notebook's metadata has a `widgets` entry. |
| `out_script`, `out_on_attr`, `out_iframe` | In `text/html`, `image/svg+xml` and `text/markdown` outputs: `<script` elements, `on...=` event-handler attributes inside tags, and `<iframe` elements. |
| `md_script`, `md_on_attr`, `md_iframe` | The same, in markdown cells outside code blocks and code spans. |
| `md_images_remote` | Images in markdown cells, outside code, loaded from another site: `![...](http...)` or `<img src="http...">`, protocol-relative included. |
| `md_math_inline_jupyter`, `md_math_display_jupyter` | Inline and display maths by JupyterLab's rule: a port of its `removeMath`, which takes `$...$` with or without spaces inside, `$$...$$`, `\\(...\\)`, `\\[...\\]` and any `\begin{...}` environment, within one paragraph. They estimate what Jupyter typesets; the reference, nbconvert, finds maths with its own parser, so S2 judges against its page (`criteria.md`, section 3). |
| `md_math_inline_pandoc` | Inline maths outside code by Pandoc's default rule, which takes only dollars: no space inside either dollar, no digit after the closing one. `\(...\)` is not counted, as Pandoc takes it only with an extension that is off by default for markdown and ipynb input. |
| `md_math_display_pandoc` | Display maths outside code: `$$...$$`, and any `\begin{...}...\end{...}` environment outside dollars, such as a bare `pmatrix` or `cases`, which Pandoc reads as raw TeX. `\[...\]` is not counted, for the same reason as `\(...\)`. |
| `md_tex_begin_unmatched` | A `\begin{` left in markdown outside maths, with no matching `\end`. |
| `attachments` | Cell attachments in markdown cells. |
| `import_regex_cells` | Python code cells whose imports needed the regular-expression fallback. |
| `imports_withheld` | Module names withheld by the rule above. |
| `imports` | Imported top-level module names, space-separated. |

Maths markers are estimates for comparing expected and rendered maths, not a full parse.

## What the inventory shows

- 112 notebooks, all valid nbformat 4 JSON. By kernel language: Python 73, Julia 26,
  MATLAB 10, R 3. MATLAB has no place in the design's language list except `other`.
- 62.6 MB in total. The largest is 7.8 MB and none is over the design's 10 MB limit. The
  three largest are indices 111, 49 and 98.
- 21 notebooks carry script, widget or JavaScript output. Of these, 7 have `<script>`
  in HTML, SVG or markdown outputs (index 49's Bokeh charts are saved only as such
  HTML), 8 have `application/javascript` outputs, 3 have widget views, and 10 have an
  output with a Plotly, Bokeh or Vega MIME type. One has widget state in its metadata.
  No markdown cell has script, handlers or iframes.
- 13 notebooks have outputs whose only content to show is a one-line repr, 49 in all;
  8 have streams with ANSI colour codes; one has streams over 25,000 characters.
- By JupyterLab's rule, 83 notebooks have inline maths and 70 have display maths. In 17
  notebooks JupyterLab's rule finds more inline maths than Pandoc's, 393 pairs in all, and
  in 2 Pandoc's finds more, 9 in all. Pandoc rejects, for one, a pair with spaces inside
  the dollars.
- Five notebooks have no stored outputs. Two pairs are identical files: indices 10 and
  78, and 12 and 88.

## Name check

Before committing, every file in this folder was searched, ignoring case, for each of
the 112 filename stems. It was also searched for each of the stems' 265 parts (split on
hyphens, underscores, dots and spaces) that have more than three letters. No stem
matched. Every part that matched is a common English, economics or software word, or the
name of a widely used package.
