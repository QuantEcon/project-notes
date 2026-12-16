#!/usr/bin/env node
// The S2 checker (criteria.md, section 2, rule 7, and section 3): one script that
// drives headless Chrome over a tool's pages and the Jupyter reference's, and
// counts faults per notebook. It never prints page text: only indices, counts,
// fault codes and hashes. Requests to any other origin are aborted, so no count
// depends on the network.
//
// Usage:
//   node check.js pages RENDERER TAGGED_SITE OPEN_SITE REF_TAGGED NOTEBOOKS STEMS OUT.json [RUN.json]
//   node check.js csp RENDERER TAGGED_SITE OPEN_SITE WORD OUT.json
//     TAGGED_SITE carries the policy tag (csp-tag.js), OPEN_SITE is the same build
//     without it; REF_TAGGED is the reference folder, tagged; NOTEBOOKS holds the
//     .ipynb inputs; STEMS is a comma-separated list, the plain control first.
//     RUN.json is `build.py run`'s record of the build: if its exit code is not
//     zero, every notebook gets B1.
//   Reads without the policy are served the local copies of offline.js in place
//   of the template scripts it lists (run `node offline.js fetch` first).
'use strict';

const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const { chromium } = require('playwright');
const extractPage = require('./extract.js');
const { classifyNotebook } = require('./notebook.js');
const { notebookFaults } = require('./faults.js');
const { serve } = require('./serve.js');
const { copies } = require('./offline.js');

const SELECTORS = JSON.parse(fs.readFileSync(path.join(__dirname, 'selectors.json'), 'utf8'));
const SIZES = { desktop: [1280, 800], phone: [390, 844] };
const key = (s) => crypto.createHash('sha256').update(String(s)).digest('hex').slice(0, 12);

function pageFile(sel, stem) { return sel.page.replace('{stem}', stem); }
function pageUrl(base, sel, stem) {
  return base + '/' + pageFile(sel, stem).replace(/index\.html$/, '');
}

// Layout facts at the current viewport: the document's width against the
// viewport's, and the output or display-maths blocks wider than a box that clips.
function measureLayout(sel) {
  const root = document.scrollingElement || document.documentElement;
  const content = document.querySelector(sel.content);
  const clipped = [];
  if (content) {
    const blocks = [...content.querySelectorAll([sel.block, sel.displayMaths].filter(Boolean).join(','))];
    blocks.forEach((b, i) => {
      // The nearest box at or above the block whose overflow is not visible.
      for (let a = b; a && a !== document.documentElement; a = a.parentElement) {
        const ox = getComputedStyle(a).overflowX;
        if (ox === 'visible') continue;
        if ((ox === 'hidden' || ox === 'clip') && a.scrollWidth > a.clientWidth + 1) clipped.push(i);
        break;
      }
    });
  }
  return { docWidth: root.scrollWidth, viewWidth: root.clientWidth, clipped };
}

function stylesLoaded(sel) {
  const sheets = [...document.styleSheets];
  const rules = (s) => { try { return s.cssRules.length; } catch { return 0; } };
  if (sel.stylesheet === 'inline') return sheets.some((s) => !s.href && rules(s) > 0);
  const re = new RegExp(sel.stylesheet);
  return sheets.some((s) => s.href && re.test(new URL(s.href).pathname) && rules(s) > 0);
}

// Runs in the page before its own scripts. A blocked load fires its violation
// with no element as its target (an external script, an image, a stylesheet, a
// frame), so the elements that name the blocked URL are found when it fires; a
// load no element names (a CSS url(), a script-made request) matches none. Repeated
// reports of one blocked load are kept once. URLs stay in the page.
function cspListener() {
  window.__s2csp = [];
  const seen = new Set();
  const FROM_ELEMENTS = /^(img|script|style|frame|child|media|object|font|manifest|prefetch)-src(-elem)?$/;
  const urlsOf = (el) => {
    const out = [];
    const add = (v) => { if (v) { try { out.push(new URL(v.trim(), document.baseURI).href.split('#')[0]); } catch { /* not a URL */ } } };
    for (const a of ['src', 'href', 'data', 'poster', 'xlink:href']) add(el.getAttribute(a));
    const ss = el.getAttribute('srcset');
    if (ss) ss.split(',').forEach((part) => add(part.trim().split(/\s+/)[0]));
    return out;
  };
  document.addEventListener('securitypolicyviolation', (e) => {
    const t = e.target;
    const directive = e.effectiveDirective || e.violatedDirective;
    const blocked = e.blockedURI || '';
    const el = t && t.nodeType === 1 ? t : null;
    let matches = null;
    if (!el && FROM_ELEMENTS.test(directive) && /^[a-z][a-z0-9+.-]*:/i.test(blocked)) {
      const k = `${directive} ${blocked}`;
      if (seen.has(k)) return;
      seen.add(k);
      const want = blocked.split('#')[0];
      matches = [...document.querySelectorAll('[src], [href], [data], [poster], [srcset]')]
        .filter((x) => urlsOf(x).includes(want));
    }
    window.__s2csp.push({ directive, blocked, source: e.sourceFile || '', el, matches });
  }, true);
}

