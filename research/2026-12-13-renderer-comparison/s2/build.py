#!/usr/bin/env python3
"""Builds, times and measures the S2 sites (criteria.md, sections 2 and 4).

Standard library only. It never prints a notebook's text or a build log line:
only exit codes, times, sizes and counts. Paths to the tools come from the
environment (see TOOLS below); S2_RUN_LIMIT sets a wall-clock limit for one
build, in seconds (see LIMIT_S).

  build.py prepare TOOL INPUTS SITE      copy notebooks and configuration into SITE
  build.py run TOOL SITE OUT.json        clean, then build once, timed (T)
  build.py timed LABEL OUTDIR TOOL:SITE...  three runs of each, interleaved, on a quiet machine
  build.py measure TOOL SITE OUT.json    size, files, largest file, by kind (Z, P)
  build.py reference INPUTS OUT          nbconvert each notebook (the reference)
  build.py mathjax NPM_DIR OUT           assemble MathJax 4 for Quarto to serve itself
  build.py listing SITE                  write MyST's listing page (index.md)
  build.py logcount TOOL SITE OUT.json   recount the log a run kept, by script
"""
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = {
    "myst": os.environ.get("S2_MYST", "myst"),            # mystmd 1.15.0
    "quarto": os.environ.get("S2_QUARTO", "quarto"),      # Quarto 1.11.9
    "jupyter": os.environ.get("S2_JUPYTER", "jupyter"),   # nbconvert 7.18.0
    "theme": os.environ.get("S2_THEME", ""),              # the manual theme's built bundle
    "mathjax": os.environ.get("S2_QUARTO_MATHJAX", ""),   # output of `build.py mathjax`
    "mathjax2": os.environ.get("S2_MATHJAX2", ""),        # the npm package mathjax@2.7.7
    # The Python Quarto uses (rule 3): one with no Jupyter, so that no kernel can be
    # found. Quarto's own venv no longer holds ipykernel or a kernelspec, and is never used.
    "quarto_python": os.environ.get("S2_QUARTO_PYTHON", "/usr/local/bin/python3"),
}
CPUS = "0-3"  # four CPUs for every timed build (criterion T)
NO_NETWORK = ["unshare", "-n", sys.executable, "-I", str(HERE / "lo-up-exec.py")]
# A wall-clock limit for one build, in seconds; 0 means none. A build still running
# at the limit is killed with its whole process tree and recorded as killed. Like
# any failed build it fails T, Z and P; the limit only stops a build that would
# otherwise not end. It is a measurement guard, not a tool setting.
LIMIT_S = float(os.environ.get("S2_RUN_LIMIT", "0"))


def notebooks(folder):
    return sorted(p for p in Path(folder).iterdir() if p.suffix == ".ipynb")


