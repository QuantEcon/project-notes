#!/usr/bin/env node
// Post-build script of criterion C (criteria.md, section 4, C.1): inserts the
// policy as a <meta http-equiv="Content-Security-Policy"> tag, the first child of
// <head>, in every HTML page under a folder, in place. For a tool's site it adds a
// 'sha256-...' source to script-src for each of the tool's own inline scripts
// outside the content area, as C allows; never for one inside it.
//
// Usage: node csp-tag.js RENDERER DIR   (RENDERER is a key of selectors.json)
'use strict';

const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const parse5 = require('parse5');

const BASE = ["default-src 'none'", "script-src 'self'", "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data: https:", "font-src 'self' data:", "connect-src 'self'", "media-src 'self' data:",
  "manifest-src 'self'", "worker-src 'self'", "object-src 'none'", "frame-src 'none'", "base-uri 'self'",
  "form-action 'self'"];

// The reference policy of criterion C, with hashes added to script-src.
function toolPolicy(hashes) {
  return BASE.map((d) => (d === "script-src 'self'" ? [d, ...hashes.map((h) => `'sha256-${h}'`)].join(' ') : d)).join('; ');
}
// The policy for the Jupyter reference pages (criteria.md, section 3): only the
// locally served maths engine runs. MathJax 2 evaluates its configuration block
// with eval, so script-src adds 'unsafe-eval'; no inline script runs.
function referencePolicy() {
  return BASE.map((d) => (d === "script-src 'self'" ? "script-src 'self' 'unsafe-eval'" : d)).join('; ');
}

const JS_TYPES = new Set(['', 'text/javascript', 'application/javascript', 'module', 'text/ecmascript',
  'application/ecmascript', 'application/x-javascript', 'text/jscript']);

// A compound selector of a tag, an id and classes, such as main#content or article.doc.
function matchesSimple(node, selector) {
  const m = /^([a-z0-9-]*)((?:[#.][\w-]+)*)$/i.exec(selector.trim());
  if (!m) throw new Error(`content selector too complex for csp-tag.js: ${selector}`);
  if (m[1] && node.tagName !== m[1].toLowerCase()) return false;
  const attrs = Object.fromEntries((node.attrs || []).map((a) => [a.name, a.value]));
  const classes = new Set((attrs.class || '').split(/\s+/));
  for (const part of m[2].match(/[#.][\w-]+/g) || []) {
    if (part[0] === '#' && attrs.id !== part.slice(1)) return false;
    if (part[0] === '.' && !classes.has(part.slice(1))) return false;
  }
  return true;
}

function* elements(node) {
  for (const k of node.childNodes || []) {
    if (k.tagName) yield k;
    yield* elements(k.tagName === 'template' ? k.content : k);
  }
}

function tagPage(html, policyFor, contentSelectors) {
  const doc = parse5.parse(html, { sourceCodeLocationInfo: true });
  const hashes = [];
  let head = null;
  for (const el of elements(doc)) {
    if (el.tagName === 'head' && !head) head = el;
    if (el.tagName !== 'script') continue;
    const attrs = Object.fromEntries(el.attrs.map((a) => [a.name, a.value]));
    if ('src' in attrs || !JS_TYPES.has((attrs.type || '').trim().toLowerCase())) continue;
    let inContent = false;
    for (let p = el.parentNode; p && p.tagName; p = p.parentNode) {
      if (contentSelectors.some((s) => matchesSimple(p, s))) { inContent = true; break; }
    }
    if (inContent) continue;
    const text = (el.childNodes || []).map((t) => t.value || '').join('');
    hashes.push(crypto.createHash('sha256').update(text, 'utf8').digest('base64'));
  }
  const loc = head && head.sourceCodeLocation && head.sourceCodeLocation.startTag;
  if (!loc) throw new Error('no <head> start tag');
  const policy = policyFor([...new Set(hashes)]);
  const tag = `<meta http-equiv="Content-Security-Policy" content="${policy}">`;
  return html.slice(0, loc.endOffset) + tag + html.slice(loc.endOffset);
}

function walk(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walk(p, out); else if (e.isFile() && e.name.endsWith('.html')) out.push(p);
  }
  return out;
}

function main() {
  const [renderer, dir] = process.argv.slice(2);
  const sel = JSON.parse(fs.readFileSync(path.join(__dirname, 'selectors.json'), 'utf8'))[renderer];
  if (!sel || !dir) { console.error('usage: node csp-tag.js RENDERER DIR'); process.exit(2); }
  const policyFor = sel.policy === 'reference-page' ? referencePolicy : toolPolicy;
  const content = sel.content.split(',');
  let n = 0;
  for (const file of walk(dir)) {
    fs.writeFileSync(file, tagPage(fs.readFileSync(file, 'utf8'), policyFor, content));
    n += 1;
  }
  console.log(`tagged ${n} pages`);
}

if (require.main === module) main();
module.exports = { tagPage, toolPolicy, referencePolicy };