// Violations as categories only, never URLs (criterion C, step 2).
function readViolations(contentSel) {
  const cat = (u) => {
    if (!u) return 'none';
    if (u === 'inline' || u === 'eval' || u === 'wasm-eval') return u;
    if (/^(data|blob)(:|$)/.test(u)) return u.split(':')[0];
    try { return new URL(u, location.href).origin === location.origin ? 'self' : 'other-origin'; } catch { return 'other'; }
  };
  const sig = (el) => {
    if (!el) return 'document';
    const s = el.getAttribute('src') || el.getAttribute('href') || el.textContent.slice(0, 2000);
    let h = 0; for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) | 0;
    return `${el.tagName.toLowerCase()}|${el.getAttribute('type') || ''}|${(h >>> 0).toString(16)}`;
  };
  // inContent: true or false from the element, or from every element naming a
  // blocked load; 'unknown' where no element names it, or elements both inside and
  // outside the content area do.
  const place = (v) => {
    if (v.el) return { inContent: !!(v.el.closest && v.el.closest(contentSel)), target: sig(v.el) };
    if (!v.matches) return { inContent: false, target: 'document' };
    if (!v.matches.length) return { inContent: 'unknown', target: 'document' };
    const inside = v.matches.filter((x) => x.closest(contentSel)).length;
    const inContent = inside === v.matches.length ? true : inside === 0 ? false : 'unknown';
    return { inContent, target: sig(v.matches[0]) };
  };
  return (window.__s2csp || []).map((v) => ({
    directive: v.directive,
    blocked: cat(v.blocked),
    source: v.source ? cat(v.source) : 'none',
    ...place(v),
  }));
}

// Template scripts from another origin that offline.js has no copy of.
function uncoveredTemplateScripts([contentSel, covered]) {
  return [...document.querySelectorAll('script[src]')].filter((s) => {
    if (s.closest(contentSel)) return false;
    try { return new URL(s.src, location.href).origin !== location.origin && !covered.includes(s.src); } catch { return false; }
  }).length;
}

const COPIES = copies();
// Aborts every request to another origin, except, in a read without the policy,
// those offline.js has a copy of, which are answered with the copy.
async function guardRoutes(page, withCopies) {
  await page.route((u) => !/^https?:\/\/127\.0\.0\.1[:/]/.test(u.toString()) && !/^(data|blob):/.test(u.toString()),
    (r) => {
      const body = withCopies ? COPIES.get(r.request().url()) : null;
      if (body == null) return r.abort('blockedbyclient');
      return r.fulfill({ status: 200, contentType: 'text/javascript', body, headers: { 'access-control-allow-origin': '*' } });
    });
}

async function settle(page, sel) {
  await page.waitForLoadState('networkidle', { timeout: 60000 }).catch(() => {});
  await page.evaluate(async () => {
    const imgs = [...document.images];
    for (const i of imgs) if (i.loading === 'lazy') i.loading = 'eager';
    await Promise.all(imgs.map((i) => (i.complete ? null : new Promise((r) => {
      i.addEventListener('load', r); i.addEventListener('error', r); setTimeout(r, 15000);
    }))));
  });
  if (sel.wait && sel.wait !== 'null') {
    await page.evaluate(`Promise.race([Promise.resolve(${sel.wait}), new Promise((r) => setTimeout(r, 60000))])`).catch(() => {});
  }
  await page.waitForLoadState('networkidle', { timeout: 30000 }).catch(() => {});
  await page.waitForTimeout(sel.settleMs || 500);
}