def listing(site):
    """MyST's listing: an index page linking every notebook; an empty link text
    takes the page's title. The two controls come first."""
    site = Path(site)
    stems = [p.stem for p in notebooks(site)]
    order = [s for s in ("plain-control", "active-control") if s in stems] + \
        [s for s in stems if s not in ("plain-control", "active-control")]
    lines = ["# Notebooks", ""] + [f"- [](./{s}.ipynb)" for s in order]
    (site / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def prepare(tool, inputs, site):
    site = Path(site)
    site.mkdir(parents=True, exist_ok=False)
    for nb in notebooks(inputs):
        shutil.copyfile(nb, site / nb.name)
    conf = HERE / "sites" / tool
    if tool == "myst":
        text = (conf / "myst.yml").read_text(encoding="utf-8")
        (site / "myst.yml").write_text(text.replace("THEME_DIR", TOOLS["theme"]), encoding="utf-8")
    else:
        for name in ("_quarto.yml", "index.qmd"):
            shutil.copyfile(conf / name, site / name)
        shutil.copytree(TOOLS["mathjax"], site / "mathjax")


def clean(tool, site):
    """What each tool's build writes, removed before every run (criterion T)."""
    site = Path(site)
    if tool == "quarto":
        for name in ("_site", ".quarto", "_freeze"):
            shutil.rmtree(site / name, ignore_errors=True)
    else:
        build = site / "_build"
        if build.exists():
            for p in build.iterdir():
                if p.name != "templates":
                    shutil.rmtree(p) if p.is_dir() else p.unlink()
        index = site / "index.md"
        if index.exists():
            index.unlink()


def command(tool):
    if tool == "myst":
        return ["sh", "-c", f'"{sys.executable}" -I "{HERE / "build.py"}" listing . && "{TOOLS["myst"]}" build --html']
    return [TOOLS["quarto"], "render"]


# Processes of the kind a build or a page check runs. Another such process, or
# load, during a timed run means the run overlapped other work.
TOOL_COMM = re.compile(r"^(node|myst|quarto|deno|pandoc|chrome|chromium|headless_shell|esbuild)$")


def processes():
    """pid -> (command name, state, parent pid, resident bytes), from /proc."""
    out = {}
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            with open(f"/proc/{d}/stat") as f:
                text = f.read()
            comm = text[text.index("(") + 1:text.rindex(")")]
            fields = text[text.rindex(")") + 2:].split()
            out[int(d)] = (comm, fields[0], int(fields[1]), int(fields[21]) * os.sysconf("SC_PAGE_SIZE"))
        except (OSError, IndexError, ValueError):
            pass
    return out


def tree(procs, root_pid):
    children = {}
    for pid, (_, _, ppid, _) in procs.items():
        children.setdefault(ppid, []).append(pid)
    seen, stack = set(), [root_pid]
    while stack:
        pid = stack.pop()
        seen.add(pid)
        stack.extend(children.get(pid, []))
    return seen


def tree_rss(root_pid, procs=None):
    """Summed resident set size, in bytes, of a process and all its descendants."""
    procs = procs if procs is not None else processes()
    return sum(procs[p][3] for p in tree(procs, root_pid) if p in procs)


def foreign_tools(procs, mine):
    """Running build or browser processes outside the given process tree."""
    return {p for p, (comm, state, _, _) in procs.items()
            if p not in mine and state != "Z" and TOOL_COMM.match(comm)}


def load1():
    return float(Path("/proc/loadavg").read_text().split()[0])


def wait_quiet(limit=0.5):
    """Waits until the 1-minute load average is below `limit` and no build or
    browser process runs; returns the load average then."""
    while True:
        la = load1()
        if la < limit and not foreign_tools(processes(), {os.getpid()}):
            return la
        time.sleep(5)


ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
PROGRESS = re.compile(r"^\s*\[\s*\d+/\d+\]\s+(\S+?)(\.ipynb)?\s*$")
LEVELS = {
    # (error, warning), matched at the start of a line once ANSI codes are removed.
    "myst": (re.compile(r"^⛔"), re.compile(r"^⚠")),
    "quarto": (re.compile(r"^ERROR\b|^\[ERROR\]"), re.compile(r"^(WARN|WARNING)\b|^\[WARNING\]")),
}


def categorise(tool, log, stems):
    """Counts of error and warning lines, in all and per notebook, parsed by script.

    The log is split at line feeds and carriage returns (Quarto starts its progress
    lines with one), and ANSI codes are removed (Quarto colours its WARN lines even
    in a pipe). Only a line that starts with the tool's marker counts: for MyST, ⛔
    for an error and ⚠ for a warning, so that its indented continuation lines, which
    can echo a notebook's TeX, are not counted; for Quarto, ERROR or [ERROR], and
    WARN, WARNING or [WARNING]. A line that names a notebook counts for it, for both
    tools. A Quarto line that names none counts for the notebook of the latest
    "[ n/N] STEM.ipynb" progress line; after a progress line for any other file, such
    as the listing page, or before the first, it counts for the build only."""
    err, warn = LEVELS[tool]
    counts = {"error": 0, "warning": 0, "per_notebook": {}}
    known = set(stems)
    current = None
    for raw in re.split(r"\r\n|\r|\n", log):
        line = ANSI.sub("", raw)
        progress = PROGRESS.match(line)
        if progress:
            current = progress.group(1) if progress.group(2) and progress.group(1) in known else None
            continue
        kind = "error" if err.match(line) else "warning" if warn.match(line) else None
        if not kind:
            continue
        counts[kind] += 1
        named = next((n for n in re.findall(r"(?<![\w-])([\w-]+)\.ipynb", line) if n in known), None)
        hit = named if tool == "myst" else (named or current)
        if hit:
            counts["per_notebook"].setdefault(hit, {"error": 0, "warning": 0})[kind] += 1
    return counts


def run(tool, site, out):
    site = Path(site).resolve()
    clean(tool, site)
    timefile = site.parent / f".{site.name}.time"
    cmd = ["/usr/bin/time", "-v", "-o", str(timefile), "taskset", "-c", CPUS] + NO_NETWORK + command(tool)
    peak, done, foreign, killed = [0], threading.Event(), set(), [False]
    load_start = load1()
    start = time.monotonic()
    env = dict(os.environ, QUARTO_PYTHON=TOOLS["quarto_python"]) if tool == "quarto" else None
    # With a limit, the build gets its own process group, so that it can be killed whole.
    proc = subprocess.Popen(cmd, cwd=site, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env,
                            start_new_session=bool(LIMIT_S))

    def sample():
        while not done.is_set():
            procs = processes()
            mine = tree(procs, proc.pid) | {os.getpid()}
            peak[0] = max(peak[0], sum(procs[p][3] for p in mine if p in procs))
            foreign.update(foreign_tools(procs, mine))
            if LIMIT_S and not killed[0] and time.monotonic() - start > LIMIT_S:
                killed[0] = True
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                for p in tree(procs, proc.pid):
                    try:
                        os.kill(p, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
            time.sleep(0.1)
    sampler = threading.Thread(target=sample)
    sampler.start()
    log = proc.communicate()[0].decode("utf-8", "replace")
    done.set()
    sampler.join()
    wall = time.monotonic() - start
    tv = timefile.read_text() if timefile.exists() else ""
    timefile.unlink(missing_ok=True)

    def field(name):
        m = re.search(rf"{re.escape(name)}: (.+)", tv)
        return m.group(1).strip() if m else None
    stems = [p.stem for p in notebooks(site)]
    result = {
        "tool": tool, "notebooks": len(stems), "exit": proc.returncode, "wall_s": round(wall, 2),
        "time_elapsed": field("Elapsed (wall clock) time (h:mm:ss or m:ss)"),
        "time_max_rss_kb": field("Maximum resident set size (kbytes)"),
        "peak_tree_rss_bytes": peak[0], "log_lines": len(log.splitlines()),
        "load_start": load_start, "load_end": load1(), "foreign_processes": len(foreign),
        "limit_s": LIMIT_S or None, "killed_at_limit": killed[0],
        "log": categorise(tool, log, stems),
    }
    deploy = site / ("_site" if tool == "quarto" else "_build/html")
    missing = [s for s in stems if not page_exists(tool, deploy, s)]
    result["pages_missing"] = len(missing)
    result["missing"] = missing
    Path(out).write_text(json.dumps(result, indent=1) + "\n")
    # A log is kept beside the site for counting only; it is never printed.
    (site.parent / f"{site.name}.log").write_text(log, encoding="utf-8")
    print(f"{tool} exit={proc.returncode} wall={wall:.1f}s peak={peak[0] / 2**30:.2f}GiB "
          f"missing={len(missing)} errors={result['log']['error']} warnings={result['log']['warning']} "
          f"load={load_start:.2f} foreign={len(foreign)}" + (" killed-at-limit" if killed[0] else ""))
    return result


def timed(label, outdir, *tool_sites):
    """Three timed runs of each TOOL:SITE, interleaved (run 1 of each, then run 2
    of each, and so on). Before each run, waits until the 1-minute load average is
    below 0.5 and no other build or browser process runs; a run during which one
    did is discarded, recorded, and run again."""
    outdir = Path(outdir)
    pairs = [ts.split(":", 1) for ts in tool_sites]
    discarded = []
    for i in (1, 2, 3):
        for tool, site in pairs:
            while True:
                la = wait_quiet()
                out = outdir / f"{label}-{tool}-{i}.json"
                result = run(tool, site, out)
                if result["foreign_processes"] == 0:
                    break
                discarded.append({"tool": tool, "run": i, "load_start": la,
                                  "foreign_processes": result["foreign_processes"]})
                print(f"discarded {tool} run {i}: other build or browser processes ran")
    (outdir / f"{label}-discarded.json").write_text(json.dumps(discarded, indent=1) + "\n")


def page_exists(tool, deploy, stem):
    return (deploy / stem / "index.html").is_file() if tool == "myst" else (deploy / f"{stem}.html").is_file()


KINDS = {"html": {".html"}, "json": {".json"}, "js": {".js", ".mjs"}, "css": {".css"},
         "image": {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".ico"},
         "font": {".woff", ".woff2", ".ttf", ".otf", ".eot"}, "ipynb": {".ipynb"}}


def measure(tool, site, out):
    deploy = Path(site) / ("_site" if tool == "quarto" else "_build/html")
    total = files = largest = 0
    by_kind = {}
    for p in deploy.rglob("*"):
        if p.is_file() and not p.is_symlink():
            size = p.stat().st_size
            total += size
            files += 1
            largest = max(largest, size)
            kind = next((k for k, exts in KINDS.items() if p.suffix.lower() in exts), "other")
            k = by_kind.setdefault(kind, {"files": 0, "bytes": 0})
            k["files"] += 1
            k["bytes"] += size
    ipynb = by_kind.get("ipynb", {"files": 0, "bytes": 0})
    result = {"tool": tool, "bytes": total, "files": files, "largest_bytes": largest,
              "bytes_without_ipynb": total - ipynb["bytes"], "files_without_ipynb": files - ipynb["files"],
              "by_kind": by_kind}
    Path(out).write_text(json.dumps(result, indent=1) + "\n")
    print(f"{tool} bytes={total} files={files} largest={largest}")


def reference(inputs, out):
    """Each notebook with nbconvert's lab template; MathJax 2.7.7 is served from
    the folder (mathjax2/, a copy of the npm package mathjax@2.7.7)."""
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    if not (out / "mathjax2").exists():
        (out / "mathjax2").symlink_to(TOOLS["mathjax2"])
    url = "mathjax2/MathJax.js?config=TeX-AMS_CHTML-full,Safe"
    failed = []

    def one(nb):
        cmd = NO_NETWORK + [TOOLS["jupyter"], "nbconvert", "--to", "html", "--template", "lab",
                            f"--HTMLExporter.mathjax_url={url}", "--output-dir", str(out), str(nb)]
        r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if r.returncode != 0 or not (out / f"{nb.stem}.html").is_file():
            failed.append(nb.stem)
    nbs = notebooks(inputs)
    threads = []
    for i in range(0, len(nbs), 4):
        threads = [threading.Thread(target=one, args=(nb,)) for nb in nbs[i:i + 4]]
        [t.start() for t in threads]
        [t.join() for t in threads]
    (out / "failed.json").write_text(json.dumps(sorted(failed)) + "\n")
    print(f"reference pages={len(nbs) - len(failed)} failed={len(failed)}")


def mathjax(npm_dir, out):
    """MathJax 4 as Quarto loads it, served from the site: the tex-chtml component
    and what it loads at run time, and the default font's CHTML files."""
    src, out = Path(npm_dir) / "node_modules", Path(out)
    out.mkdir(parents=True)
    for name in ("tex-chtml.js", "LICENSE", "package.json"):
        shutil.copyfile(src / "mathjax" / name, out / name)
    for name in ("input", "output", "a11y", "sre", "ui"):
        shutil.copytree(src / "mathjax" / name, out / name)
    font = out / "fonts" / "mathjax-newcm-font"
    font.mkdir(parents=True)
    shutil.copytree(src / "@mathjax/mathjax-newcm-font/chtml", font / "chtml")
    for name in ("chtml.js", "package.json"):
        shutil.copyfile(src / "@mathjax/mathjax-newcm-font" / name, font / name)
    (out / "config.js").write_text("window.MathJax = { loader: { paths: { fonts: '[mathjax]/fonts' } } };\n")


def logcount(tool, site, out):
    """Recounts the log `run` kept beside SITE, by script."""
    site = Path(site).resolve()
    log = (site.parent / f"{site.name}.log").read_text(encoding="utf-8")
    result = categorise(tool, log, [p.stem for p in notebooks(site)])
    Path(out).write_text(json.dumps(result, indent=1) + "\n")
    print(f"{tool} errors={result['error']} warnings={result['warning']} notebooks={len(result['per_notebook'])}")


def main():
    cmd, *args = sys.argv[1:]
    {"prepare": prepare, "run": run, "timed": timed, "measure": measure, "reference": reference,
     "mathjax": mathjax, "listing": listing, "logcount": logcount}[cmd](*args)


if __name__ == "__main__":
    main()
