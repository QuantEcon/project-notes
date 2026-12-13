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

Notebooks are keyed by an index number from a random permutation (Python's
secrets module), kept in a private map from index to path. Legacy filenames
carry author names, so the map must lie outside the output directory and
outside any git repository holding this script or the output directory. If
the map exists it is read, so whoever holds it reproduces the output exactly;
if not, a new one is made. File and output sizes are written rounded to two
significant figures, so that an exact size is not a key to a public file.

Standard library only. Usage:

    python3 -I inventory.py GALLERY OUTDIR --map PATH
"""

import argparse
import ast
import csv
import hashlib
import json
import math
import re
import secrets
import statistics
import subprocess
import sys
import traceback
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
# A `text/plain` that is one line in angle brackets, as the manual theme's isBareRepr
# tests it (themes/manual/app/outputs.ts): an object's default repr.
BARE_REPR = re.compile(r"<[^<>\n]+>")
LONG_STREAM = 25000  # characters; mystmd writes longer output content to its own file
SAMPLE_SEED = "12"  # QuantEcon/project-notes#12, the task this inventory serves

# --- markdown: code removal, maths markers, markup -------------------------

FENCE = re.compile(r"[ \t]{0,3}(`{3,}|~{3,})")
CODE_SPAN = re.compile(r"(`+)(?!`).*?(?<!`)\1(?!`)", re.S)
# Pandoc's defaults for markdown and ipynb input take only dollars as maths delimiters:
# \(...\) and \[...\] need extensions that are off by default, so they are not counted.
DISPLAY_DOLLARS = re.compile(r"\$\$.+?\$\$", re.S)
# Any environment left outside dollars, read as raw TeX; Pandoc's HTML writer passes a
# maths environment to MathJax or KaTeX, and Jupyter's MathJax typesets one too.
TEX_ENVIRONMENT = re.compile(r"\\begin\{([A-Za-z]+\*?)\}.*?\\end\{\1\}", re.S)
# Pandoc's rule for $...$: no space after the opening $, none before the
# closing $, and no digit straight after it, so "$5 and $10" is not maths.
INLINE_DOLLAR = re.compile(r"(?<![\\$])\$(?![\s$])(?:\\.|[^$\\])+?(?<!\s)\$(?!\d)")
TEX_BEGIN = re.compile(r"\\begin\{")
# JupyterLab's removeMath (@jupyterlab/rendermime, latex.ts): its splitting
# expression, and how it hides "$" inside code fences and code spans.
JUPYTER_SPLIT = re.compile(r"(\$\$?|\\(?:begin|end)\{[a-z]*\*?\}|\\[{}$]|[{}]|(?:\n\s*)+"
                           r"|@@\d+@@|\\\\(?:\(|\)|\[|\]))", re.I)
JUPYTER_FENCE = re.compile(r"^(`{3,}|~{3,})[^`\n]*\n[\s\S]*?^\1`*$", re.M)
JUPYTER_SPAN = re.compile(r"(^|[^\\])(`+)([^\n]*?[^`\n])\2(?!`)", re.M)
JUPYTER_OPENERS = {"$": ("$", "inline"), "$$": ("$$", "display"),
                   "\\\\(": ("\\\\)", "inline"), "\\\\[": ("\\\\]", "display")}
SCRIPT = re.compile(r"<script\b", re.I)
IFRAME = re.compile(r"<iframe\b", re.I)
TAG = re.compile(r"<[a-zA-Z][^<>]*>")
# An image in markdown loaded from another site: ![...](http...) or <img src="http...">.
MD_REMOTE_IMAGE = re.compile(
    r"!\[[^\]]*\]\(\s*<?(?:https?:)?//|<img\b[^>]*\bsrc\s*=\s*[\"']?(?:https?:)?//", re.I)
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


def count_maths_pandoc(text):
    """(inline, display, unmatched \\begin) maths markers in code-free markdown, by
    Pandoc's rule: dollars first, then environments left outside them."""
    text, display = DISPLAY_DOLLARS.subn(" ", text)
    inline, paragraphs = 0, []
    for para in re.split(r"\n[ \t]*\n", text):
        para, n = INLINE_DOLLAR.subn(" ", para)
        inline += n
        paragraphs.append(para)
    text, n = TEX_ENVIRONMENT.subn(" ", "\n\n".join(paragraphs))
    return inline, display + n, len(TEX_BEGIN.findall(text))


