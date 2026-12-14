#!/usr/bin/env node
// Local copies of the scripts a tool's template loads from another origin, served
// in place of those URLs in the checker's reads without the policy, so that the
// open read shows the page as it would be without the policy. Requests to every
// other origin are still aborted. Under the policy these scripts are blocked, so a
// copy changes nothing there.
//
// The copies are not committed; `node offline.js fetch` downloads them into
// offline/ and checks each against the integrity hash Quarto's template gives.
//
// Usage: node offline.js fetch
'use strict';

const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const { execFileSync } = require('node:child_process');

const DIR = path.join(__dirname, 'offline');

// Quarto 1.11.9's template: the polyfill on every page that uses MathJax; jQuery
// and require.js on pages with HTML or JavaScript outputs; the widget embedder on
// pages with widget outputs (its URL names no version; jsDelivr serves the latest,
// 1.0.15 on 14 December 2026).
const COPIES = [
  { url: 'https://cdn.jsdelivr.net/npm/jquery@3.5.1/dist/jquery.min.js', file: 'jquery-3.5.1.min.js',
    npm: 'jquery@3.5.1', member: 'package/dist/jquery.min.js',
    sri: 'sha384-ZvpUoO/+PpLXR1lu4jmpXWu80pZlYUAfxl5NsBMWOEPSjUn/6Z/hRTt8+pR6L4N2' },
  // The npm package holds only require.js; jsDelivr serves its own minified build
  // of it at this URL, which is the file Quarto's integrity hash names.
  { url: 'https://cdn.jsdelivr.net/npm/requirejs@2.3.6/require.min.js', file: 'require-2.3.6.min.js',
    download: 'https://cdn.jsdelivr.net/npm/requirejs@2.3.6/require.min.js',
    sri: 'sha384-c9c+LnTbwQ3aujuU7ULEPVvgLs+Fn6fJUvIGTsuu1ZcCf11fiEubah0ttpca4ntM' },
  { url: 'https://cdnjs.cloudflare.com/polyfill/v3/polyfill.min.js?features=es6', body: '' },
  { url: 'https://cdn.jsdelivr.net/npm/@jupyter-widgets/html-manager@*/dist/embed-amd.js', file: 'embed-amd-1.0.15.js',
    npm: '@jupyter-widgets/html-manager@1.0.15', member: 'package/dist/embed-amd.js' },
];

const sri = (buf) => `sha384-${crypto.createHash('sha384').update(buf).digest('base64')}`;

// URL -> body, for page.route; null for a copy that has not been fetched.
function copies() {
  const out = new Map();
  for (const c of COPIES) {
    if ('body' in c) { out.set(c.url, Buffer.from(c.body)); continue; }
    const file = path.join(DIR, c.file);
    out.set(c.url, fs.existsSync(file) ? fs.readFileSync(file) : null);
  }
  return out;
}

function fetchAll() {
  fs.mkdirSync(DIR, { recursive: true });
  const tmp = fs.mkdtempSync(path.join(DIR, 'tmp-'));
  for (const c of COPIES) {
    if ('body' in c) continue;
    const file = path.join(DIR, c.file);
    if (c.npm) {
      const tgz = execFileSync('npm', ['pack', c.npm, '--silent', '--pack-destination', tmp], { encoding: 'utf8' }).trim().split('\n').pop();
      execFileSync('tar', ['-xzf', path.join(tmp, tgz), '-C', tmp, c.member]);
      fs.copyFileSync(path.join(tmp, c.member), file);
    } else {
      execFileSync('curl', ['-sSfL', '-o', file, c.download]);
    }
    const got = sri(fs.readFileSync(file));
    if (c.sri && got !== c.sri) { fs.unlinkSync(file); throw new Error(`${c.file}: integrity ${got} is not ${c.sri}`); }
    console.log(`${c.file} ${fs.statSync(file).size} bytes ${got}`);
  }
  fs.rmSync(tmp, { recursive: true, force: true });
}

if (require.main === module) {
  if (process.argv[2] === 'fetch') fetchAll();
  else { console.error('usage: node offline.js fetch'); process.exit(2); }
}

module.exports = { COPIES, copies };