// Loads one page and reads it. `full` adds the model, layout and style checks;
// `open` marks a read without the policy, served the template script copies.
async function readPage(browser, url, sel, full, open = false) {
  const context = await browser.newContext({ viewport: { width: SIZES.desktop[0], height: SIZES.desktop[1] } });
  const page = await context.newPage();
  const errors = []; const styleFailures = new Set(); let consoleViolations = 0;
  await guardRoutes(page, open);
  page.on('pageerror', (e) => errors.push(key(e.message)));
  const isStyle = (r) => ['stylesheet', 'font'].includes(r.resourceType());
  // A request that answers with an HTTP error also fires requestfailed: count it once.
  page.on('requestfailed', (r) => { if (isStyle(r)) styleFailures.add(`${r.resourceType()} ${r.url()}`); });
  page.on('response', (r) => {
    if (isStyle(r.request()) && r.status() >= 400) styleFailures.add(`${r.request().resourceType()} ${r.url()}`);
  });
  page.on('console', (m) => { if (/Content Security Policy/i.test(m.text())) consoleViolations += 1; });
  await page.addInitScript(cspListener);
  const out = { url };
  try {
    const resp = await page.goto(url, { waitUntil: 'load', timeout: 180000 });
    out.status = resp ? resp.status() : 0;
    await settle(page, sel);
    out.violations = await page.evaluate(readViolations, sel.content);
    out.consoleViolations = consoleViolations;
    out.uncoveredScripts = await page.evaluate(uncoveredTemplateScripts, [sel.content, [...COPIES.keys()]]);
    if (full) {
      out.model = await page.evaluate(extractPage, sel);
      out.layout = { desktop: await page.evaluate(measureLayout, sel) };
      await page.setViewportSize({ width: SIZES.phone[0], height: SIZES.phone[1] });
      await page.waitForTimeout(700);
      out.layout.phone = await page.evaluate(measureLayout, sel);
      out.styles = { failed: styleFailures.size, loaded: await page.evaluate(stylesLoaded, sel) };
    }
  } catch (e) {
    out.status = out.status || 0;
    out.failure = e.name || 'Error';
  }
  out.errors = [...new Set(errors)];
  await context.close();
  return out;
}

// Reads and compares one notebook. Uncaught errors count for B2 where they occur
// both under the policy and without it; the read without it is served offline.js's
// copies of the template's remote scripts, so it shows the page as it would be
// without the policy. job.sel and job.refSel default to the renderer's and the
// reference's selector sets; the fixtures pass their own. job.buildExit is the
// build's exit code.
async function checkNotebook(browser, job) {
  const { renderer, stem, tagged, open, ref, nbPath, plainActive, buildExit } = job;
  const sel = job.sel || SELECTORS[renderer];
  const refSel = job.refSel || SELECTORS.reference;
  const exists = fs.existsSync(path.join(job.taggedDir, pageFile(sel, stem)));
  const result = { stem };
  if (!exists) {
    result.tool = { missing: true };
  } else {
    const t = await readPage(browser, pageUrl(tagged, sel, stem), sel, true);
    const o = await readPage(browser, pageUrl(open, sel, stem), sel, false, true);
    t.errorsBoth = t.errors.filter((k) => o.errors.includes(k)).length;
    t.policyOnlyErrors = t.errors.filter((k) => !o.errors.includes(k)).length;
    t.uncoveredScripts = Math.max(t.uncoveredScripts || 0, o.uncoveredScripts || 0);
    result.tool = t;
  }
  if (ref) {
    const refExists = fs.existsSync(path.join(job.refDir, pageFile(refSel, stem)));
    result.ref = refExists ? await readPage(browser, pageUrl(ref, refSel, stem), refSel, true) : { missing: true };
  }
  const nb = classifyNotebook(JSON.parse(fs.readFileSync(nbPath, 'utf8')));
  const { counts, notes } = notebookFaults({ tool: result.tool, ref: result.ref, nb, plainActive, buildExit });
  result.counts = counts;
  result.notes = notes;
  return result;
}

