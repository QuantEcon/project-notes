// Runs inside a loaded page (page.evaluate) and returns a model of it: the
// markdown runs between code cells, each code cell's input and output blocks,
// and the active content in the notebook's content area. `sel` is one renderer's
// selector set from selectors.json. Nothing here judges; faults.js does.
module.exports = function extractPage(sel) {
  const SKIP = new Set(['SCRIPT', 'STYLE', 'TEMPLATE', 'NOSCRIPT']);
  const content = document.querySelector(sel.content);
  const model = { contentFound: !!content, runs: [], cells: [], active: [], url: location.href };
  if (!content) return model;
  const exclude = (sel.exclude || []).join(',') || null;
  const mathsAll = [sel.maths, sel.mathsError, sel.mathsHidden].filter(Boolean).join(',') || null;
  const origin = location.origin;

  const isBlock = (el) => {
    const d = getComputedStyle(el).display;
    return !(d.startsWith('inline') || d === 'contents');
  };
  const isRemote = (src) => {
    if (!src || src.startsWith('data:') || src.startsWith('blob:')) return false;
    try { return new URL(src, location.href).origin !== origin; } catch { return false; }
  };
  const imgInfo = (img) => {
    const src = img.currentSrc || img.getAttribute('src') || '';
    return { remote: isRemote(src), ok: img.complete && img.naturalWidth > 0 };
  };

  // Code cells: the outermost elements matching sel.cell, with their input and blocks.
  // Where a tool writes a cell's input without the cell's wrapper (sel.looseCell,
  // outside any sel.cell), the cell is that input element and the output blocks
  // that follow it directly as siblings.
  const groups = [...content.querySelectorAll(sel.cell)]
    .filter((c) => !c.parentElement.closest(sel.cell)).map((c) => [c]);
  if (sel.looseCell) {
    const loose = [...content.querySelectorAll(sel.looseCell)]
      .filter((e) => !e.closest(sel.cell) && !e.parentElement.closest(sel.looseCell));
    for (const e of loose) {
      const g = [e];
      for (let s = e.nextElementSibling; s && s.matches(sel.block); s = s.nextElementSibling) g.push(s);
      groups.push(g);
    }
    groups.sort((a, b) => ((a[0].compareDocumentPosition(b[0]) & Node.DOCUMENT_POSITION_FOLLOWING) ? -1 : 1));
  }
  const cellEls = groups.map((g) => g[0]);
  const cellIndex = new Map();
  const cellPart = new Set();
  const inputOwner = new Map();
  cellEls.forEach((c, i) => {
    cellIndex.set(c, i);
    groups[i].slice(1).forEach((x) => cellPart.add(x));
    if (sel.inputPrev) {
      const prev = c.previousElementSibling;
      if (prev && prev.matches(sel.inputPrev)) inputOwner.set(prev, i);
    }
  });

  // Text of a subtree: text nodes in order, a paragraph break around each block
  // element, renderer-added elements left out, maths reported to `onMath` and not
  // added to the text, markdown images reported to `onImg`.
  const collect = (node, out, hooks) => {
    if (node.nodeType === 3) { out.push(node.nodeValue); return; }
    if (node.nodeType !== 1) return;
    const el = node;
    if (SKIP.has(el.tagName.toUpperCase())) return; // SVG's own <style> and <script> are lower case
    if (exclude && el.matches(exclude)) return;
    if (hooks.boundary && hooks.boundary(el)) return;
    if (mathsAll && el.matches(mathsAll)) { if (hooks.onMath) hooks.onMath(el); return; }
    if (el.tagName === 'BR') { out.push('\n'); return; }
    if (el.tagName === 'IMG' && hooks.onImg) hooks.onImg(el);
    const block = isBlock(el);
    if (block) out.push('\n\n');
    for (const k of el.childNodes) collect(k, out, hooks);
    if (block) out.push('\n\n');
  };
  const mathHook = (acc) => (el) => {
    if (sel.mathsHidden && el.matches(sel.mathsHidden) && !(sel.maths && el.matches(sel.maths))
        && !(sel.mathsError && el.matches(sel.mathsError))) return;
    acc.maths += 1;
    if (sel.mathsError && (el.matches(sel.mathsError) || el.querySelector(sel.mathsError))) acc.errors += 1;
  };

  // Output blocks.
  const LIB = /(^|[\s_-])(jupyter-widgets|widget-|plotly|bk-root|bk-|vega-embed|vega|altair)/i;
  const blockInfo = (b) => {
    const parts = [];
    const acc = { maths: 0, errors: 0 };
    collect(b, parts, { onMath: mathHook(acc) });
    const outside = [];
    // Text outside preformatted elements (a <pre>, or white-space: pre and its kin).
    const pre = (el) => el.tagName === 'PRE' || /^(pre|break-spaces)/.test(getComputedStyle(el).whiteSpace);
    collect(b, outside, { onMath: () => {}, boundary: pre });
    const pics = [...b.querySelectorAll('img, canvas, svg, object, embed')].filter((e) => {
      if (exclude && e.closest(exclude)) return false;
      if (e.tagName === 'svg' || e.tagName === 'SVG') {
        if (e.closest('button') || (e.parentElement && e.parentElement.closest('svg'))) return false;
        if (mathsAll && e.closest(mathsAll)) return false;
        const r = e.getBoundingClientRect();
        return r.width >= 24 && r.height >= 24;
      }
      return true;
    });
    const tokens = new Set();
    for (const e of [b, ...b.querySelectorAll('[class], [id]')].slice(0, 400)) {
      if (e.id) tokens.add('#' + e.id);
      const cls = typeof e.className === 'string' ? e.className : (e.getAttribute('class') || '');
      for (const c of cls.split(/\s+/)) if (c) tokens.add('.' + c);
    }
    const active = !!b.querySelector('script, iframe') || [...b.querySelectorAll('*')].some(
      (e) => [...e.attributes].some((a) => /^on/i.test(a.name)))
      || [...tokens].some((t) => LIB.test(t.slice(1)));
    const text = parts.join('');
    const outsideText = outside.join('').trim();
    const markup = outsideText !== '' || !!b.querySelector('table, ul, ol, dl, h1, h2, h3, h4, h5, h6, blockquote');
    return {
      text,
      image: pics.length > 0,
      maths: acc.maths > 0,
      markup,
      active,
      tokens: [...tokens].slice(0, 400),
      images: [...b.querySelectorAll('img')].map(imgInfo),
      visible: pics.length > 0 || acc.maths > 0 || markup || text.trim() !== '',
    };
  };

  const cells = cellEls.map((c, i) => {
    let inputEl = null;
    if (sel.inputPrev) {
      const prev = c.previousElementSibling;
      if (prev && inputOwner.get(prev) === i) inputEl = prev.querySelector(sel.input) || prev;
    } else {
      inputEl = c.querySelector(sel.input) || (c.matches(sel.cell) ? null : c);
    }
    const inParts = [];
    if (inputEl) collect(inputEl, inParts, {});
    const blocks = groups[i].flatMap((x) => (x === c ? [...x.querySelectorAll(sel.block)] : [x]))
      .filter((b) => !b.parentElement.closest(sel.block)).map(blockInfo);
    const input = inParts.join('');
    return { input, blocks, setAside: input.trim() === '' && blocks.length === 0 };
  });

  // Markdown runs: everything in the content area outside the code cells, split
  // at each code cell that is not set aside.
  const runs = [];
  let cur = null;
  const newRun = () => { cur = { parts: [], maths: 0, errors: 0, images: [] }; runs.push(cur); };
  newRun();
  const hooks = {
    boundary: (el) => {
      if (cellIndex.has(el)) {
        if (!cells[cellIndex.get(el)].setAside) newRun();
        return true;
      }
      return cellPart.has(el) || inputOwner.has(el);
    },
    onMath: (el) => mathHook(cur)(el),
    onImg: (el) => cur.images.push(imgInfo(el)),
  };
  // collect() writes to the array it is given; route each piece to the current run.
  collect(content, { push: (s) => cur.parts.push(s) }, hooks);

  model.runs = runs.map((r) => ({ text: r.parts.join(''), maths: r.maths, errors: r.errors, images: r.images }));
  model.cells = cells;

  // Active content in the content area: scripts, on...= attributes, javascript:
  // URLs and iframes, each with a signature to compare with the plain control.
  const hash = (s) => { let h = 0; for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) | 0; return (h >>> 0).toString(16); };
  for (const e of content.querySelectorAll('*')) {
    const tag = e.tagName.toLowerCase();
    if (tag === 'script') model.active.push(`script|${e.type || ''}|${e.src ? 'src' : hash(e.textContent)}`);
    if (tag === 'iframe') model.active.push(`iframe|${hash(e.getAttribute('src') || e.getAttribute('srcdoc') || '')}`);
    for (const a of e.attributes) {
      if (/^on/i.test(a.name)) model.active.push(`on|${tag}|${a.name}|${hash(a.value)}`);
      else if (/^(href|src|action|formaction|xlink:href|data)$/i.test(a.name) && /^\s*javascript:/i.test(a.value)) {
        model.active.push(`jsurl|${tag}|${hash(a.value)}`);
      }
    }
  }
  model.contentText = content.textContent.trim().length;
  model.contentElements = content.querySelectorAll('img, svg, table, pre').length;
  return model;
};
