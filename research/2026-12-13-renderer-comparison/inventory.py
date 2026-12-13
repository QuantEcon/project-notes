#!/usr/bin/env python3
"""Static inventory of the legacy QuantEcon Notes notebooks.

Reads every .ipynb file under a gallery checkout as JSON and writes counts:
inventory.csv (one row per notebook) and inventory-summary.md (aggregates).

It never executes, imports or evaluates notebook code. Imports are found by
parsing code-cell source with ast.parse, which builds a syntax tree and runs
nothing, falling back to a regular expression when a cell does not parse.
Nothing else in a cell is interpreted, and no cell text is written out. A
module name that at most three notebooks import and that repeats a word of an
importing notebook's filename is withheld, because it is most likely a helper
file named after the notebook (see withhold_local_helpers).

Notebooks are keyed by an index number, assigned by sorting their paths
relative to the gallery. Legacy filenames carry author names, so the
index-to-path map is written only to --map-out, which must lie outside the
output directory and outside any git repository holding this script or the
output directory.

Standard library only. Usage:

    python3 -I inventory.py GALLERY OUTDIR --map-out PATH
"""

import argparse
import ast
import csv
import hashlib
import json
import math
import re
import statistics
import subprocess
import sys
import warnings
from collections import Counter
from pathlib import Path

# MIME types always given a column, present or not; any other type found gets
# a column too, after these.
KNOWN_MIME = [
    "text/plain", "text/html", "text/markdown", "text/latex",
    "image/png", "image/jpeg", "image/gif", "image/svg+xml",
    "application/javascript", "application/json", "application/pdf",
    "application/vnd.jupyter.widget-view+json",
    "application/vnd.plotly.v1+json",
    "application/vnd.bokehjs_load.v0+json", "application/vnd.bokehjs_exec.v0+json",
    "application/vnd.vegalite.v4+json", "application/vnd.vegalite.v5+json",
    "application/vnd.vega.v5+json",
]
MIME_RE = re.compile(r"[a-z0-9][a-z0-9.+-]*/[a-z0-9][a-z0-9.+_-]*", re.I)
# Output payloads that are markup a browser would parse.
MARKUP_MIME = ("text/html", "image/svg+xml", "text/markdown")
OUTPUT_TYPES = ("stream", "execute_result", "display_data", "error")
SAMPLE_SEED = "12"  # QuantEcon/project-notes#12, the task this inventory serves

# --- markdown: code removal, maths markers, markup -------------------------

FENCE = re.compile(r"[ \t]{0,3}(`{3,}|~{3,})")
CODE_SPAN = re.compile(r"(`+)(?!`).*?(?<!`)\1(?!`)", re.S)
DISPLAY_MATHS = [
    re.compile(r"\$\$.+?\$\$", re.S),
    re.compile(r"\\\[.+?\\\]", re.S),
    re.compile(r"\\begin\{(equation|align|alignat|gather|multline|flalign|eqnarray"
               r"|displaymath|math)(\*?)\}.*?\\end\{\1\2\}", re.S),
]
INLINE_PARENS = re.compile(r"\\\(.+?\\\)", re.S)
# Pandoc's rule for $...$: no space after the opening $, none before the
# closing $, and no digit straight after it, so "$5 and $10" is not maths.
INLINE_DOLLAR = re.compile(r"(?<![\\$])\$(?![\s$])(?:\\.|[^$\\])+?(?<!\s)\$(?!\d)")
TEX_ENV = re.compile(r"\\begin\{")
SCRIPT = re.compile(r"<script\b", re.I)
IFRAME = re.compile(r"<iframe\b", re.I)
TAG = re.compile(r"<[a-zA-Z][^<>]*>")
ON_ATTR = re.compile(r"[\s\"'/]on[a-z]+\s*=", re.I)


def text_of(value):
    """A notebook string field, which may be a string or a list of strings."""
    if isinstance(value, list):
        return "".join(v for v in value if isinstance(v, str))
    return value if isinstance(value, str) else ""


