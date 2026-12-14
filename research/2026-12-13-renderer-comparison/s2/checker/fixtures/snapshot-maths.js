#!/usr/bin/env node
// Makes the maths fixtures of criteria.md, section 3 ("the plain control's correct
// and broken maths as each tool and the reference render it, at the versions in
// use"): loads the plain control page of a built site, waits as the checker does,
// keeps the content area up to the first code cell (the headings, maths and broken
// maths of the control), drops scripts and writes it as a static page.
//
// Usage: node snapshot-maths.js RENDERER SITE_DIR OUT.html
'use strict';

const fs = require('node:fs');
const { chromium } = require('playwright');
const { SELECTORS, pageUrl, settle } = require('../check.js');
const { serve } = require('../serve.js');

async function main() {
  const [renderer, dir, out] = process.argv.slice(2);
  const sel = SELECTORS[renderer];
  const server = await serve(dir, 0);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.route((u) => !/^https?:\/\/127\.0\.0\.1[:/]/.test(u.toString()), (r) => r.abort());
  await page.goto(pageUrl(`http://127.0.0.1:${server.address().port}`, sel, 'plain-control'), { waitUntil: 'load' });
  await settle(page, sel);
  const html = await page.evaluate((s) => {
    const content = document.querySelector(s.content);
    const first = content.querySelector([s.cell, s.inputPrev].filter(Boolean).join(','));
    for (let n = first; n && n !== content; n = n.parentElement) {
      while (n.nextSibling) n.nextSibling.remove();
    }
    first.remove();
    content.querySelectorAll('script').forEach((e) => e.remove());
    return content.outerHTML;
  }, sel);
  await browser.close();
  server.close();
  fs.writeFileSync(out, `<!doctype html>\n<html><head><meta charset="utf-8"><title>${renderer} maths</title>`
    + `<style>.qm-heading-anchor { opacity: 0; }</style></head><body>\n${html}\n</body></html>\n`);
  console.log(renderer, 'snapshot bytes', fs.statSync(out).size);
}

main().catch((e) => { console.error(e); process.exit(1); });
