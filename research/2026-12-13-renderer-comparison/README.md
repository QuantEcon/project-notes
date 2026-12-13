# Renderer comparison, 13 December 2026

Dated evidence for the choice of renderer (design, section 6.1). This folder holds step
S1 of QuantEcon/project-notes#12: the pass criteria for comparing MyST with a thin theme
and Quarto, and a static inventory of the legacy notebooks. The owner's decision is
QuantEcon/project-notes#43.

The criteria and the inventory were committed before any notebook was rendered with
either tool. S2's renderings and results go in a dated folder of their own. This folder
is frozen: it is not a plan and not instructions.

## Files

| File | Contents |
|---|---|
| [`criteria.md`](criteria.md) | The pass criteria, the fault taxonomy, the method S2 follows, how results become a recommendation, and the thresholds proposed for the owner. |
| [`inventory.py`](inventory.py) | The script that reads each notebook as JSON and writes the two files below. Python standard library only. |
| [`inventory.csv`](inventory.csv) | One row per notebook, keyed by index number. Columns are defined below. |
| [`inventory-summary.md`](inventory-summary.md) | Aggregates, the three largest notebooks, duplicates and the verification sample. Generated; do not edit by hand. |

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
    --map-out /a/path/outside/this/repository/notebook-index-map.csv
```

The script needs Python 3.8 or later; it was run with Python 3.13. Two runs gave
byte-identical files. The script prints nothing about a notebook but its index.

**Indices and the private map.** Indices run from 1 to 112 in the order of the
notebooks' paths relative to the gallery, sorted as strings. `--map-out` receives the
map from index to path. Legacy filenames are `author-title.ipynb`, so the map stays out
of this repository: the script refuses a map path inside the output folder or inside the
git repository that holds the script or the output.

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
| `parse_status` | `ok`, `invalid-json`, `not-a-notebook` or `unsupported-nbformat` (anything but nbformat 4). |
| `nbformat` | Format version, major.minor. |
| `language`, `language_version` | Kernel language from `language_info.name`, else `kernelspec.language`, lower case (`python3` is read as `python`); version as major.minor. |
| `file_bytes` | File size in bytes. |
| `cells_code`, `cells_markdown`, `cells_raw`, `cells_other` | Cells by type. |
| `cells_with_tags` | Cells with a non-empty `tags` list in their metadata. |
| `out_stream`, `out_execute_result`, `out_display_data`, `out_error`, `out_other` | Outputs by output type. |
| `output_bytes` | Size of all outputs, serialised as compact JSON. |
| `text/plain` ... `application/vnd.vegalite.v3+json` | For each MIME type, the number of `execute_result` and `display_data` outputs carrying it. Eighteen types always have a column; any other type found gets one too. |
| `mime_malformed` | Output data keys that are not a MIME type. |
| `widget_state` | 1 if the notebook's metadata has a `widgets` entry. |
| `out_script`, `out_on_attr`, `out_iframe` | In `text/html`, `image/svg+xml` and `text/markdown` outputs: `<script` elements, `on...=` event-handler attributes inside tags, and `<iframe` elements. |
| `md_script`, `md_on_attr`, `md_iframe` | The same, in markdown cells outside code blocks and code spans. |
| `md_math_inline` | Inline maths markers in markdown outside code: `\(...\)`, and `$...$` under Pandoc's rule (no space inside either dollar, no digit after the closing one). |
| `md_math_display` | Display maths markers: `$$...$$`, `\[...\]`, and AMS environments (`equation`, `align`, `gather` and the like) outside dollars. |
| `md_tex_env_other` | Any other `\begin{...}` left in markdown outside maths, such as a theorem environment. |
| `attachments` | Cell attachments in markdown cells. |
| `import_regex_cells` | Python code cells whose imports needed the regular-expression fallback. |
| `imports_withheld` | Module names withheld by the rule above. |
| `imports` | Imported top-level module names, space-separated. |

Maths markers are estimates for comparing expected and rendered maths, not a full parse.

## What the inventory shows

- 112 notebooks, all valid nbformat 4 JSON. By kernel language: Python 73, Julia 26,
  MATLAB 10, R 3. MATLAB has no place in the design's language list except `other`.
- 62.6 MB in total. The largest is 7.8 MB and none is over the design's 10 MB limit. The
  three largest are indices 69, 91 and 30.
- 21 notebooks carry script, widget or JavaScript output: 7 have `<script>` in HTML or
  SVG outputs, 8 `application/javascript` outputs, 3 widget views and 10 Plotly, Bokeh or
  Vega outputs. One has widget state in its metadata. No markdown cell has script,
  handlers or iframes.
- 80 notebooks have inline maths and 70 have display maths.
- Five notebooks have no stored outputs. Two pairs are identical files: indices 3 and
  46, and 110 and 112.

## Name check

Before committing, every file in this folder was searched, ignoring case, for each of
the 112 filename stems. It was also searched for each of the stems' 265 parts (split on
hyphens, underscores, dots and spaces) that have more than three letters. No stem
matched. Every part that matched is a common English, economics or software word, or the
name of a widely used package.
