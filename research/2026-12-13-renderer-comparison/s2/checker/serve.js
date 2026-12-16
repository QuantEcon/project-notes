// A static file server on 127.0.0.1 with no policy header, for the checker and the
// C test (criteria.md, section 4, C.1). A folder serves its index.html; a path with
// no extension serves PATH.html if present. A path under /__status/NNN/ answers
// with that status, for the checker's fixtures.
'use strict';

const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');

const TYPES = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript',
  '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png',
  '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif', '.webp': 'image/webp',
  '.woff': 'font/woff', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.otf': 'font/otf',
  '.eot': 'application/vnd.ms-fontobject', '.ico': 'image/x-icon', '.xml': 'application/xml',
  '.txt': 'text/plain; charset=utf-8', '.ipynb': 'application/x-ipynb+json', '.map': 'application/json',
  '.wasm': 'application/wasm', '.md': 'text/markdown; charset=utf-8', '.pdf': 'application/pdf',
};

function serve(root, port) {
  const base = path.resolve(root);
  const server = http.createServer((req, res) => {
    let p;
    try { p = decodeURIComponent(new URL(req.url, 'http://127.0.0.1').pathname); } catch {
      res.writeHead(400); res.end(); return;
    }
    const status = /^\/__status\/(\d{3})\//.exec(p);
    if (status) { res.writeHead(+status[1], { 'content-type': 'text/html' }); res.end('<!doctype html><title>error</title>'); return; }
    let file = path.join(base, p);
    if (file !== base && !file.startsWith(base + path.sep)) { res.writeHead(403); res.end(); return; }
    try { if (fs.statSync(file).isDirectory()) file = path.join(file, 'index.html'); } catch { /* not found below */ }
    if (!fs.existsSync(file) && !path.extname(file) && fs.existsSync(`${file}.html`)) file = `${file}.html`;
    fs.readFile(file, (err, data) => {
      if (err) { res.writeHead(404, { 'content-type': 'text/plain' }); res.end('not found'); return; }
      res.writeHead(200, { 'content-type': TYPES[path.extname(file).toLowerCase()] || 'application/octet-stream' });
      res.end(data);
    });
  });
  return new Promise((resolve) => server.listen(port, '127.0.0.1', () => resolve(server)));
}

module.exports = { serve };
