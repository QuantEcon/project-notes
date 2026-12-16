// Reads a notebook's JSON and classifies each code cell's outputs as section 3 of
// criteria.md sets out. Definitions follow inventory.py: a repr is one line in
// angle brackets; an active output is application/javascript, a widget view, a
// JavaScript-library type, or markup carrying <script> or an on...= attribute.
'use strict';

const BARE_REPR = /^<[^<>\n]+>$/;
const JS_LIBRARIES = ['widget-view', 'plotly', 'bokehjs', 'vega', 'holoviews', 'webio'];
const MARKUP = ['text/html', 'image/svg+xml', 'text/markdown'];
const IMAGES = ['image/png', 'image/jpeg', 'image/gif', 'image/svg+xml'];
const SCRIPT = /<script\b/i;
const ON_ATTR = /<[a-zA-Z][^<>]*[\s"'/]on[a-z]+\s*=[^<>]*>/i;

const textOf = (v) => (Array.isArray(v) ? v.join('') : typeof v === 'string' ? v : '');

function needsJs(mime) {
  return mime === 'application/javascript'
    || (mime.startsWith('application/vnd.') && JS_LIBRARIES.some((k) => mime.includes(k)));
}

// Markup with scripts, handlers and their content removed; then whether anything
// would show: text, or an element that draws something on its own.
function stripActive(html) {
  return html
    .replace(/<script\b[\s\S]*?(<\/script\s*>|$)/gi, '')
    .replace(/<style\b[\s\S]*?(<\/style\s*>|$)/gi, '')
    .replace(/(<[a-zA-Z][^<>]*?)\s+on[a-z]+\s*=\s*("[^"]*"|'[^']*'|[^\s>]+)/gi, '$1');
}
function markupVisible(html) {
  const s = stripActive(html);
  if (/<(img|svg|table|canvas|video|object|embed|math|hr|input|button|textarea|select)\b/i.test(s)) return true;
  const text = s.replace(/<!--[\s\S]*?-->/g, '').replace(/<[^>]*>/g, '')
    .replace(/&nbsp;|&#160;/g, ' ').trim();
  return text !== '';
}
function tokensOf(html) {
  const out = new Set();
  for (const m of html.matchAll(/\b(id|class)\s*=\s*("([^"]*)"|'([^']*)')/gi)) {
    const v = m[3] !== undefined ? m[3] : m[4];
    if (m[1].toLowerCase() === 'id') { if (v) out.add('#' + v); } else {
      for (const c of v.split(/\s+/)) if (c) out.add('.' + c);
    }
  }
  return [...out];
}

function classifyOutput(o) {
  if (o.output_type === 'stream') return { kind: 'stream', text: textOf(o.text) };
  if (o.output_type === 'error') {
    const tb = (o.traceback || []).join('\n');
    return { kind: 'error', text: tb.trim() ? tb : `${o.ename || ''}: ${o.evalue || ''}` };
  }
  const data = o.data || {};
  const mimes = Object.keys(data);
  const plain = textOf(data['text/plain']);
  const isRepr = BARE_REPR.test(plain.trim()) && !plain.trim().includes('\n');
  const markupActive = MARKUP.some((m) => mimes.includes(m)
    && (SCRIPT.test(textOf(data[m])) || ON_ATTR.test(textOf(data[m]))));
  const removed = mimes.some(needsJs) || markupActive;
  const tokens = MARKUP.filter((m) => mimes.includes(m)).flatMap((m) => tokensOf(textOf(data[m])));
  // The rich types an output carries, and those of its static fallback.
  const rich = new Set();
  for (const m of mimes) {
    if (IMAGES.includes(m)) {
      if (m !== 'image/svg+xml' || !removed || markupVisible(textOf(data[m]))) rich.add('image');
    } else if (m === 'text/latex') rich.add('maths');
    else if (m === 'text/html' || m === 'text/markdown') {
      if (!removed || markupVisible(textOf(data[m]))) rich.add('markup');
    }
  }
  const out = { kind: 'data', removed, rich: [...rich], plain, tokens, mimes };
  if (removed) {
    if (rich.size) out.fallback = 'rich';
    else if (plain.trim() !== '' && !isRepr) out.fallback = 'plain';
    else if (plain.trim() !== '' && isRepr) out.fallback = 'repr';
    else out.fallback = 'none';
    out.reprOnly = out.fallback === 'repr';
  } else {
    out.reprOnly = rich.size === 0 && isRepr;
  }
  return out;
}

// Code cells in order, with empty-source cells that have no outputs set aside, as
// the checker sets them aside on the pages; and the markdown runs (counted the
// same way) that hold a raw cell.
function classifyNotebook(nb) {
  const cells = [];
  const rawRuns = new Set();
  for (const c of nb.cells || []) {
    if (c.cell_type === 'code') {
      const outputs = c.outputs || [];
      if (textOf(c.source).trim() === '' && outputs.length === 0) continue;
      cells.push({ source: textOf(c.source), outputs: outputs.map(classifyOutput) });
    } else if (c.cell_type === 'raw') {
      rawRuns.add(cells.length);
    }
  }
  return { cells, rawRuns: [...rawRuns] };
}

module.exports = { classifyNotebook, classifyOutput, stripActive, markupVisible, needsJs, textOf };
