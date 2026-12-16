#!/usr/bin/env node
// Runs the checker on every fixture in fixtures.js and compares its counts with
// the known answers. Each tool page is written twice, tagged with the policy (as
// csp-tag.js tags a tool's site) and untagged; each reference page is tagged with
// the reference page policy. Prints one line per fixture; exits 1 on any mismatch.
//
// Usage: node run-fixtures.js
'use strict';

const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { chromium } = require('playwright');
const { checkNotebook, readPage, pageFile, pageUrl } = require('../check.js');
const { tagPage, toolPolicy, referencePolicy } = require('../csp-tag.js');
const { serve } = require('../serve.js');
const { CODES } = require('../faults.js');
const { FIXTURES, FX, PNG } = require('./fixtures.js');

function write(file, text) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, text);
}

async function main() {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 's2-fixtures-'));
  const dirs = Object.fromEntries(['tagged', 'open', 'ref', 'nb'].map((d) => [d, path.join(root, d)]));
  for (const d of ['tagged', 'open', 'ref']) {
    write(path.join(dirs[d], 'img.png'), Buffer.from(PNG, 'base64'));
    write(path.join(dirs[d], 'fixture.css'), 'p { color: #111; }\n');
  }
  const jobs = FIXTURES.map((f, i) => {
    const stem = `f${String(i + 1).padStart(2, '0')}`;
    const sel = { policy: 'tool', ...(f.sel || FX) };
    const refSel = f.refSel || FX;
    const content = (s) => s.content.split(',');
    if (f.tool != null) {
      write(path.join(dirs.tagged, pageFile(sel, stem)), tagPage(f.tool, toolPolicy, content(sel)));
      write(path.join(dirs.open, pageFile(sel, stem)), f.tool);
    }
    if (f.plain) write(path.join(dirs.tagged, pageFile(sel, `${stem}-plain`)), tagPage(f.plain, toolPolicy, content(sel)));
    if (f.ref != null) write(path.join(dirs.ref, pageFile(refSel, stem)), tagPage(f.ref, referencePolicy, content(refSel)));
    write(path.join(dirs.nb, `${stem}.ipynb`), JSON.stringify(f.nb));
    return { f, stem, sel, refSel };
  });

  const servers = await Promise.all(['tagged', 'open', 'ref'].map((d) => serve(dirs[d], 0)));
  const [tagged, open, ref] = servers.map((s) => `http://127.0.0.1:${s.address().port}`);
  const browser = await chromium.launch();
  let failed = 0;
  const lines = new Array(jobs.length);
  let next = 0;
  await Promise.all(Array.from({ length: 4 }, async () => {
    while (next < jobs.length) {
      const k = next++;
      const { f, stem, sel, refSel } = jobs[k];
      let plainActive = [];
      if (f.plain) plainActive = (await readPage(browser, pageUrl(tagged, sel, `${stem}-plain`), sel, true)).model.active;
      const r = await checkNotebook(browser, { stem, tagged, open, ref, taggedDir: dirs.tagged, refDir: dirs.ref,
        nbPath: path.join(dirs.nb, `${stem}.ipynb`), plainActive, sel, refSel, buildExit: f.exit || 0 });
      const want = Object.fromEntries(CODES.map((c) => [c, f.expect[c] || 0]));
      const bad = CODES.filter((c) => want[c] !== r.counts[c]);
      // Where a fixture lists its policy violations: directive and place, sorted.
      if (f.violations) {
        const got = (r.tool.violations || []).map((v) => `${v.directive} ${v.inContent}`).sort();
        if (JSON.stringify(got) !== JSON.stringify([...f.violations].sort())) bad.push(`violations ${JSON.stringify(got)}`);
      }
      const show = (o) => JSON.stringify(Object.fromEntries(Object.entries(o).filter(([, n]) => n)));
      if (bad.length) failed += 1;
      lines[k] = `${bad.length ? 'FAIL' : 'ok  '} ${stem} ${f.name}: expected ${show(want)}`
        + (f.violations ? ` and violations ${JSON.stringify(f.violations)}` : '')
        + (bad.length ? `, got ${show(r.counts)} ${bad.filter((b) => b.startsWith('violations')).join(' ')} ${r.notes.join('; ')}` : '');
    }
  }));
  await browser.close();
  servers.forEach((s) => s.close());
  fs.rmSync(root, { recursive: true, force: true });
  console.log(lines.join('\n'));
  console.log(`fixtures ${jobs.length}, known answers given ${jobs.length - failed}, failed ${failed}`);
  process.exit(failed ? 1 : 0);
}

main().catch((e) => { console.error(e); process.exit(1); });