async function pool(items, n, fn) {
  const out = new Array(items.length); let i = 0;
  await Promise.all(Array.from({ length: n }, async () => {
    while (i < items.length) { const k = i++; out[k] = await fn(items[k], k); }
  }));
  return out;
}

async function pagesMode(args) {
  const [renderer, taggedDir, openDir, refDir, nbDir, stemList, outFile, runFile] = args;
  const stems = stemList.split(',');
  const buildExit = runFile ? JSON.parse(fs.readFileSync(runFile, 'utf8')).exit : 0;
  const servers = await Promise.all([serve(taggedDir, 0), serve(openDir, 0), serve(refDir, 0)]);
  const [tagged, open, ref] = servers.map((s) => `http://127.0.0.1:${s.address().port}`);
  const browser = await chromium.launch();
  const job = (stem, plainActive) => ({ renderer, stem, tagged, open, ref, taggedDir, refDir, plainActive, buildExit,
    nbPath: path.join(nbDir, `${stem}.ipynb`) });
  // The plain control first: what the tool puts in its content area there is the tool's.
  const plain = await checkNotebook(browser, job(stems[0], []));
  const plainActive = plain.tool.model ? plain.tool.model.active : [];
  const rest = await pool(stems.slice(1), 4, (s) => checkNotebook(browser, job(s, plainActive)));
  await browser.close();
  servers.forEach((s) => s.close());
  const results = [plain, ...rest].map((r) => ({
    stem: r.stem,
    counts: r.counts,
    notes: r.notes,
    status: r.tool.status, failure: r.tool.failure || null,
    refStatus: r.ref ? r.ref.status : null, refFailure: r.ref ? r.ref.failure || null : null,
    errorsBoth: r.tool.errorsBoth || 0, policyOnlyErrors: r.tool.policyOnlyErrors || 0,
    uncoveredScripts: r.tool.uncoveredScripts || 0,
    violations: r.tool.violations || [], consoleViolations: r.tool.consoleViolations || 0,
    maths: r.tool.model ? r.tool.model.runs.reduce((n, x) => n + x.maths, 0) : null,
    mathsErrors: r.tool.model ? r.tool.model.runs.reduce((n, x) => n + x.errors, 0) : null,
  }));
  fs.writeFileSync(outFile, JSON.stringify({ renderer, buildExit, plainActive, results }, null, 1));
  const total = {};
  for (const r of results) for (const [c, n] of Object.entries(r.counts)) total[c] = (total[c] || 0) + n;
  console.log(renderer, 'pages', results.length, JSON.stringify(total));
}

// --- criterion C: baseline pages and the four functional checks ---------------

const stemOf = (href) => {
  const p = new URL(href, 'http://x/').pathname.replace(/\/index\.html$/, '/').replace(/\/$/, '');
  return decodeURIComponent(p.split('/').pop() || '').replace(/\.html$/, '');
};

async function withPage(browser, fn, open) {
  const context = await browser.newContext({ viewport: { width: SIZES.desktop[0], height: SIZES.desktop[1] } });
  const page = await context.newPage();
  await guardRoutes(page, open);
  await page.addInitScript(cspListener);
  try { return await fn(page); } finally { await context.close(); }
}

// The notebooks the listing reaches, through its own page controls.
async function listingReach(browser, base, sel, open) {
  return withPage(browser, async (page) => {
    await page.goto(base + sel.c.listing, { waitUntil: 'load' });
    await settle(page, sel);
    const reached = new Set(); const visited = new Set(); const violations = [];
    for (let step = 0; step < 200; step += 1) {
      for (const h of await page.$$eval(sel.c.listingLinks, (as) => as.map((a) => a.getAttribute('href')))) {
        if (stemOf(h)) reached.add(stemOf(h));
      }
      violations.push(...await page.evaluate(readViolations, sel.content));
      await page.evaluate(() => { window.__s2csp = []; });
      if (!sel.c.pager) break;
      const next = await page.$$eval(sel.c.pager, (as) => as.map((a) => a.getAttribute('data-i')));
      const todo = next.find((i) => i && !visited.has(i));
      if (!todo) break;
      visited.add(todo);
      await page.click(`${sel.c.pager}[data-i="${todo}"]`);
      await page.waitForTimeout(400);
    }
    return { reached: [...reached], violations };
  }, open);
}

