// Fault counts for one notebook: a tool page's model against the reference page's
// model (extract.js) and the notebook's classified outputs (notebook.js), by the
// rules of criteria.md, section 3. Pure functions; check.js gathers the inputs.
'use strict';

const CODES = ['B1', 'B2', 'M1', 'M2', 'M3', 'D1', 'D2', 'D3', 'O1', 'O2', 'O3', 'O4', 'O5', 'L1', 'L2', 'L3', 'L4'];

// --- text --------------------------------------------------------------------

const ANSI = /\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b[@-Z\\-_]|\x1b/g;
// An escape code shown as text: with its escape character (raw, as a symbol or as
// "^["), or a bare colour code such as "[31m".
const ANSI_SHOWN = /(?:\x1b|␛|\^\[)\[[0-9;?]*[ -/]*[@-~]|\[[0-9]{1,3}(?:;[0-9]{1,3})*m|\x1b|␛/g;
function overwrite(line) {
  let out = '';
  for (const seg of line.split('\r')) out = seg + out.slice(seg.length);
  return out;
}
function clean(s) {
  return (s || '').replace(ANSI, '').split('\n').map(overwrite).join('\n');
}
// For containment: ANSI removed, carriage returns applied, all whitespace removed.
const squash = (s) => clean(s).replace(/\s+/g, '');
const count = (s, re) => ((s || '').match(re) || []).length;

function foldTypography(s) {
  return s.replace(/[‘’‚‛′]/g, "'").replace(/[“”„‟″]/g, '"')
    .replace(/[‐-―−]/g, '-').replace(/…/g, '...');
}
// Words: whitespace-separated tokens, those holding TeX characters left to M1-M3,
// each then read as its runs of letters and digits, so that punctuation beside
// maths or around a literal marker (such as "[a](b)") does not hide a word.
function words(s) {
  return foldTypography(clean(s)).split(/\s+/).filter((w) => w && !/[$\\^_{}]/.test(w))
    .flatMap((w) => w.match(/[\p{L}\p{N}\p{M}]+/gu) || []);
}
function missingWords(ref, tool) {
  const have = new Map();
  for (const w of words(tool)) have.set(w, (have.get(w) || 0) + 1);
  let missing = 0;
  for (const w of words(ref)) {
    const n = have.get(w) || 0;
    if (n > 0) have.set(w, n - 1); else missing += 1;
  }
  return missing;
}

// Raw TeX in rendered text, by JupyterLab's removeMath rule (as inventory.py ports
// it), read on rendered text where a source "\\(" shows as "\(". Returns counts by
// delimiter: pairs, plus unpaired openers other than a single "$".
const SPLIT = /(\$\$?|\\(?:begin|end)\{[a-z]*\*?\}|\\[{}$]|[{}]|(?:\n\s*)+|\\[()[\]])/i;
const OPENERS = { $: '$', $$: '$$', '\\(': '\\)', '\\[': '\\]' };
function texCounts(text) {
  const blocks = clean(text).split(SPLIT);
  const counts = { $: 0, $$: 0, '\\(': 0, '\\[': 0, begin: 0 };
  let start = null; let end = null; let last = null; let braces = 0; let kind = null;
  const drop = () => { if (kind !== '$') counts[kind] += 1; };
  for (let i = 1; i < blocks.length; i += 2) {
    const b = blocks[i];
    if (start !== null) {
      if (b === end && !braces) { counts[kind] += 1; start = end = last = null; } else if (b === end) {
        last = i;
      } else if (/\n.*\n/.test(b)) {
        if (last !== null) { i = last; counts[kind] += 1; } else drop();
        start = end = last = null; braces = 0;
      } else if (b === '{') braces += 1;
      else if (b === '}' && braces) braces -= 1;
    } else if (OPENERS[b]) {
      start = i; end = OPENERS[b]; kind = b; braces = 0;
    } else if (b.slice(1, 6) === 'begin') {
      start = i; end = `\\end${b.slice(6)}`; kind = 'begin'; braces = 0;
    }
  }
  if (start !== null) { if (last !== null) counts[kind] += 1; else drop(); }
  return counts;
}
function excess(a, b) {
  let n = 0;
  for (const k of Object.keys(a)) n += Math.max(0, a[k] - (b[k] || 0));
  return n;
}
function markers(text) {
  const t = clean(text);
  return {
    heading: count(t, /#{1,6} /g),
    bold: Math.floor(count(t, /\*\*/g) / 2),
    link: count(t, /\]\(/g),
    tag: count(t, /<[a-zA-Z][a-zA-Z0-9-]*(?=[\s/>])/g),
  };
}

// --- outputs -----------------------------------------------------------------

function refKind(rb) {
  if (!rb) return null;
  if (rb.image || rb.maths || rb.markup) return 'rich';
  return clean(rb.text).trim() ? 'plain' : 'empty';
}
function shows(block, out, removed) {
  if (!block.visible) return null;
  const rich = new Set(out.rich || []);
  const element = (block.image && (rich.has('image') || removed)) || (block.maths && rich.has('maths'))
    || (block.markup && rich.has('markup'));
  if (element) return 'element';
  const p = squash(out.plain);
  if (p && squash(block.text).includes(p)) return 'text';
  return null;
}
function holdsActive(block, out) {
  if (block.active) return true;
  const mine = new Set(out.tokens || []);
  return block.tokens.some((t) => mine.has(t));
}

// Faults in one paired cell's outputs. Returns counts for O1, O3 and O5.
function cellOutputFaults(nbCell, refCell, toolCell, f) {
  const toolText = squash(toolCell.blocks.map((b) => b.text).join('\n'));
  const refBlocks = refCell && refCell.blocks.length === nbCell.outputs.length ? refCell.blocks : null;
  const blocks = toolCell.blocks;
  let ptr = 0;
  const find = (pred) => {
    for (let k = ptr; k < blocks.length; k += 1) if (pred(blocks[k])) { ptr = k + 1; return blocks[k]; }
    return null;
  };
  nbCell.outputs.forEach((out, i) => {
    const rb = refBlocks ? refBlocks[i] : null;
    if (out.kind === 'stream' || out.kind === 'error') {
      let expected = rb ? squash(rb.text) : squash(out.text);
      if (out.kind === 'error' && !expected) expected = squash(out.text);
      if (expected && !toolText.includes(expected)) f.O1 += 1;
      return;
    }
    if (out.reprOnly) return;
    if (out.removed) {
      if (out.fallback === 'none') return;
      if (out.fallback === 'plain' && toolText.includes(squash(out.plain))) return;
      const hit = find((b) => shows(b, out, true));
      if (hit) {
        if (out.fallback === 'rich' && shows(hit, out, true) === 'text') f.O3 += 1;
        return;
      }
      if (find((b) => holdsActive(b, out))) f.O5 += 1; else f.O1 += 1;
      return;
    }
    const kind = refBlocks ? refKind(rb) : (out.rich.length ? 'rich' : (clean(out.plain).trim() ? 'plain' : 'empty'));
    if (kind === 'empty') return;
    if (kind === 'plain') {
      const expected = squash(rb ? rb.text : out.plain);
      if (expected && !toolText.includes(expected)) f.O1 += 1;
      return;
    }
    const hit = find((b) => shows(b, out, false));
    if (!hit) f.O1 += 1;
    else if (shows(hit, out, false) === 'text') f.O3 += 1;
  });
}

// --- pairing cells -------------------------------------------------------------

const EMPTY_CELL = { input: '', blocks: [] };

// Pairs a page's code cells with the notebook's, in order. A notebook cell with
// empty source may be missing from the page (a tool may leave it out); a page cell
// is taken for it only if its input is empty and enough page cells remain for the
// cells with source after it. Returns, for each notebook cell, the page cell's
// index or -1, or null where the cells cannot be paired.
function alignCells(cells, nbCells) {
  const after = new Array(nbCells.length + 1).fill(0);
  for (let j = nbCells.length - 1; j >= 0; j -= 1) after[j] = after[j + 1] + (nbCells[j].source.trim() ? 1 : 0);
  const out = [];
  let p = 0;
  for (let j = 0; j < nbCells.length; j += 1) {
    if (nbCells[j].source.trim()) {
      if (p >= cells.length) return null;
      out.push(p++);
    } else if (p < cells.length && !cells[p].input.trim() && cells.length - p > after[j + 1]) {
      out.push(p++);
    } else {
      out.push(-1);
    }
  }
  return p === cells.length ? out : null;
}

const joinRuns = (runs) => ({
  text: runs.map((r) => r.text).join('\n\n'),
  maths: runs.reduce((n, r) => n + r.maths, 0),
  errors: runs.reduce((n, r) => n + r.errors, 0),
  images: runs.flatMap((r) => r.images),
});
// A page's markdown runs (one before its first code cell, one after each), joined
// where a cell lies between them that the other page does not show.
function runsByCommonCells(runs, al, common) {
  const groups = [[runs[0]]];
  al.forEach((p, j) => {
    if (p < 0) return;
    if (common[j]) groups.push([runs[p + 1]]); else groups[groups.length - 1].push(runs[p + 1]);
  });
  return groups.map((g) => joinRuns(g.filter(Boolean)));
}

// --- one notebook ------------------------------------------------------------

// tool, ref: page models with { status, model, errorsBoth, layout, styles };
// nb: classifyNotebook() result; plainActive: active-content signatures on the
// tool's plain control page; buildExit: the build's exit code, where a build that
// does not exit zero gives every notebook B1. Returns { counts, notes }.
function notebookFaults({ tool, ref, nb, plainActive, buildExit }) {
  const f = Object.fromEntries(CODES.map((c) => [c, 0]));
  const notes = [];
  if (buildExit) { f.B1 = 1; notes.push('build failed'); }
  if (!tool || tool.missing) { f.B1 = 1; notes.push('no page'); return { counts: f, notes }; }
  const tm = tool.model;
  const refOk = ref && !ref.missing && ref.status < 400 && ref.model && ref.model.contentFound;
  if (!refOk) notes.push('reference failed');

  // B2. A page that is an HTTP error, or whose content area is missing or empty,
  // counts one B2 and nothing else. Otherwise each uncaught error that occurs with
  // and without the policy counts one, and unpaired code cells one (below).
  if (tool.status >= 400 || tool.failure || !tm || !tm.contentFound
      || (tm.contentText === 0 && tm.contentElements === 0)) {
    f.B2 = 1;
    notes.push('broken page');
    return { counts: f, notes };
  }
  f.B2 += tool.errorsBoth || 0;

  // Layout and style, which need no reference. L1 is one per page and L2 one per
  // block, at either size.
  const sizes = Object.values(tool.layout || {});
  if (sizes.some((l) => l.docWidth > l.viewWidth + 1)) f.L1 = 1;
  f.L2 = new Set(sizes.flatMap((l) => l.clipped)).size;
  f.L3 += (tool.styles.failed || 0) + (tool.styles.loaded ? 0 : 1);

  // O4: active content the tool does not also put on the plain control.
  const exempt = new Set(plainActive || []);
  f.O4 += tm.active.filter((s) => !exempt.has(s)).length;

  const tCells = tm.cells.filter((c) => !c.setAside);
  const ansiTool = tCells.filter((c) => count(c.blocks.map((b) => b.text).join('\n'), ANSI_SHOWN) > 0).length;

  const tAl = alignCells(tCells, nb.cells);

  // O5 from the data alone, where the reference failed.
  if (!refOk) {
    if (tAl) {
      const g = { O1: 0, O3: 0, O5: 0 };
      nb.cells.forEach((nc, j) => cellOutputFaults(nc, null, tAl[j] >= 0 ? tCells[tAl[j]] : EMPTY_CELL, g));
      f.O5 += g.O5;
    }
    f.O2 += ansiTool;
    return { counts: f, notes };
  }

  // The cells pair through the notebook's cell list where both pages' cells pair
  // with it, so that an empty-source cell one page leaves out is judged as that
  // cell's outputs (O1), not as cells that do not pair (B2); else they pair where
  // the pages show as many cells.
  const rm = ref.model;
  const rCells = rm.cells.filter((c) => !c.setAside);
  const rAl = alignCells(rCells, nb.cells);
  const viaNb = !!(tAl && rAl);
  const paired = viaNb || tCells.length === rCells.length;
  if (!paired) { f.B2 += 1; notes.push(`cells ${tCells.length} vs ${rCells.length}`); }

  // Markdown runs: compared run by run where the cells pair, else as one run.
  let tRuns; let rRuns; let skip;
  if (viaNb) {
    const common = nb.cells.map((_, j) => tAl[j] >= 0 && rAl[j] >= 0);
    tRuns = runsByCommonCells(tm.runs, tAl, common);
    rRuns = runsByCommonCells(rm.runs, rAl, common);
    // The notebook's run k (after its k-th cell) falls in the run after the cells
    // both pages show before it.
    skip = new Set(nb.rawRuns.map((k) => common.slice(0, k).filter(Boolean).length));
  } else if (paired) {
    tRuns = tm.runs; rRuns = rm.runs; skip = new Set(nb.rawRuns);
  } else {
    tRuns = [joinRuns(tm.runs)]; rRuns = [joinRuns(rm.runs)]; skip = new Set(nb.rawRuns.length ? [0] : []);
  }
  rRuns.forEach((rr, i) => {
    const tr = tRuns[i] || { text: '', maths: 0, errors: 0, images: [] };
    // O2 for markdown images (one per broken image) and U+FFFD (one per run)
    // applies to every run.
    const localBroken = (r) => r.images.filter((x) => !x.remote && !x.ok).length;
    f.O2 += Math.max(0, localBroken(tr) - localBroken(rr));
    if (count(tr.text, /\uFFFD/g) > count(rr.text, /\uFFFD/g)) f.O2 += 1;
    if (skip.has(i)) return;
    // Raw TeX is compared in total, so that the same raw expression shown with
    // other delimiters (such as \( \) for $ $) is not an excess.
    const sum = (c) => Object.values(c).reduce((n, k) => n + k, 0);
    const m1 = Math.max(0, sum(texCounts(tr.text)) - sum(texCounts(rr.text)));
    f.M1 += m1;
    f.M2 += Math.max(0, tr.errors - rr.errors);
    if (tr.maths + m1 < rr.maths) f.M3 += 1;
    if (missingWords(rr.text, tr.text) > 0) f.D1 += 1;
    const local = (r) => r.images.filter((x) => !x.remote).length;
    f.D2 += Math.max(0, local(rr) - local(tr));
    f.L4 += excess(markers(tr.text), markers(rr.text));
  });

  if (!paired) { f.O2 += ansiTool; return { counts: f, notes }; }

  // Code input and shown text, cell by cell; outputs are judged against the
  // notebook's cells only where the cells pair through them.
  const compare = (tc, rc) => {
    if (!squash(tc.input).includes(squash(rc.input))) f.D3 += 1;
    const tText = tc.blocks.map((b) => b.text).join('\n');
    const rText = rc.blocks.map((b) => b.text).join('\n');
    const broken = (c) => c.blocks.reduce((n, b) => n + b.images.filter((x) => !x.ok).length, 0);
    f.O2 += Math.max(0, broken(tc) - broken(rc));
    // Literal tags, shown escape codes and U+FFFD: one O2 per cell where the tool's
    // output text holds more of them than the reference's.
    const tags = /<(table|div|img|svg)\b/gi;
    if (rc.blocks.some((b) => b.markup) && count(tText, tags) > count(rText, tags)) f.O2 += 1;
    if (count(tText, ANSI_SHOWN) > count(rText, ANSI_SHOWN)) f.O2 += 1;
    if (count(tText, /\uFFFD/g) > count(rText, /\uFFFD/g)) f.O2 += 1;
  };
  if (viaNb) {
    nb.cells.forEach((nc, j) => {
      const tc = tAl[j] >= 0 ? tCells[tAl[j]] : EMPTY_CELL;
      const rc = rAl[j] >= 0 ? rCells[rAl[j]] : null;
      compare(tc, rc || EMPTY_CELL);
      cellOutputFaults(nc, rc, tc, f);
    });
  } else {
    notes.push(`notebook cells ${nb.cells.length} vs ${tCells.length}`);
    tCells.forEach((tc, j) => compare(tc, rCells[j]));
  }
  return { counts: f, notes };
}

module.exports = { CODES, notebookFaults, alignCells, texCounts, markers, words, missingWords, clean, squash };