def strip_code(markdown):
    """Markdown with fenced code blocks and inline code spans removed."""
    kept, fence = [], None
    for line in markdown.split("\n"):
        m = FENCE.match(line)
        if fence is None:
            if m:
                fence = m.group(1)
            else:
                kept.append(line)
        elif m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) \
                and line.strip() == m.group(1):
            fence = None
    return CODE_SPAN.sub(" ", "\n".join(kept))


def count_maths(text):
    """(inline, display, other TeX environments) marker counts in code-free markdown."""
    display = inline = 0
    for rx in DISPLAY_MATHS:
        text, n = rx.subn(" ", text)
        display += n
    text, n = INLINE_PARENS.subn(" ", text)
    inline += n
    paragraphs = []
    for para in re.split(r"\n[ \t]*\n", text):
        para, n = INLINE_DOLLAR.subn(" ", para)
        inline += n
        paragraphs.append(para)
    other_env = sum(len(TEX_ENV.findall(p)) for p in paragraphs)
    return inline, display, other_env


def count_markup(s):
    """(script elements, on...= attributes, iframes) in a piece of markup."""
    handlers = sum(len(ON_ATTR.findall(t)) for t in TAG.findall(s))
    return len(SCRIPT.findall(s)), handlers, len(IFRAME.findall(s))


# --- imports -----------------------------------------------------------------

IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
PY_SPECIAL = re.compile(r"(\s*)(?:[%!?]|.*\?\s*$)")  # magics, shell escapes, help
PY_BODY_MAGICS = {"time", "timeit", "capture", "prun"}  # cell magics with a Python body
PY_IMPORT = re.compile(r"^\s*import\s+([^#;\n]+)", re.M)
PY_FROM = re.compile(r"^\s*from\s+([A-Za-z_][\w.]*)\s+import\b", re.M)
JL_USING = re.compile(r"^\s*(?:using|import)\s+([^#;\n]+)", re.M)
R_LIBRARY = re.compile(
    r"\b(?:library|require|requireNamespace)\s*\(\s*[\"']?([A-Za-z][A-Za-z0-9.]*)")


def top_level(name):
    head = name.strip().split(" ")[0].split(".")[0]
    return head if IDENT.fullmatch(head) else None


def python_imports_ast(source):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # SyntaxWarnings would echo cell text
        tree = ast.parse(source)
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.add(node.module.split(".")[0])
    return names


def python_imports_regex(source):
    names = {top_level(m.group(1)) for m in PY_FROM.finditer(source)}
    for m in PY_IMPORT.finditer(source):
        names.update(top_level(part) for part in m.group(1).split(","))
    return names - {None}


def python_imports(source):
    """(module names, whether the regex fallback was needed) for one code cell."""
    lines = source.split("\n")
    if lines[0].lstrip().startswith("%%"):
        magic = lines[0].lstrip()[2:].split()
        if not magic or magic[0] not in PY_BODY_MAGICS:
            return set(), False  # the body is not Python (%%bash, %%html, ...)
        lines = lines[1:]
    plain = "\n".join(lines)
    blanked = "\n".join(m.group(1) + "pass" if (m := PY_SPECIAL.match(line)) else line
                        for line in lines)
    for candidate in (plain, blanked):
        try:
            return python_imports_ast(candidate), False
        except Exception:  # SyntaxError, or a tree too deep to build
            continue
    return python_imports_regex(plain), True


def julia_imports(source):
    names = set()
    for m in JL_USING.finditer(source):
        for part in m.group(1).split(":")[0].split(","):
            names.add(top_level(part))  # a relative ".Module" gives None
    return names - {None}


def r_imports(source):
    return {m.group(1) for m in R_LIBRARY.finditer(source)}


# --- one notebook ------------------------------------------------------------

LANG_RE = re.compile(r"[a-z][a-z0-9+#-]{0,19}")


def language(metadata):
    """(language, major.minor version) from language_info, else kernelspec."""
    info = metadata.get("language_info")
    info = info if isinstance(info, dict) else {}
    spec = metadata.get("kernelspec")
    spec = spec if isinstance(spec, dict) else {}
    name = info.get("name") or spec.get("language") or ""
    name = name.strip().lower() if isinstance(name, str) else ""
    name = re.sub(r"^python\d$", "python", name)  # "python3" as a language name
    lang = "unknown" if not name else name if LANG_RE.fullmatch(name) else "other"
    version = info.get("version")
    m = re.match(r"(\d+)\.(\d+)", version) if isinstance(version, str) else None
    return lang, (f"{m.group(1)}.{m.group(2)}" if m else "")