def count_maths_jupyter(markdown):
    """(inline, display) maths as Jupyter finds it in raw markdown: JupyterLab's
    removeMath, ported to count only. Unlike Pandoc, it takes "$ x $" as maths."""
    def hide(m):
        return m.group(0).replace("$", "\0")
    text = markdown.replace("\r\n", "\n").replace("\r", "\n")
    blocks = JUPYTER_SPLIT.split(JUPYTER_SPAN.sub(hide, JUPYTER_FENCE.sub(hide, text)))
    counts = {"inline": 0, "display": 0}
    start = end = last = kind = None
    braces, i = 0, 1
    while i < len(blocks):  # odd positions hold the delimiters
        block = blocks[i]
        if block.startswith("@"):
            pass
        elif start is not None:  # in maths: look for the end, within one paragraph
            if block == end and not braces:
                counts[kind] += 1
                start = end = last = None
            elif block == end:
                last = i
            elif re.search(r"\n.*\n", block):
                if last is not None:
                    i = last
                    counts[kind] += 1
                start = end = last = None
                braces = 0
            elif block == "{":
                braces += 1
            elif block == "}" and braces:
                braces -= 1
        elif block in JUPYTER_OPENERS:
            start, (end, kind), braces = i, JUPYTER_OPENERS[block], 0
        elif block[1:6] == "begin":
            start, end, kind, braces = i, "\\end" + block[6:], "display", 0
        i += 2
    if start is not None and last is not None:
        counts[kind] += 1
    return counts["inline"], counts["display"]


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
    try:
        raw = path.read_bytes()
    except OSError:
        return {"file_bytes": 0, "parse_status": "unreadable"}, None, None
    row = Counter(file_bytes=len(raw))
    file_hash = hashlib.sha256(raw).hexdigest()
    try:
        nb = json.loads(raw)
    except (ValueError, RecursionError):  # JSON and Unicode errors; nesting too deep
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
            inline, display, unmatched = count_maths_pandoc(prose)
            row["md_math_inline_pandoc"] += inline
            row["md_math_display_pandoc"] += display
            row["md_tex_begin_unmatched"] += unmatched
            inline, display = count_maths_jupyter(source)
            row["md_math_inline_jupyter"] += inline
            row["md_math_display_jupyter"] += display
            for key, n in zip(("md_script", "md_on_attr", "md_iframe"), count_markup(prose)):
                row[key] += n
            row["md_images_remote"] += len(MD_REMOTE_IMAGE.findall(prose))
        elif kind == "code":
            row["cells_code"] += 1
            if finder and source.strip():
                found = finder(source)
                if finder is python_imports:
                    found, fell_back = found
                    row["import_regex_cells"] += int(fell_back)
                imports |= found
            outputs = cell.get("outputs") if isinstance(cell.get("outputs"), list) else []
            last_stream = None  # name of the previous output if it was a stream
            for out in outputs:
                otype = out.get("output_type") if isinstance(out, dict) else None
                row[f"out_{otype}" if otype in OUTPUT_TYPES else "out_other"] += 1
                if not isinstance(out, dict):
                    last_stream = None
                    continue
                if otype == "stream":
                    stream = text_of(out.get("text"))
                    row["out_stream_ansi"] += int("\x1b[" in stream)
                    row["out_stream_long"] += int(len(stream) > LONG_STREAM)
                    name = out.get("name")
                    row["out_stream_switches"] += int(
                        last_stream is not None and name != last_stream)
                    last_stream = name
                else:
                    last_stream = None
                row["output_bytes"] += len(json.dumps(
                    out, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())
                data = out.get("data") if otype in ("execute_result", "display_data") else None
                if isinstance(data, dict) and "text/plain" in data and not any(
                        k in ("text/html", "text/latex", "text/markdown")
                        or k.startswith("image/") for k in data):
                    plain = text_of(data["text/plain"]).strip()
                    row["out_plain_empty"] += int(not plain)
                    row["out_repr_only"] += int(bool(BARE_REPR.fullmatch(plain)))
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
        "file_bytes_2sf", "cells_code", "cells_markdown", "cells_raw", "cells_other",
        "cells_with_tags", "out_stream", "out_execute_result", "out_display_data",
        "out_error", "out_other", "output_bytes_2sf"]
