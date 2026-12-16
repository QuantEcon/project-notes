#!/usr/bin/env python3
"""Gathers S2's measurements into the results (criteria.md, sections 4 and 5).

Standard library only. Reads the run records of build.py, the checker's output,
the inventory and the corpus A inputs, and writes results.csv (one row per legacy
notebook, keyed by index) and results-tables.md (the tables results.md quotes).
It prints nothing about a notebook but its index, and reads the inputs only to
match a log line's image URL to the notebook that holds it, by script.

  results.py RUNS CHECKS EXTRA INPUTS OUTDIR

RUNS holds build.py's records: F-, A- and B-TOOL-N.json, -size.json, -discarded.json,
and A- and B-TOOL.log, the logs the last timed runs kept. CHECKS holds r0/, r1/, r2/
and r3/ (the checker as committed, after rounds 1 and 2 of the phase 1 review, and
after the first review of the results), each with
chk-LABEL.json and c-LABEL.json from check.js (LABEL myst for
the MyST corpus A site, quarto-x for the Quarto build without the notebooks that
stop it), and failed.json from the reference. EXTRA is a JSON file with the
Quarto build without those notebooks (its run record and size) and the
single-notebook Quarto builds. INPUTS is the corpus A input folder.
"""
import csv
import importlib.util
import json
import re
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODES = ["B1", "B2", "M1", "M2", "M3", "D1", "D2", "D3", "O1", "O2", "O3", "O4", "O5", "L1", "L2", "L3", "L4"]
DUPLICATES = {78: 10, 88: 12}          # identical files, counted once under the lower index
LANGS = ("python", "julia", "matlab", "r")
LABEL = {"myst": "myst", "quarto": "quarto-x"}
T_LINE_S, MEM_LINE, FILES_LINE, FILE_LINE, P_LINE = 600, 16 * 10**9, 100_000, 100 * 2**20, 10**9
# build.py's log count as first committed, after each correction, and now.
# The first correction was made in 9f3ddf7; 9625018, loaded here, counts as it does.
LOG_VERSIONS = (("4b7807e", "as first committed (4b7807e)"), ("9625018", "after the first correction (9625018)"),
                ("73083ec", "after the second correction (73083ec)"),
                ("a950622", "after review round 2, F1 (a950622)"),
                ("HEAD", "after the confirming review of F1 (df747bb), as reported"))
# The checker as first committed, after rounds 1 and 2 of the phase 1 review, and
# after the first review of the results.
STATES = (("r0", "as committed (4b7807e)"), ("r1", "after review round 1 (2eced5e)"),
          ("r2", "after review round 2 (2387d5f)"), ("r3", "after the first review of the results (88945ad), as reported"))
FINAL = "r3"
ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build_versions():
    out = {}
    tmp = Path(tempfile.mkdtemp())
    for rev, _ in LOG_VERSIONS:
        if rev == "HEAD":
            out[rev] = load_module(HERE / "build.py", "build_head")
            continue
        text = subprocess.run(["git", "show", f"{rev}:research/2026-12-13-renderer-comparison/s2/build.py"],
                              cwd=HERE, capture_output=True, text=True, check=True).stdout
        (tmp / f"build_{rev}.py").write_text(text)
        out[rev] = load_module(tmp / f"build_{rev}.py", f"build_{rev}")
    return out


def inventory():
    rows = list(csv.DictReader(open(HERE.parent / "inventory.csv", encoding="utf-8")))
    return {int(r["index"]): r["language"] for r in rows}


def runs(dirpath, label, tool):
    return [json.loads((dirpath / f"{label}-{tool}-{i}.json").read_text())
            for i in (1, 2, 3) if (dirpath / f"{label}-{tool}-{i}.json").exists()]


def median(xs):
    return statistics.median(xs) if xs else None


def image_urls(log):
    """MyST's error lines for remote images it could not download: (lines, distinct URLs)."""
    urls = [m.group(1) for raw in re.split(r"\r\n|\r|\n", log) for line in [ANSI.sub("", raw)]
            if line.startswith("⛔") for m in [re.search(r'Error saving image "([^"]+)"', line)] if m]
    return len(urls), len(set(urls))