def inspect_notebook(path):
    """(row, file hash, cells hash) for one notebook. Hashes never leave this script."""
    raw = path.read_bytes()
    row = Counter(file_bytes=len(raw))
    file_hash = hashlib.sha256(raw).hexdigest()
    try:
        nb = json.loads(raw)
    except ValueError:  # includes JSON and Unicode decoding errors
        return {**row, "parse_status": "invalid-json"}, file_hash, None
    if not isinstance(nb, dict) or not isinstance(nb.get("cells"), list):
        return {**row, "parse_status": "not-a-notebook"}, file_hash, None
    major, minor = nb.get("nbformat"), nb.get("nbformat_minor")
    row["nbformat"] = f"{major}.{minor}" if isinstance(major, int) and isinstance(
        minor, int) else "unknown"
    if major != 4:
        return {**row, "parse_status": "unsupported-nbformat"}, file_hash, None
    row["parse_status"] = "ok"
    meta = nb.get("metadata") if isinstance(nb.get("metadata"), dict) else {}
    row["language"], row["language_version"] = language(meta)
    row["widget_state"] = int("widgets" in meta)
    # Other kernels (MATLAB, for one) have no import finder and get no module names.
    finder = {"python": python_imports, "julia": julia_imports, "r": r_imports}.get(
        row["language"])
    mimes, imports = Counter(), set()

    for cell in nb["cells"]:
        if not isinstance(cell, dict):
            row["cells_other"] += 1
            continue
        kind = cell.get("cell_type")
        source = text_of(cell.get("source"))
        cell_meta = cell.get("metadata") if isinstance(cell.get("metadata"), dict) else {}
        row["cells_with_tags"] += int(bool(cell_meta.get("tags")))
        if kind == "markdown":
            row["cells_markdown"] += 1
            if isinstance(cell.get("attachments"), dict):
                row["attachments"] += len(cell["attachments"])
            prose = strip_code(source)
            inline, display, other_env = count_maths(prose)
            row["md_math_inline"] += inline
            row["md_math_display"] += display
            row["md_tex_env_other"] += other_env
            for key, n in zip(("md_script", "md_on_attr", "md_iframe"), count_markup(prose)):
                row[key] += n
        elif kind == "code":
            row["cells_code"] += 1
            if finder and source.strip():
                found = finder(source)
                if finder is python_imports:
                    found, fell_back = found
                    row["import_regex_cells"] += int(fell_back)
                imports |= found
            outputs = cell.get("outputs") if isinstance(cell.get("outputs"), list) else []
            for out in outputs:
                otype = out.get("output_type") if isinstance(out, dict) else None
                row[f"out_{otype}" if otype in OUTPUT_TYPES else "out_other"] += 1
                if not isinstance(out, dict):
                    continue
                row["output_bytes"] += len(json.dumps(
                    out, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())
                data = out.get("data") if otype in ("execute_result", "display_data") else None
                for mime, value in (data.items() if isinstance(data, dict) else ()):
                    if not MIME_RE.fullmatch(mime):
                        row["mime_malformed"] += 1
                        continue
                    mimes[mime.lower()] += 1
                    if mime.lower() in MARKUP_MIME:
                        keys = ("out_script", "out_on_attr", "out_iframe")
                        for key, n in zip(keys, count_markup(text_of(value))):
                            row[key] += n
        elif kind == "raw":
            row["cells_raw"] += 1
        else:
            row["cells_other"] += 1

    row["imports"] = " ".join(sorted(imports))
    cells_hash = hashlib.sha256(json.dumps(
        [[c.get("cell_type"), text_of(c.get("source")), c.get("outputs", [])]
         for c in nb["cells"] if isinstance(c, dict)],
        sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    return {**row, "mimes": mimes}, file_hash, cells_hash


# --- columns -----------------------------------------------------------------

HEAD = ["index", "parse_status", "nbformat", "language", "language_version",
        "file_bytes", "cells_code", "cells_markdown", "cells_raw", "cells_other",
        "cells_with_tags", "out_stream", "out_execute_result", "out_display_data",
        "out_error", "out_other", "output_bytes"]
TAIL = ["mime_malformed", "widget_state", "out_script", "out_on_attr", "out_iframe",
        "md_script", "md_on_attr", "md_iframe", "md_math_inline", "md_math_display",
        "md_tex_env_other", "attachments", "import_regex_cells", "imports_withheld",
        "imports"]


def withhold_local_helpers(rows, stems):
    """Drop a module name that at most three notebooks import when it repeats a word
    of an importing notebook's filename. Such a module is most likely the author's
    own helper file, named after the notebook, so its name would put title text in
    the output. It is dropped from every notebook that imports it."""
    importers = {}
    for r in rows:
        for name in r.get("imports", "").split():
            importers.setdefault(name, []).append(r["index"])

    def echoes(name, index):
        low = name.lower()
        words = {w for w in re.split(r"[^a-z0-9]+", stems[index].lower())
                 if sum(c.isalpha() for c in w) > 3}
        return any(w in low for w in words) or (len(low) > 3 and any(low in w for w in words))

    withheld = {name for name, users in importers.items()
                if len(users) <= 3 and any(echoes(name, i) for i in users)}
    for r in rows:
        names = r.get("imports", "").split()
        if any(n in withheld for n in names):
            r["imports_withheld"] = sum(n in withheld for n in names)
            r["imports"] = " ".join(n for n in names if n not in withheld)
    return len(withheld)


ALWAYS_FILLED = {"index", "parse_status", "nbformat", "file_bytes"}


def csv_row(r, mime_columns):
    """One CSV row; a notebook that did not parse gets blanks beyond its size."""
    if r["parse_status"] != "ok":
        return [r.get(k, "") if k in ALWAYS_FILLED else "" for k in HEAD + mime_columns + TAIL]
    return ([r.get(k, 0) for k in HEAD] + [r["mimes"].get(m, 0) for m in mime_columns]
            + [r.get(k, "" if k == "imports" else 0) for k in TAIL])


def duplicates(groups):
    return sorted(g for g in groups.values() if len(g) > 1)


JS_LIBRARIES = ("widget-view", "plotly", "bokehjs", "vega", "holoviews", "webio")


def needs_js(mime):
    """A JavaScript output, or one only a JavaScript library's renderer can draw."""
    return mime == "application/javascript" or (
        mime.startswith("application/vnd.") and any(k in mime for k in JS_LIBRARIES))


def active(row):
    """Whether a notebook carries any script, widget or JavaScript-driven output."""
    return any(row.get(k) for k in ("widget_state", "out_script", "out_on_attr",
                                    "out_iframe", "md_script", "md_on_attr", "md_iframe")) \
        or any(needs_js(m) for m in row.get("mimes", {}))


def ranked(index):
    """A fixed pseudo-random order, the same on every Python version."""
    return hashlib.sha256(f"{SAMPLE_SEED}:{index}".encode()).hexdigest()


def owner_sample(rows, copies):
    """Ten notebooks for the owner to open: see criteria.md, 'Verification sample'."""
    ok = [r for r in rows if r["parse_status"] == "ok"]
    chosen = {}
    for r in sorted(ok, key=lambda r: (-r["file_bytes"], r["index"]))[:3]:
        chosen[r["index"]] = "one of the three largest"
    rules = [(f"{lang} kernel", lambda r, lang=lang: r["language"] == lang)
             for lang in sorted({r["language"] for r in ok} - {"python"})]
    rules.append(("script, widget or JavaScript output", active))
    # Draws skip notebooks with no stored outputs and later copies of identical files.
    ok = [r for r in ok if r["index"] not in copies and any(
        r.get(f"out_{t}") for t in OUTPUT_TYPES + ("other",))]
    for reason, test in rules:
        pool = sorted((r["index"] for r in ok if test(r) and r["index"] not in chosen),
                      key=ranked)
        if pool and len(chosen) < 10:
            chosen[pool[0]] = reason
    for i in sorted((r["index"] for r in ok if r["index"] not in chosen), key=ranked):
        if len(chosen) >= 10:
            break
        chosen[i] = "seeded draw"
    return chosen


# --- summary -----------------------------------------------------------------

def mb(n):
    return f"{n / 1e6:.1f} MB" if n >= 1e5 else f"{n / 1e3:.0f} KB"


def version_key(version):
    return [int(part) for part in version.split(".")] if version else [10 ** 6]


def table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(lines)


def indices(ns):
    return ", ".join(str(n) for n in sorted(ns)) or "none"


def summary(rows, mime_columns, commit, file_groups, cell_groups, withheld):
    ok = [r for r in rows if r["parse_status"] == "ok"]
    failed = [r["index"] for r in rows if r["parse_status"] != "ok"]
    sizes = sorted(r["file_bytes"] for r in rows)
    out = [
        "# Inventory summary",
        "",
        f"Generated by `inventory.py` from `QuantEcon/notebook-gallery` at `{commit}`. "
        "Do not edit by hand: rerun the script. Notebooks are named by index only; "
        "the column definitions are in `README.md`.",
        "",
        "## Notebooks",
        "",
        f"- Files found: {len(rows)}. Parsed as nbformat 4 JSON: {len(ok)}. "
        f"Failed: {len(failed)} ({indices(failed)}).",
        "",
        table(["nbformat", "Notebooks"],
              sorted(Counter(r.get("nbformat", "?") for r in rows).items())),
        "",
        "## Languages",
        "",
        "From `language_info`, else `kernelspec`; versions are major.minor.",
        "",
        table(["Language", "Notebooks", "Versions (notebooks)"], [
            (lang, n, ", ".join(
                f"{v or 'not stated'} ({k})" for v, k in sorted(Counter(
                    r["language_version"] for r in ok if r["language"] == lang).items(),
                    key=lambda vk: version_key(vk[0]))))
            for lang, n in sorted(Counter(r["language"] for r in ok).items(),
                                  key=lambda kv: (-kv[1], kv[0]))]),
        "",
        "## Size",
        "",
        "Sizes are file sizes in bytes; 1 MB is 10^6 bytes.",
        "",
        table(["Total", "Smallest", "Median", "Mean", "90th percentile (nearest rank)",
               "Largest"],
              [[mb(sum(sizes)), mb(sizes[0]), mb(statistics.median(sizes)),
                mb(statistics.mean(sizes)),
                mb(sizes[math.ceil(0.9 * len(sizes)) - 1]), mb(sizes[-1])]]),
        "",
    ]
    buckets = [("under 100 KB", 0, 1e5), ("100 KB to 1 MB", 1e5, 1e6),
               ("1 to 5 MB", 1e6, 5e6), ("5 to 10 MB", 5e6, 1e7),
               ("over 10 MB (the design's limit)", 1e7, float("inf"))]
    out += [table(["Size", "Notebooks"],
                  [(name, sum(lo <= s < hi for s in sizes)) for name, lo, hi in buckets]),
            "",
            "The three largest: " + "; ".join(
                f"index {r['index']} ({mb(r['file_bytes'])})"
                for r in sorted(rows, key=lambda r: (-r["file_bytes"], r["index"]))[:3]) + ".",
            "",
            "## Cells and outputs",
            ""]
    cell_rows = [(k, sum(r.get(k, 0) for r in ok), sum(bool(r.get(k)) for r in ok))
                 for k in ("cells_code", "cells_markdown", "cells_raw", "cells_other",
                           "cells_with_tags", "attachments")]
    out += [table(["Count", "Total", "Notebooks with any"], cell_rows), ""]
    no_outputs = [r["index"] for r in ok
                  if not any(r.get(f"out_{t}") for t in OUTPUT_TYPES + ("other",))]
    out += [table(["Output type", "Notebooks with any", "Total outputs"],
                  [(t, sum(bool(r.get(f"out_{t}")) for r in ok),
                    sum(r.get(f"out_{t}", 0) for r in ok))
                   for t in OUTPUT_TYPES + ("other",)]),
            "",
            f"Notebooks with no stored outputs at all: {len(no_outputs)} "
            f"({indices(no_outputs)}). They are rendered without execution, so their "
            "pages show code and prose only.",
            "",
            "## MIME types in outputs",
            "",
            "From `execute_result` and `display_data` outputs; one output usually "
            "carries several types.",
            ""]
    mime_rows = sorted(((m, sum(bool(r["mimes"].get(m)) for r in ok),
                         sum(r["mimes"].get(m, 0) for r in ok)) for m in mime_columns),
                       key=lambda t: (-t[1], t[0]))
    malformed = sum(r.get("mime_malformed", 0) for r in ok)
    out += [table(["MIME type", "Notebooks with any", "Total"],
                  [(f"`{m}`", n, t) for m, n, t in mime_rows]),
            "",
            f"Malformed MIME keys: {malformed}.",
            "",
            "## Script, widgets and JavaScript",
            ""]
    checks = [
        ("`<script` in an HTML, SVG or markdown output", lambda r: r.get("out_script")),
        ("`on...=` handler attribute in an output", lambda r: r.get("out_on_attr")),
        ("`<iframe` in an output", lambda r: r.get("out_iframe")),
        ("`<script` in a markdown cell", lambda r: r.get("md_script")),
        ("`on...=` handler attribute in a markdown cell", lambda r: r.get("md_on_attr")),
        ("`<iframe` in a markdown cell", lambda r: r.get("md_iframe")),
        ("`application/javascript` output",
         lambda r: r["mimes"].get("application/javascript")),
        ("Widget view output",
         lambda r: r["mimes"].get("application/vnd.jupyter.widget-view+json")),
        ("Widget state in notebook metadata", lambda r: r.get("widget_state")),
        ("Plotly, Bokeh, Vega or other JavaScript-library output",
         lambda r: any(needs_js(m) and m != "application/javascript"
                       and "widget-view" not in m for m in r["mimes"])),
        ("Any of the above", active),
    ]
    check_rows = []
    for name, test in checks:
        hits = [r["index"] for r in ok if test(r)]
        check_rows.append((name, len(hits), indices(hits)))
    out += [table(["Notebooks carrying", "Count", "Indices"], check_rows),
            "",
            "## Maths in markdown",
            "",
            "Marker counts outside code, by the rules in `inventory.py`; they are "
            "estimates, not a parse.",
            ""]
    maths = [("Inline (`$...$`, `\\(...\\)`)", "md_math_inline"),
             ("Display (`$$...$$`, `\\[...\\]`, maths environments)", "md_math_display"),
             ("Other `\\begin{...}` environments outside maths", "md_tex_env_other")]
    out += [table(["Marker", "Notebooks with any", "Total"],
                  [(name, sum(bool(r.get(k)) for r in ok), sum(r.get(k, 0) for r in ok))
                   for name, k in maths]),
            "",
            "## Imports",
            "",
            "Top-level module names, by the number of notebooks importing them. "
            f"Cells that needed the regular-expression fallback: "
            f"{sum(r.get('import_regex_cells', 0) for r in ok)}, in "
            f"{sum(bool(r.get('import_regex_cells')) for r in ok)} notebooks. "
            "Names withheld because at most three notebooks import them and they repeat "
            f"a word of an importer's filename: {withheld} distinct, in "
            f"{sum(bool(r.get('imports_withheld')) for r in ok)} notebooks.",
            ""]
    imports = Counter(m for r in ok for m in r["imports"].split())
    out += [table(["Module", "Notebooks"],
                  [(f"`{m}`", n) for m, n in sorted(imports.items(),
                                                    key=lambda kv: (-kv[1], kv[0]))[:30]]),
            "",
            f"Distinct modules: {len(imports)}; the full list per notebook is in "
            "`inventory.csv`.",
            "",
            "## Duplicates",
            "",
            "- Identical files: " + ("; ".join(indices(g) for g in file_groups) or "none") + ".",
            "- Identical cells, sources and outputs (metadata ignored): "
            + ("; ".join(indices(g) for g in cell_groups) or "none") + ".",
            "",
            "## Verification sample",
            "",
            "The ten notebooks the owner opens in each tool's output, chosen by the rule "
            "in `criteria.md` before any rendering.",
            ""]
    copies = {i for g in file_groups for i in g[1:]}
    out += [table(["Index", "Why"], sorted(owner_sample(rows, copies).items())), ""]
    return "\n".join(out)


# --- main --------------------------------------------------------------------

def repo_root(start):
    for d in (start, *start.parents):
        if (d / ".git").exists():
            return d
    return None


def check_map_path(map_out, outdir):
    """Refuse a map path inside this repository, the output's repository or the output."""
    target = map_out.resolve()
    forbidden = {outdir.resolve()}
    for start in (Path(__file__).resolve().parent, outdir.resolve()):
        if (root := repo_root(start)) is not None:
            forbidden.add(root)
    for place in sorted(forbidden):
        if target == place or place in target.parents:
            sys.exit(f"inventory.py: refusing to write the index map inside {place}; "
                     "legacy filenames carry author names. Choose a path outside it.")


def gallery_commit(gallery):
    def git(*args):
        try:
            result = subprocess.run(["git", "-C", str(gallery), *args],
                                    capture_output=True, text=True, check=False)
        except OSError:  # no git
            return None
        return result.stdout.strip() if result.returncode == 0 else None
    commit = git("rev-parse", "HEAD") or "unknown commit"
    if git("status", "--porcelain", "--", "."):
        print("inventory.py: warning: the gallery has local changes", file=sys.stderr)
        commit += " with local changes"
    return commit


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("gallery", type=Path, help="checkout of QuantEcon/notebook-gallery")
    parser.add_argument("outdir", type=Path, help="where inventory.csv and the summary go")
    parser.add_argument("--map-out", type=Path, required=True,
                        help="index-to-path CSV; must be outside this repository")
    args = parser.parse_args()
    check_map_path(args.map_out, args.outdir)

    skip = {".git", ".ipynb_checkpoints"}
    paths = sorted((p for p in args.gallery.rglob("*.ipynb")
                    if p.is_file() and not skip & set(p.relative_to(args.gallery).parts)),
                   key=lambda p: p.relative_to(args.gallery).as_posix())
    if not paths:
        sys.exit(f"inventory.py: no .ipynb files under {args.gallery}")

    rows, by_file, by_cells = [], {}, {}
    for index, path in enumerate(paths, start=1):
        row, file_hash, cells_hash = inspect_notebook(path)
        row["index"] = index
        row.setdefault("mimes", Counter())
        rows.append(row)
        by_file.setdefault(file_hash, []).append(index)
        if cells_hash:
            by_cells.setdefault(cells_hash, []).append(index)
        if row["parse_status"] != "ok":
            print(f"inventory.py: index {index}: {row['parse_status']}", file=sys.stderr)
    withheld = withhold_local_helpers(rows, {i: p.stem for i, p in enumerate(paths, start=1)})

    found = sorted({m for r in rows for m in r["mimes"]} - set(KNOWN_MIME))
    mime_columns = KNOWN_MIME + found
    args.outdir.mkdir(parents=True, exist_ok=True)
    with open(args.outdir / "inventory.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(HEAD + mime_columns + TAIL)
        for r in rows:
            writer.writerow(csv_row(r, mime_columns))

    commit = gallery_commit(args.gallery)
    (args.outdir / "inventory-summary.md").write_text(
        summary(rows, mime_columns, commit, duplicates(by_file), duplicates(by_cells),
                withheld) + "\n",
        encoding="utf-8")

    args.map_out.parent.mkdir(parents=True, exist_ok=True)
    with open(args.map_out, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["index", "path"])
        writer.writerows((i, p.relative_to(args.gallery).as_posix())
                         for i, p in enumerate(paths, start=1))
    print(f"inventory.py: {len(rows)} notebooks; wrote {args.outdir / 'inventory.csv'}, "
          f"{args.outdir / 'inventory-summary.md'} and the index map", file=sys.stderr)


if __name__ == "__main__":
    main()