async function searchResults(browser, base, sel, word, open) {
  return withPage(browser, async (page) => {
    await page.goto(pageUrl(base, sel, 'plain-control'), { waitUntil: 'load' });
    await settle(page, sel);
    const [how, what] = sel.c.searchOpen.split(/:(.*)/s);
    if (how === 'key') await page.keyboard.press(what); else await page.click(what);
    await page.waitForTimeout(600);
    await page.keyboard.type(word, { delay: 30 });
    await page.waitForTimeout(2000);
    const hits = await page.$$eval(sel.c.searchResults, (as) => as.map((a) => a.getAttribute('href')));
    return { results: [...new Set(hits.map(stemOf).filter(Boolean))], violations: await page.evaluate(readViolations, sel.content) };
  }, open);
}

async function followLinks(browser, base, sel, open) {
  const out = [];
  for (const linkSel of sel.c.links) {
    out.push(await withPage(browser, async (page) => {
      await page.goto(pageUrl(base, sel, 'plain-control'), { waitUntil: 'load' });
      await settle(page, sel);
      const before = page.url();
      const link = await page.$(linkSel);
      if (!link) return { link: linkSel, ok: false, why: 'no link' };
      await link.click();
      await page.waitForURL((u) => u.toString() !== before, { timeout: 15000 }).catch(() => {});
      await settle(page, sel);
      const text = await page.evaluate((c) => { const e = document.querySelector(c); return e ? e.textContent.trim().length : 0; }, sel.content);
      return { link: linkSel, ok: page.url() !== before && text > 0 };
    }, open));
  }
  return out;
}

async function cMode(args) {
  const [renderer, taggedDir, openDir, word, outFile] = args;
  const sel = SELECTORS[renderer];
  const servers = await Promise.all([serve(taggedDir, 0), serve(openDir, 0)]);
  const browser = await chromium.launch();
  const sites = {};
  for (const [name, s] of [['policy', servers[0]], ['open', servers[1]]]) {
    const base = `http://127.0.0.1:${s.address().port}`;
    const open = name === 'open';
    const plain = await readPage(browser, pageUrl(base, sel, 'plain-control'), sel, true, open);
    const active = await readPage(browser, pageUrl(base, sel, 'active-control'), sel, false, open);
    const listing = await listingReach(browser, base, sel, open);
    const search = await searchResults(browser, base, sel, word, open);
    sites[name] = {
      maths: plain.model.runs.reduce((n, r) => n + r.maths, 0),
      mathsErrors: plain.model.runs.reduce((n, r) => n + r.errors, 0),
      links: await followLinks(browser, base, sel, open),
      listing: listing.reached.sort(),
      search: search.results.sort(),
      violations: { plain: plain.violations, active: active.violations, listing: listing.violations, search: search.violations },
    };
  }
  await browser.close();
  servers.forEach((s) => s.close());
  const p = sites.policy; const o = sites.open;
  const checks = {
    maths: p.maths === o.maths && p.mathsErrors === o.mathsErrors,
    links: o.links.every((l, i) => !l.ok || p.links[i].ok),
    listing: o.listing.every((s) => p.listing.includes(s)),
    search: o.search.every((s) => p.search.includes(s)),
  };
  fs.writeFileSync(outFile, JSON.stringify({ renderer, checks, sites }, null, 1));
  console.log(renderer, 'checks', JSON.stringify(checks), 'open listing', o.listing.length, 'policy listing', p.listing.length,
    'open search', o.search.length, 'policy search', p.search.length,
    'baseline violations', ['plain', 'listing', 'search'].map((k) => `${k}=${p.violations[k].length}`).join(' '));
}

if (require.main === module) {
  const [mode, ...args] = process.argv.slice(2);
  const fail = (e) => { console.error('checker failed:', e.name, process.env.S2_DEBUG ? e.stack : ''); process.exit(1); };
  if (mode === 'pages') pagesMode(args).catch(fail);
  else if (mode === 'csp') cMode(args).catch(fail);
  else { console.error('usage: node check.js pages|csp ...'); process.exit(2); }
}

module.exports = { readPage, checkNotebook, pageUrl, pageFile, SELECTORS, measureLayout, settle };