def image_errors_by_url(log, inputs, known):
    """MyST's error lines for remote images it could not download name a hash and
    the URL, not the notebook: each is matched to the notebooks whose JSON holds
    the URL, by script, and counted under the lowest such index. Returns
    ({stem: count}, unmatched)."""
    err = re.compile(r"^⛔")  # as build.py counts MyST's error lines
    texts = {p.stem: p.read_text(encoding="utf-8", errors="replace") for p in Path(inputs).glob("[0-9][0-9][0-9].ipynb")}
    per, unmatched = {}, 0
    for raw in re.split(r"\r\n|\r|\n", log):
        line = ANSI.sub("", raw)
        if not err.match(line) or [s for s in re.findall(r"(?<![\w-])([\w-]+)\.ipynb", line) if s in known]:
            continue
        urls = re.findall(r"https?://[^\s'\"<>)]+", line)
        if not urls:
            continue
        hits = {s for u in urls for c in (u, u.rstrip(".,;:")) for s, t in texts.items() if c in t}
        if hits:
            s = min(hits)
            per[s] = per.get(s, 0) + 1
        else:
            unmatched += 1
    return per, unmatched


def main():
    runs_dir, checks_dir, extra_path, inputs, outdir = map(Path, sys.argv[1:6])
    outdir.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(HERE))
    from classify import classify, CLASSES, ACTIVE
    lang = inventory()
    extra = json.loads(extra_path.read_text())
    bv = build_versions()
    known_a = [f"{i:03d}" for i in range(1, 113)] + ["plain-control", "active-control"]
    chk = {w: {t: json.loads((checks_dir / w / f"chk-{LABEL[t]}.json").read_text()) for t in LABEL} for w, _ in STATES}
    cdata = {w: {t: json.loads((checks_dir / w / f"c-{LABEL[t]}.json").read_text()) for t in LABEL} for w, _ in STATES}
    by_stem = {w: {t: {r["stem"]: r for r in chk[w][t]["results"]} for t in LABEL} for w, _ in STATES}
    ref_failed = sorted(int(s) for s in json.loads((checks_dir / "failed.json").read_text()) if s.isdigit())
    viol = {t: classify({r["stem"]: r["violations"] for r in chk[FINAL][t]["results"]},
                        cdata[FINAL][t]["sites"]["policy"]["violations"]["listing"],
                        cdata[FINAL][t]["sites"]["policy"]["violations"]["search"]) for t in LABEL}
    log_a = {t: (runs_dir / f"A-{t}.log").read_text(encoding="utf-8") for t in LABEL}
    # Per-notebook log counts come from the build the checker read: for Quarto, the
    # build without the notebooks that stop it (its last timed run's log, AX-quarto.log).
    log_ax = runs_dir / "AX-quarto.log"
    logs = {"myst": bv["HEAD"].categorise("myst", log_a["myst"], known_a),
            "quarto": bv["HEAD"].categorise("quarto", log_ax.read_text(encoding="utf-8") if log_ax.exists()
                                            else log_a["quarto"], known_a)}
    img_err, img_unmatched = image_errors_by_url(log_a["myst"], inputs, set(known_a))
    quarto_a = runs(runs_dir, "A", "quarto")
    quarto_missing = set(quarto_a[-1]["missing"]) if quarto_a else set()
    stoppers = extra["stoppers"]

    # --- per-notebook rows ---
    rows = []
    for i in range(1, 113):
        s = f"{i:03d}"
        row = {"index": i, "language": lang[i], "active_content": int(i in ACTIVE),
               "same_file_as": DUPLICATES.get(i, ""), "reference_failed": int(i in ref_failed)}
        for t in LABEL:
            r = by_stem[FINAL][t].get(s)
            if t == "quarto":
                row["quarto_page_in_timed_build"] = int(s not in quarto_missing)
                row["quarto_stops_build"] = stoppers.get(s, {}).get("code", "")
            for c in CODES:
                row[f"{t}_{c}"] = r["counts"][c] if r else ""
            pn = logs[t]["per_notebook"].get(s, {"error": 0, "warning": 0})
            row[f"{t}_log_errors"], row[f"{t}_log_warnings"] = pn["error"], pn["warning"]
            if t == "myst":
                row["myst_log_image_download_errors"] = img_err.get(s, 0)
            row[f"{t}_uncaught_errors_both"] = r["errorsBoth"] if r else ""
            row[f"{t}_uncaught_errors_policy_only"] = r["policyOnlyErrors"] if r else ""
            for k in CLASSES:
                row[f"{t}_csp_{k}"] = viol[t].get(s, {}).get(k, "")
        rows.append(row)
    with open(outdir / "results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    md = ["# S2 results: generated tables", "",
          "Written by `results.py` from the run records, the checker's output and the inventory. "
          "Do not edit by hand; [`results.md`](results.md) explains them.", ""]

    # --- T, Z, P ---
    proj = {}
    for t in LABEL:
        F, A, B = (runs(runs_dir, k, t) for k in ("F", "A", "B"))
        size = {k: json.loads((runs_dir / f"{k}-{t}-size.json").read_text())
                if (runs_dir / f"{k}-{t}-size.json").exists() else None for k in ("F", "A", "B")}
        disc = {k: json.loads((runs_dir / f"{k}-discarded.json").read_text())
                if (runs_dir / f"{k}-discarded.json").exists() else [] for k in ("F", "A", "B")}
        ok = lambda rs, n: len(rs) == 3 and all(r["exit"] == 0 and r["pages_missing"] == 0 and r["notebooks"] == n for r in rs)
        failed = not (ok(F, 2) and ok(A, 114) and ok(B, 1002))
        mF, mA, mB = (median([r["wall_s"] for r in rs]) for rs in (F, A, B))
        t_proj = None if None in (mF, mA) else max(mB or 0, mF + (mA - mF) * 1000 / 112)
        peakB = max((r["peak_tree_rss_bytes"] for r in B), default=None)

        def scaled(key):
            if not (size["F"] and size["A"]):
                return None
            v = size["F"][key] + (size["A"][key] - size["F"][key]) * 1000 / 112
            return max(v, size["B"][key]) if size["B"] else v
        proj[t] = {"failed": failed, "t": t_proj, "peakB": peakB, "files": scaled("files"), "bytes": scaled("bytes"),
                   "bytes_no_ipynb": scaled("bytes_without_ipynb"),
                   "largestB": size["B"]["largest_bytes"] if size["B"] else None, "mF": mF, "mA": mA, "mB": mB,
                   "runs": {k: [r["wall_s"] for r in rs] for k, rs in (("F", F), ("A", A), ("B", B))},
                   "peaks": {k: [r["peak_tree_rss_bytes"] for r in rs] for k, rs in (("F", F), ("A", A), ("B", B))},
                   "exits": {k: [r["exit"] for r in rs] for k, rs in (("F", F), ("A", A), ("B", B))},
                   "missing": {k: [r["pages_missing"] for r in rs] for k, rs in (("F", F), ("A", A), ("B", B))},
                   "load": {k: [r.get("load_start") for r in rs] for k, rs in (("F", F), ("A", A), ("B", B))},
                   "killed": {k: sum(1 for r in rs if r.get("killed_at_limit")) for k, rs in (("F", F), ("A", A), ("B", B))},
                   "limit": next((r.get("limit_s") for r in B if r.get("limit_s")), None),
                   "discarded": {k: len([d for d in disc[k] if d["tool"] == t]) for k in disc}, "size": size}
    s_ = lambda x: "n/a" if x is None else f"{x:.1f} s"
    FAILED = "none: the timed builds failed"
    gb = lambda x: "n/a" if x is None else f"{x / 10**9:.3f} GB"
    seq = lambda xs, f: ", ".join(f(x) for x in xs) or "none"
    rowsT = [
        ("Runs, controls only (F)", lambda p: seq(p["runs"]["F"], lambda x: f"{x:.1f}") + " s"),
        ("Runs, corpus A", lambda p: seq(p["runs"]["A"], lambda x: f"{x:.1f}") + " s"),
        ("Runs, corpus B", lambda p: seq(p["runs"]["B"], lambda x: f"{x:.1f}") + " s"),
        ("Exit codes F / A / B", lambda p: " / ".join(seq(p["exits"][k], str) for k in "FAB")),
        ("Pages missing F / A / B", lambda p: " / ".join(seq(p["missing"][k], str) for k in "FAB")),
        ("Load average at the start of each run, F / A / B",
         lambda p: " / ".join(seq([x for x in p["load"][k] if x is not None], lambda x: f"{x:.2f}") for k in "FAB")),
        ("Runs discarded for overlapping load and rerun, F / A / B", lambda p: " / ".join(str(p["discarded"][k]) for k in "FAB")),
        ("Corpus B runs stopped at the time limit", lambda p: f"{p['killed']['B']} of {len(p['runs']['B'])}"
         + (f" (limit {p['limit']:.0f} s)" if p["limit"] else "")),
        ("Medians F / A / B", lambda p: " / ".join(s_(p[k]) for k in ("mF", "mA", "mB"))),
        ("**T:** projected time for 1,000 (line 600 s)", lambda p: FAILED if p["failed"] else s_(p["t"])),
        ("Peak memory, corpus A runs", lambda p: seq(p["peaks"]["A"], lambda x: f"{x / 10**9:.2f}") + " GB"),
        ("Peak memory, corpus B runs", lambda p: seq(p["peaks"]["B"], lambda x: f"{x / 10**9:.2f}") + " GB"),
        ("**T:** highest peak memory of the corpus B runs (line 16 GB)", lambda p: FAILED if p["failed"] else gb(p["peakB"])),
        ("Size F / A / B", lambda p: " / ".join(gb(p["size"][k]["bytes"]) if p["size"][k] else "n/a" for k in "FAB")),
        ("Files F / A / B", lambda p: " / ".join(f"{p['size'][k]['files']:,}" if p["size"][k] else "n/a" for k in "FAB")),
        ("**Z:** projected files (line 100,000)", lambda p: FAILED if p["failed"] else "n/a" if p["files"] is None else f"{p['files']:,.0f}"),
        ("**Z:** largest file in corpus B (line 100 MiB)",
         lambda p: FAILED if p["failed"] else "n/a" if p["largestB"] is None else f"{p['largestB'] / 2**20:.1f} MiB"),
        ("**P:** projected size, with the `.ipynb` copies (line 10^9 bytes)", lambda p: FAILED if p["failed"] else gb(p["bytes"])),
        ("Projected size without the `.ipynb` copies", lambda p: FAILED if p["failed"] else gb(p["bytes_no_ipynb"])),
    ]
    md += ["## Build time and size (T, Z, P)", "",
           "Timed builds as committed: four CPUs, no network, median of three, interleaved, each on a quiet machine. "
           "A failed timed build fails T, Z and P whatever its values.", "",
           "| | MyST | Quarto |", "|---|---|---|"]
    md += [f"| {name} | {f(proj['myst'])} | {f(proj['quarto'])} |" for name, f in rowsT]
    md.append("")
    for t in LABEL:
        for k in ("A", "B"):
            s = proj[t]["size"][k]
            if s and s["files"]:
                md.append(f"- Corpus {k} by kind of file, {t}: " + "; ".join(
                    f"{kk} {v['files']:,} files, {v['bytes'] / 10**6:.1f} MB" for kk, v in sorted(s["by_kind"].items())) + ".")
    md.append("")
    for t in LABEL:
        s = proj[t]["size"]
        if s["F"] and s["A"] and not proj[t]["failed"]:
            kinds = sorted(set(s["A"]["by_kind"]) | set(s["F"]["by_kind"]))
            get = lambda k, kk: s[k]["by_kind"].get(kk, {"bytes": 0})["bytes"]
            md.append(f"- Projected size for 1,000 notebooks by kind, scaling corpus A, {t}: " + "; ".join(
                f"{kk} {(get('F', kk) + (get('A', kk) - get('F', kk)) * 1000 / 112) / 10**9:.3f} GB" for kk in kinds) + ".")
    md.append("")
    for t in LABEL:
        s = proj[t]["size"]
        if s["F"] and s["A"] and not proj[t]["failed"]:
            per = (s["A"]["bytes"] - s["F"]["bytes"]) / 112
            per_x = (s["A"]["bytes_without_ipynb"] - s["F"]["bytes_without_ipynb"]) / 112
            md.append(f"- Notebooks at which the {t} site reaches 10^9 bytes, scaling corpus A: "
                      f"{(10**9 - s['F']['bytes']) / per:,.0f}; without the `.ipynb` copies, "
                      f"{(10**9 - s['F']['bytes_without_ipynb']) / per_x:,.0f}.")
    md.append("")

    # --- Quarto without the notebooks that stop it ---
    qx = extra["quarto_x"]
    md += ["## Quarto without the notebooks that stop its build", "",
           "Not a measurement of T, Z or P, which the failed builds fail; it shows what the build does without "
           f"the notebooks named. Left out: {', '.join(qx['left_out'])}.", ""]
    for name, r in qx["runs"].items():
        md.append(f"- {name}: exit {r['exit']}, {r['wall_s']:.1f} s, peak {r['peak_tree_rss_bytes'] / 10**9:.2f} GB, "
                  f"{r['notebooks']} notebooks, {r['pages_missing']} pages missing, load at start {r['load_start']:.2f}, "
                  f"other build or browser processes during the run {r['foreign_processes']}.")
    AX = runs(runs_dir, "AX", "quarto")
    sz = json.loads((runs_dir / "AX-quarto-size.json").read_text()) if (runs_dir / "AX-quarto-size.json").exists() else qx["size"]
    szF = proj["quarto"]["size"]["F"]
    if AX:
        discAX = json.loads((runs_dir / "AX-discarded.json").read_text()) if (runs_dir / "AX-discarded.json").exists() else []
        n = AX[0]["notebooks"] - 2
        mAX, mF = median([r["wall_s"] for r in AX]), proj["quarto"]["mF"]
        md.append(f"- Timed as committed, three runs on a quiet machine: {', '.join(f'{r[chr(119) + "all_s"]:.1f}' for r in AX)} s; "
                  f"exit codes {', '.join(str(r['exit']) for r in AX)}; pages missing {', '.join(str(r['pages_missing']) for r in AX)}; "
                  f"peaks {', '.join(f'{r[chr(112) + "eak_tree_rss_bytes"] / 10**9:.2f}' for r in AX)} GB; load at start "
                  f"{', '.join(f'{r[chr(108) + "oad_start"]:.2f}' for r in AX)}; runs discarded for load and rerun {len(discAX)}.")
        md.append(f"- Scaled as under T, over its {n} notebooks: F + (median − F) × 1000/{n} = "
                  f"{mF + (mAX - mF) * 1000 / n:.1f} s for 1,000 notebooks (line 600 s); "
                  + (f"size {(szF['bytes'] + (sz['bytes'] - szF['bytes']) * 1000 / n) / 10**9:.3f} GB, without the `.ipynb` copies "
                     f"{(szF['bytes_without_ipynb'] + (sz['bytes_without_ipynb'] - szF['bytes_without_ipynb']) * 1000 / n) / 10**9:.3f} GB "
                     f"(line 10^9 bytes); files {szF['files'] + (sz['files'] - szF['files']) * 1000 / n:,.0f}; it reaches 10^9 bytes at "
                     f"{(10**9 - szF['bytes']) / ((sz['bytes'] - szF['bytes']) / n):,.0f} notebooks, and at "
                     f"{(10**9 - szF['bytes_without_ipynb']) / ((sz['bytes_without_ipynb'] - szF['bytes_without_ipynb']) / n):,.0f} without the copies."
                     if szF else ""))
    md.append(f"- Size: {sz['bytes'] / 10**9:.3f} GB in {sz['files']:,} files, largest {sz['largest_bytes'] / 2**20:.1f} MiB; "
              f"without the `.ipynb` copies {sz['bytes_without_ipynb'] / 10**9:.3f} GB. By kind: " + "; ".join(
                  f"{k} {v['files']:,} files, {v['bytes'] / 10**6:.1f} MB" for k, v in sorted(sz["by_kind"].items())) + ".")
    md.append("")
    md += ["The notebooks that stop Quarto's build, each rendered alone with the same configuration (untimed):", ""]
    for s, d in sorted(stoppers.items()):
        md.append(f"- {s}: {d['what']}")
    md.append("")

    # --- R: faults ---
    counted = [i for i in range(1, 113) if i not in DUPLICATES]

    def tally(w, t, c, pick=lambda i: True):
        vals = [by_stem[w][t][f"{i:03d}"]["counts"][c] for i in counted if pick(i) and f"{i:03d}" in by_stem[w][t]]
        return sum(1 for v in vals if v), sum(vals)
    md += ["## Faults (R), corpus A, under the reference policy", "",
           f"Over the {len(counted)} distinct legacy notebooks (78 and 88 counted under 10 and 12): notebooks affected, "
           "then instances. MyST: the corpus A site as built by the timed runs. Quarto: the build without the "
           "notebooks that stop it, where those notebooks have no page (B1).", "",
           "| Code | MyST notebooks | MyST instances | Quarto notebooks | Quarto instances |", "|---|---|---|---|---|"]
    tot = {}
    for c in CODES:
        cells = []
        for t in LABEL:
            tot[(t, c)] = tally(FINAL, t, c)
            cells += [str(tot[(t, c)][0]), str(tot[(t, c)][1])]
        md.append(f"| {c} | " + " | ".join(cells) + " |")
    md.append("")
    paged = [i for i in counted if not by_stem[FINAL]["quarto"][f"{i:03d}"]["counts"]["B1"]]
    gone = [i for i in counted if i not in paged]
    md += [f"- Quarto's counts cover the {len(paged)} notebooks with a page in that build. Of the "
           f"{len(gone)} left out, {' and '.join(f'{i:03d}' for i in gone if i in ACTIVE) or 'none'} hold active "
           "content, so Quarto's O4 and O5 there are probably understated.",
           f"- Quarto's failed corpus A build itself, under B1 as defined (a build that exits non-zero gives every "
           f"notebook B1): B1 {len(counted)} / {len(counted)}.", ""]
    md += ["By kernel language: notebooks affected / instances.", "",
           "| Code | " + " | ".join(f"MyST {l}" for l in LANGS) + " | " + " | ".join(f"Quarto {l}" for l in LANGS) + " |",
           "|---|" + "---|" * 8]
    for c in CODES:
        cells = [f"{a} / {b}" for t in LABEL for l in LANGS for a, b in [tally(FINAL, t, c, lambda i, l=l: lang[i] == l)]]
        md.append(f"| {c} | " + " | ".join(cells) + " |")
    md.append("")
    md += ["Before and after the checker fixes of the two rounds of the phase 1 review and of the first review of "
           "the results, on the same builds: "
           "notebooks affected / instances. " + "; ".join(f"{w}: the checker {name}" for w, name in STATES) + ".", "",
           "| Code | " + " | ".join(f"{T} {w}" for T in ("MyST", "Quarto") for w, _ in STATES) + " |",
           "|---|" + "---|" * (2 * len(STATES))]
    for c in CODES:
        cells = [f"{a} / {b}" for t in LABEL for w, _ in STATES for a, b in [tally(w, t, c)]]
        md.append(f"| {c} | " + " | ".join(cells) + " |")
    md.append("")
    for w, _ in STATES:
        for t in LABEL:
            rs = [by_stem[w][t][f"{i:03d}"] for i in counted if f"{i:03d}" in by_stem[w][t]]
            extra_s = (f"; kept apart as offline: {sum(r.get('offlineErrors', 0) for r in rs)} errors on "
                       f"{sum(1 for r in rs if r.get('offlineErrors'))} notebooks") if w == "r0" else \
                (f"; template scripts from another origin with no local copy on {sum(1 for r in rs if r.get('uncoveredScripts'))} notebooks"
                 + (" (" + ", ".join(r["stem"] for r in rs if r.get("uncoveredScripts")) + ")" if any(r.get("uncoveredScripts") for r in rs) else ""))
            md.append(f"- {t}, {w}: uncaught errors with and without the policy (B2) {sum(r['errorsBoth'] for r in rs)} on "
                      f"{sum(1 for r in rs if r['errorsBoth'])} notebooks; only under the policy (C) "
                      f"{sum(r['policyOnlyErrors'] for r in rs)} on {sum(1 for r in rs if r['policyOnlyErrors'])} notebooks{extra_s}.")
    md.append("")
    md += ["On the controls (the tools' own faults, apart from the legacy notebooks), after the fixes:", ""]
    for t in LABEL:
        for s in ("plain-control", "active-control"):
            r = by_stem[FINAL][t][s]
            md.append(f"- {t}, {s}: " + (", ".join(f"{c} {n}" for c, n in r["counts"].items() if n) or "none") + ".")
    md.append("")
    md += [f"Reference pages that failed: {', '.join(map(str, ref_failed)) or 'none'}.", ""]

    # --- logs ---
    md += ["## Build logs (R), counted by script", "",
           "Error and warning lines in the log each last timed run kept, by the five versions of `build.py`'s count. "
           "The four corrections change how lines are counted, not the builds. A Quarto corpus B run stopped at the "
           "time limit leaves the log written until then.", "",
           "| Log | Count | MyST errors | MyST warnings | MyST notebooks with a line | Quarto errors | Quarto warnings | Quarto notebooks with a line |",
           "|---|---|---|---|---|---|---|---|"]
    for label in ("A", "AX", "B"):
        texts = {t: (runs_dir / f"{label}-{t}.log").read_text(encoding="utf-8") if (runs_dir / f"{label}-{t}.log").exists()
                 else None for t in LABEL}
        if label == "AX" and texts["quarto"] is None:
            continue
        stems = known_a if label != "B" else [f"c{k:04d}" for k in range(1, 1001)] + ["plain-control", "active-control"]
        for rev, name in LOG_VERSIONS:
            cells = []
            for t in LABEL:
                if texts[t] is None:
                    cells += ["n/a"] * 3
                    continue
                n = bv[rev].categorise(t, texts[t], stems)
                cells += [str(n["error"]), str(n["warning"]), str(len(n["per_notebook"]))]
            what = {"A": "corpus A", "AX": "corpus A without 008, 098, 104 (Quarto only)", "B": "corpus B"}[label]
            md.append(f"| {what} | {name} | " + " | ".join(cells) + " |")
    md.append("")
    md.append(f"MyST's error lines for remote images it could not download (the builds have no network) name a hash and "
              f"the URL, not the notebook, so the count per notebook misses them. Matched to notebooks by URL, by script: "
              f"{sum(img_err.values())} lines on {len(img_err)} notebooks ({', '.join(f'{s}: {n}' for s, n in sorted(img_err.items()))}); "
              f"{img_unmatched} lines matched no notebook. `results.csv` gives them per notebook apart from the count. "
              f"The lines name {image_urls(log_a['myst'])[1]} distinct URLs in corpus A, and corpus B's "
              f"{image_urls((runs_dir / 'B-myst.log').read_text(encoding='utf-8'))[0]} such lines name "
              f"{image_urls((runs_dir / 'B-myst.log').read_text(encoding='utf-8'))[1]}; "
              "a build with network would save each image it can fetch into the site.")
    md.append("")

    # --- C ---
    md += ["## Content security policy (C), corpus A sites, under the reference policy", ""]
    for t in LABEL:
        v = viol[t]
        cd = cdata[FINAL][t]
        legacy = [f"{i:03d}" for i in range(1, 113)]
        base = ("plain-control", "listing", "search")
        md.append(f"- **{t}:** functional checks " + ", ".join(f"{k} {'pass' if ok else 'FAIL'}" for k, ok in cd["checks"].items())
                  + f" (open site: listing reaches {len(cd['sites']['open']['listing'])}, search finds "
                  f"{len(cd['sites']['open']['search'])}; under the policy: {len(cd['sites']['policy']['listing'])} and "
                  f"{len(cd['sites']['policy']['search'])}). Tool violations on {sum(1 for c in v.values() if c['tool'])} pages "
                  f"({sum(c['tool'] for c in v.values())} in all; baseline pages "
                  + ", ".join(f"{b} {v.get(b, {}).get('tool', 0)}" for b in base)
                  + f"). Tool violations triggered by content on {sum(1 for c in v.values() if c['tool_content'])} pages "
                  f"({sum(c['tool_content'] for c in v.values())}). Notebook violations on "
                  f"{sum(1 for s in legacy if v.get(s, {}).get('notebook'))} legacy pages "
                  f"({sum(v.get(s, {}).get('notebook', 0) for s in legacy)}). Unattributed on "
                  f"{sum(1 for c in v.values() if c['unattributed'])} pages ({sum(c['unattributed'] for c in v.values())}).")
    md.append("")
    for t in LABEL:
        kinds = {}
        pages = [(r["stem"], r["violations"]) for r in chk[FINAL][t]["results"]]
        pv = cdata[FINAL][t]["sites"]["policy"]["violations"]
        pages += [("listing", pv["listing"]), ("search", pv["search"])]
        for stem, vs in pages:
            for x in vs:
                place = {True: "content", False: "template", "unknown": "unknown"}[x["inContent"]]
                kinds.setdefault((x["directive"], x["blocked"], place), set()).add(stem)
        md += [f"Violations by directive, category of the blocked source and place, {t}: pages.", ""]
        md += [f"- {k[0]}, {k[1]}, {k[2]}: {len(s)}" for k, s in sorted(kinds.items())] or ["- none"]
        md.append("")

    # --- hard lines ---
    def hard(t):
        p = proj[t]
        rr = [by_stem[FINAL][t].get(f"{i:03d}") for i in range(1, 113)]
        pages = not p["failed"] and all(r and r["counts"]["B1"] == 0 for r in rr)
        c_tool = sum(c["tool"] for c in viol[t].values())
        c_ok = all(cdata[FINAL][t]["checks"].values()) and c_tool == 0
        T_ok = not p["failed"] and p["t"] is not None and p["t"] <= T_LINE_S and p["peakB"] is not None and p["peakB"] <= MEM_LINE
        Z_ok = not p["failed"] and p["files"] is not None and p["files"] <= FILES_LINE and p["largestB"] is not None and p["largestB"] <= FILE_LINE
        P_ok = not p["failed"] and p["bytes"] is not None and p["bytes"] <= P_LINE
        if p["failed"]:
            why = "; ".join(f"corpus {k}: exit {', '.join(map(str, p['exits'][k]))}, pages missing {', '.join(map(str, p['missing'][k]))}"
                            + (f", {p['killed'][k]} stopped at the {p['limit']:.0f} s limit" if k == "B" and p["killed"]["B"] else "")
                            for k in "FAB" if any(e != 0 for e in p["exits"][k]) or any(p["missing"][k]))
            fail = f"the timed builds failed ({why})"
            return {"R": (False, fail), "T": (False, fail), "Z": (False, fail), "P": (False, fail),
                    "C": (c_ok, f"{c_tool} tool violations, measured on the build without the notebooks that stop it; "
                          "functional checks " + ("all pass" if all(cdata[FINAL][t]["checks"].values()) else "not all pass"))}
        return {
            "R": (pages, "every build exits 0 with a page for every notebook" if pages else "a timed build failed: not every notebook has a page"),
            "T": (T_ok, f"{s_(p['t'])} (margin {s_(T_LINE_S - p['t']) if p['t'] is not None else 'n/a'}); peak {gb(p['peakB'])}"
                  + (" (margin " + gb(MEM_LINE - p["peakB"]) + ")" if p["peakB"] is not None else "") + ("; build failed" if p["failed"] else "")),
            "Z": (Z_ok, ("n/a" if p["files"] is None else f"{p['files']:,.0f} files (margin {FILES_LINE - p['files']:,.0f})")
                  + ("; largest n/a" if p["largestB"] is None else f"; largest {p['largestB'] / 2**20:.1f} MiB (margin {(FILE_LINE - p['largestB']) / 2**20:.1f} MiB)")
                  + ("; build failed" if p["failed"] else "")),
            "P": (P_ok, f"{gb(p['bytes'])} (margin {gb(P_LINE - p['bytes']) if p['bytes'] is not None else 'n/a'})" + ("; build failed" if p["failed"] else "")),
            "C": (c_ok, f"{c_tool} tool violations; functional checks " + ("all pass" if all(cdata[FINAL][t]['checks'].values()) else "not all pass")),
        }
    hl = {t: hard(t) for t in LABEL}
    md += ["## Hard lines", "", "| Line | MyST | Quarto |", "|---|---|---|"]
    for k in ("R", "T", "Z", "P", "C"):
        md.append(f"| {k} | " + " | ".join(f"{'met' if hl[t][k][0] else '**not met**'}: {hl[t][k][1]}" for t in LABEL) + " |")
    md.append("")
    (outdir / "results-tables.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("rows", len(rows), "hard lines", json.dumps({t: {k: v[0] for k, v in hl[t].items()} for t in LABEL}))


if __name__ == "__main__":
    main()