TAIL = ["out_repr_only", "out_plain_empty", "out_stream_ansi", "out_stream_long",
        "out_stream_switches", "mime_malformed", "widget_state", "out_script",
        "out_on_attr", "out_iframe", "md_script", "md_on_attr", "md_iframe",
        "md_images_remote", "md_math_inline_jupyter",
        "md_math_display_jupyter", "md_math_inline_pandoc", "md_math_display_pandoc",
        "md_tex_begin_unmatched", "attachments", "import_regex_cells", "imports_withheld",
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


ALWAYS_FILLED = {"index", "parse_status", "nbformat", "file_bytes_2sf"}


def two_figures(n):
    """n rounded to two significant figures."""
    return int(float(f"{n:.2g}")) if n else 0


def value(r, key):
    if key.endswith("_2sf"):
        return two_figures(r.get(key[:-4], 0))
    return r.get(key, "" if key == "imports" else 0)


def csv_row(r, mime_columns):
    """One CSV row; a notebook that did not parse gets blanks beyond its size."""
    if r["parse_status"] != "ok":
        return [("" if k not in ALWAYS_FILLED else value(r, k) if k.endswith("_2sf")
                 else r.get(k, "")) for k in HEAD + mime_columns + TAIL]
    return ([value(r, k) for k in HEAD] + [r["mimes"].get(m, 0) for m in mime_columns]
            + [value(r, k) for k in TAIL])


def duplicates(groups):
    return sorted(sorted(g) for g in groups.values() if len(g) > 1)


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

KERNEL_VERSION = {"matlab": "kernel "}  # languages whose version field is the kernel's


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
        "From `language_info`, else `kernelspec`; versions are major.minor. MATLAB "
        "notebooks record the Jupyter kernel's version, not MATLAB's.",
        "",
        table(["Language", "Notebooks", "Versions (notebooks)"], [
            (lang, n, ", ".join(
                f"{KERNEL_VERSION.get(lang, '')}{v or 'not stated'} ({k})"
                for v, k in sorted(Counter(
                    r["language_version"] for r in ok if r["language"] == lang).items(),
                    key=lambda vk: version_key(vk[0]))))
            for lang, n in sorted(Counter(r["language"] for r in ok).items(),
                                  key=lambda kv: (-kv[1], kv[0]))]),
        "",
        "## Size",
        "",
        "Computed from exact file sizes and shown rounded; 1 MB is 10^6 bytes. "
        "`inventory.csv` gives sizes to two significant figures.",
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
            ""]
    special = [
        ("`out_repr_only`", "No HTML, image, LaTeX or markdown; `text/plain` is a "
         "one-line repr in angle brackets"),
        ("`out_plain_empty`", "No HTML, image, LaTeX or markdown; `text/plain` is empty"),
        ("`out_stream_ansi`", "Stream with ANSI escape codes"),
        ("`out_stream_long`", f"Stream over {LONG_STREAM:,} characters"),
        ("`out_stream_switches`", "Stream next to a stream of the other name (stdout, "
         "stderr) in the same cell"),
        ("`md_images_remote`", "Image in a markdown cell loaded from another site"),
    ]
    special_rows = []
    for col, what in special:
        hits = [r["index"] for r in ok if r.get(col.strip("`"))]
        special_rows.append((col, what, sum(r.get(col.strip("`"), 0) for r in ok),
                             len(hits), indices(hits)))
    out += [table(["Column", "What is counted", "Total", "Notebooks", "Indices"],
                  special_rows),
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
        ("Plotly, Bokeh, Vega or other JavaScript-library MIME type (a chart saved only "
         "as HTML with a `<script>` is counted under `<script` above)",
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
            "Marker counts by two rules in `inventory.py`: JupyterLab's, ported, and "
            "Pandoc's defaults, which take only dollars as delimiters. They are "
            "estimates, not a parse; S2 judges maths against the Jupyter reference "
            "rendering (`criteria.md`, section 3).",
            ""]
    maths = [("Inline, Jupyter's rule", "md_math_inline_jupyter"),
             ("Display, Jupyter's rule", "md_math_display_jupyter"),
             ("Inline, Pandoc's rule", "md_math_inline_pandoc"),
             ("Display, Pandoc's rule", "md_math_display_pandoc"),
             ("Unmatched `\\begin{` outside maths", "md_tex_begin_unmatched")]
    gap = [r.get("md_math_inline_jupyter", 0) - r.get("md_math_inline_pandoc", 0) for r in ok]
    out += [table(["Marker", "Notebooks with any", "Total"],
                  [(name, sum(bool(r.get(k)) for r in ok), sum(r.get(k, 0) for r in ok))
                   for name, k in maths]),
            "",
            "Notebooks where Jupyter's rule finds more inline maths than Pandoc's: "
            f"{sum(g > 0 for g in gap)}, with {sum(g for g in gap if g > 0)} more in total; "
            f"where Pandoc's finds more: {sum(g < 0 for g in gap)}, with "
            f"{-sum(g for g in gap if g < 0)} more. "
            "Pandoc rejects a pair with a space inside a dollar, such as `$ x $`; "
            "Jupyter typesets it.",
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


def check_map_path(map_path, outdir, gallery):
    """Refuse a map path inside the output folder, the gallery checkout, or any git
    repository: any folder above it that holds a `.git`."""
    target = map_path.resolve()
    forbidden = [outdir.resolve(), gallery.resolve()]
    if (root := repo_root(target.parent)) is not None:
        forbidden.append(root)
    for place in forbidden:
        if target == place or place in target.parents:
            sys.exit(f"inventory.py: refusing an index map inside {place}; "
                     "legacy filenames carry author names. Choose a path outside it.")


def load_or_make_map(map_path, rel_paths):
    """{relative path: index}, read from the map if it exists; otherwise a random
    permutation from secrets, written to the map before anything else."""
    n = len(rel_paths)
    if map_path.exists():
        with open(map_path, newline="", encoding="utf-8") as f:
            try:
                mapping = {r["path"]: int(r["index"]) for r in csv.DictReader(f)}
            except (KeyError, TypeError, ValueError):
                sys.exit("inventory.py: the index map is not an index,path CSV")
        if sorted(mapping) != rel_paths or sorted(mapping.values()) != list(range(1, n + 1)):
            sys.exit(f"inventory.py: the index map does not match the {n} notebooks found; "
                     "move it aside to make a new one")
        print("inventory.py: read the index map", file=sys.stderr)
        return mapping
    order = list(range(1, n + 1))
    secrets.SystemRandom().shuffle(order)
    mapping = dict(zip(rel_paths, order))
    map_path.parent.mkdir(parents=True, exist_ok=True)
    with open(map_path, "x", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["index", "path"])
        writer.writerows(sorted((i, p) for p, i in mapping.items()))
    map_path.chmod(0o600)
    print("inventory.py: made a new index map", file=sys.stderr)
    return mapping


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
    parser.add_argument("--map", type=Path, required=True,
                        help="private index-to-path CSV, read if it exists and made if not; "
                             "must be outside this repository")
    args = parser.parse_args()
    check_map_path(args.map, args.outdir, args.gallery)

    skip = {".git", ".ipynb_checkpoints"}
    paths = {p.relative_to(args.gallery).as_posix(): p for p in args.gallery.rglob("*.ipynb")
             if p.is_file() and not skip & set(p.relative_to(args.gallery).parts)}
    if not paths:
        sys.exit(f"inventory.py: no .ipynb files under {args.gallery}")
    mapping = load_or_make_map(args.map, sorted(paths))

    rows, by_file, by_cells, stems = [], {}, {}, {}
    for index, rel in sorted((i, rel) for rel, i in mapping.items()):
        path = paths[rel]
        stems[index] = path.stem
        try:
            row, file_hash, cells_hash = inspect_notebook(path)
        except Exception:  # reported by index below; a traceback could name the file
            row, file_hash, cells_hash = {"file_bytes": 0, "parse_status": "error"}, None, None
        row["index"] = index
        row.setdefault("mimes", Counter())
        rows.append(row)
        if file_hash:
            by_file.setdefault(file_hash, []).append(index)
        if cells_hash:
            by_cells.setdefault(cells_hash, []).append(index)
        if row["parse_status"] != "ok":
            print(f"inventory.py: index {index}: {row['parse_status']}", file=sys.stderr)
    withheld = withhold_local_helpers(rows, stems)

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
    print(f"inventory.py: {len(rows)} notebooks; wrote {args.outdir / 'inventory.csv'} and "
          f"{args.outdir / 'inventory-summary.md'}", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # no message or traceback: either could name a notebook
        lines = [f.lineno for f in traceback.extract_tb(error.__traceback__)
                 if f.filename == __file__]
        sys.exit(f"inventory.py: stopped by {type(error).__name__} at line "
                 f"{lines[-1] if lines else '?'}; details are withheld because they could "
                 "name a notebook")
