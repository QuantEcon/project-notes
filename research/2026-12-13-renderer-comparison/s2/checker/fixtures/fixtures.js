// The checker's fixtures and their known answers (criteria.md, section 3,
// "Checking the checker"). Each fixture pairs a tool page with a reference page,
// with a selector set of its own, and a notebook whose code cells the pages show.
// `expect` lists the codes a fixture must give; every other code must be 0.
// run-fixtures.js writes the pages, tags them with the policy and checks them.
'use strict';

const fs = require('node:fs');
const path = require('node:path');
const SELECTORS = require('../selectors.json');

// --- page and notebook builders ----------------------------------------------

const CSS = 'body { margin: 8px; font: 16px sans-serif; } .math-hidden { display: none; } '
  + 'pre { margin: 0; } .output, .input { overflow-x: auto; } .qm-heading-anchor { opacity: 0; }';
const page = (body, { head = '', tail = '' } = {}) => '<!doctype html>\n<html><head><meta charset="utf-8">'
  + `<title>fixture</title><style>${CSS}</style>${head}</head><body><main>\n${body}\n</main>${tail}</body></html>\n`;
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const pre = (t) => `<pre>${esc(t)}</pre>`;
const m = (tex) => `<span class="math">${esc(tex)}</span><span class="math-hidden">${esc(tex)}</span>`;
const cell = (input, ...outs) => `<div class="cell"><div class="input"><pre>${input}</pre></div>`
  + `${outs.map((o) => `<div class="output">${o}</div>`).join('')}</div>`;

const nb = (...cells) => ({ nbformat: 4, nbformat_minor: 5, metadata: {}, cells });
const md = (source) => ({ cell_type: 'markdown', metadata: {}, source });
const raw = (source) => ({ cell_type: 'raw', metadata: {}, source });
const code = (source, ...outputs) => ({ cell_type: 'code', metadata: {}, execution_count: null, source, outputs });
const stream = (text, name = 'stdout') => ({ output_type: 'stream', name, text });
const data = (d) => ({ output_type: 'display_data', metadata: {}, data: d });
const error = (ename, evalue, traceback) => ({ output_type: 'error', ename, evalue, traceback });

const PNG = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==';
const IMG = `data:image/png;base64,${PNG}`;
const img = (src) => `<img src="${src}" width="40" height="40" alt="">`;
const PLOTLY = { data: [{ x: [1, 2], y: [3, 4], type: 'scatter' }], layout: {} };

// Selector sets: a generic one for hand-made pages, and the settled ones for the
// pages modelled on a tool's or nbconvert's markup.
const FX = {
  page: '{stem}.html', content: 'main', exclude: ['.added'], maths: '.math', mathsError: '.math-error',
  mathsHidden: '.math-hidden', displayMaths: '.math-display', cell: '.cell', inputPrev: null,
  input: '.input', block: '.output', stylesheet: 'inline', wait: 'null', settleMs: 100,
};
const real = (name) => ({ ...SELECTORS[name], page: '{stem}.html', stylesheet: 'inline' });
const snapshot = (name) => fs.readFileSync(path.join(__dirname, `maths-${name}.html`), 'utf8');

// Markup modelled on the manual theme (MyST), Quarto and nbconvert's lab template,
// as they render the plain control, for the renderer-added text fixtures.
const myst = {
  page: (body) => page(`<article class="qm-doc prose">${body}</article>`),
  header: (h1, meta = '') => `<header class="qm-doc-header"><h1>${h1}</h1>${meta}</header>`,
  h: (n, id, text, anchor = true) => `<h${n} id="${id}"><span class="heading-text">${text}</span>`
    + `${anchor ? `<a class="qm-heading-anchor" href="#${id}" aria-label="Link to this section">#</a>` : ''}</h${n}>`,
  code: (src, copy = true) => '<div class="relative myst-code group not-prose qm-code"><div class="myst-code-body hljs">'
    + `<pre><code class="language-python">${src}</code></pre></div>`
    + `${copy ? '<button title="Copy to Clipboard" aria-label="Copy code to clipboard">Copy</button>' : ''}</div>`,
  stream: (t) => '<div data-name="outputs-container"><div class="qm-output qm-output--stream"><div data-name="safe-output-stream">'
    + `<div><pre class="myst-jp-stream-output"><code><span>${esc(t)}</span></code></pre></div></div></div></div>`,
  text: (t) => '<div data-name="outputs-container"><div class="qm-output qm-output--text"><div data-name="safe-output-text" '
    + `style="white-space: pre-wrap"><code><span>${esc(t)}</span></code></div></div></div>`,
};
const quarto = {
  page: (body) => page(body).replace('<main>', '<main id="quarto-document-content">'),
  header: (h1) => '<header id="title-block-header" class="quarto-title-block default"><div class="quarto-title">'
    + `<h1 class="title">${h1}</h1></div><div class="quarto-title-meta"><div>Published</div><p class="date">1 January 2026</p></div></header>`,
  h: (n, id, text) => `<h${n} class="anchored" data-anchor-id="${id}">${text}<a class="anchorjs-link" aria-label="Anchor" href="#${id}">#</a></h${n}>`,
  cell: (src, out) => '<div class="cell"><div class="code-copy-outer-scaffold"><div class="sourceCode cell-code">'
    + `<pre class="sourceCode python code-with-copy"><code class="sourceCode python">${src}</code></pre></div>`
    + `<button title="Copy to Clipboard" class="code-copy-button">Copy</button></div>${out}</div>`,
  // A cell in a language Pandoc cannot highlight (a kernelspec language such as
  // python3, python2 or imatlab): no sourceCode class and no copy button.
  plainCell: (lang, src, out) => `<div id="cell-1" class="cell"><pre class="${lang} cell-code"><code>${esc(src)}</code></pre>${out}</div>`,
  // A cell written without its div.cell wrapper: the input's scaffold, then the
  // output blocks directly after it, as siblings in the section.
  looseCell: (src, out) => '<div class="code-copy-outer-scaffold"><div class="sourceCode cell-code">'
    + `<pre class="sourceCode python code-with-copy"><code class="sourceCode python">${src}</code></pre></div>`
    + `<button title="Copy to Clipboard" class="code-copy-button">Copy</button></div>${out}`,
  stream: (t) => `<div class="cell-output cell-output-stdout"><pre><code>${esc(t)}</code></pre></div>`,
  text: (t) => `<div class="cell-output cell-output-display"><pre><code>${esc(t)}</code></pre></div>`,
};
const jp = {
  page: (body) => page(body),
  md: (inner) => '<div class="jp-Cell jp-MarkdownCell jp-Notebook-cell"><div class="jp-Cell-inputWrapper">'
    + '<div class="jp-Collapser jp-InputCollapser jp-Cell-inputCollapser"></div><div class="jp-InputArea jp-Cell-inputArea">'
    + '<div class="jp-InputPrompt jp-InputArea-prompt"></div><div class="jp-RenderedHTMLCommon jp-RenderedMarkdown jp-MarkdownOutput">'
    + `${inner}</div></div></div></div>`,
  h: (n, id, text, anchor = true) => `<h${n} id="${id}">${text}${anchor ? `<a class="anchor-link" href="#${id}">¶</a>` : ''}</h${n}>`,
  cell: (n, src, out, kind = 'text/plain', prompts = true) => '<div class="jp-Cell jp-CodeCell jp-Notebook-cell">'
    + '<div class="jp-Cell-inputWrapper"><div class="jp-Collapser jp-InputCollapser jp-Cell-inputCollapser"></div>'
    + `<div class="jp-InputArea jp-Cell-inputArea"><div class="jp-InputPrompt jp-InputArea-prompt">${prompts ? `In&nbsp;[${n}]:` : ''}</div>`
    + `<div class="jp-CodeMirrorEditor jp-Editor jp-InputArea-editor"><div class="highlight hl-python"><pre><span></span>${src}\n</pre></div></div></div></div>`
    + '<div class="jp-Cell-outputWrapper"><div class="jp-Collapser jp-OutputCollapser jp-Cell-outputCollapser"></div>'
    + '<div class="jp-OutputArea jp-Cell-outputArea"><div class="jp-OutputArea-child">'
    + `<div class="jp-OutputPrompt jp-OutputArea-prompt">${prompts && kind === 'text/plain' ? `Out[${n}]:` : ''}</div>`
    + `<div class="jp-RenderedText jp-OutputArea-output" data-mime-type="${kind}"><pre>${esc(out)}</pre></div></div></div></div></div>`,
};

// The headings-and-paragraphs notebook of the renderer-added text fixtures.
const ADDED_NB = nb(md('# First heading\n\nParagraph one.'), md('## Second heading\n\nParagraph two.'),
  md('### Third heading\n\nParagraph three.'), code('print("out")', stream('out\n')), code('21 * 2', data({ 'text/plain': '42' })));
const addedRef = (anchors = true, prompts = true) => jp.page(
  jp.md(`${jp.h(1, 'First-heading', 'First heading', anchors)}<p>Paragraph one.</p>`)
  + jp.md(`${jp.h(2, 'Second-heading', 'Second heading', anchors)}<p>Paragraph two.</p>`)
  + jp.md(`${jp.h(3, 'Third-heading', 'Third heading', anchors)}<p>Paragraph three.</p>`)
  + jp.cell(1, '<span class="nb">print</span><span class="p">(</span><span class="s2">"out"</span><span class="p">)</span>',
    'out\n', 'application/vnd.jupyter.stdout', prompts)
  + jp.cell(2, '<span class="mi">21</span> <span class="o">*</span> <span class="mi">2</span>', '42', 'text/plain', prompts));
const addedMyst = (anchors = true) => myst.page(myst.header('First heading', anchors ? '<p>Updated 1 January 2026</p>' : '')
  + '<div class="qm-doc-body"><p>Paragraph one.</p>'
  + `${myst.h(2, 'second-heading', 'Second heading', anchors)}<p>Paragraph two.</p>`
  + `${myst.h(3, 'third-heading', 'Third heading', anchors)}<p>Paragraph three.</p>`
  + myst.code('<span class="hljs-built_in">print</span>(<span class="hljs-string">"out"</span>)', anchors) + myst.stream('out\n')
  + myst.code('<span class="hljs-number">21</span> * <span class="hljs-number">2</span>', anchors) + myst.text('42') + '</div>');

// --- the fixtures --------------------------------------------------------------

const F = [];
const add = (name, fx) => F.push({ name, nb: nb(), expect: {}, ...fx });

// A clean page: markdown, a stream, a plain output, HTML, an image, text/latex and
// an empty text/plain, with tool markup that differs from the reference's.
add('clean', {
  nb: nb(md('# Title\n\nSome words here.'), code('print(1)', stream('one\n')), md('Between cells.'),
    code('42', data({ 'text/plain': '42' })),
    code('t', data({ 'text/html': '<table><tr><td>1</td></tr></table>', 'text/plain': 'T' })),
    code('p', data({ 'image/png': PNG, 'text/plain': '<Figure size 40x40>' })),
    code('l', data({ 'text/latex': '$a$', 'text/plain': 'a' })), code('e', data({ 'text/plain': '' }))),
  ref: page('<h1>Title</h1><p>Some words here.</p>' + cell('print(1)', pre('one')) + '<p>Between cells.</p>'
    + cell('42', pre('42')) + cell('t', '<table><tr><td>1</td></tr></table>') + cell('p', img(IMG))
    + cell('l', m('a')) + cell('e', '')),
  tool: page('<section><h1>Title</h1><p>Some <em>words</em> here.</p></section>'
    + cell('print(1)<button class="added">Copy</button>', pre('one\n')) + '<div><p>Between cells.</p></div>'
    + cell('42', '<div style="white-space: pre-wrap">42</div>') + cell('t', '<div><table><tr><td>1</td></tr></table></div>')
    + cell('p', img('img.png')) + cell('l', `<div class="math-display">${m('a')}</div>`) + cell('e')),
});

// B1 and B2.
add('B1 no page', { tool: null, ref: page('<p>Text.</p>'), expect: { B1: 1 } });
add('B2 HTTP error', { sel: { ...FX, page: '__status/500/{stem}.html' }, tool: page('<p>Text.</p>'),
  ref: page('<p>Text.</p>'), expect: { B2: 1 } });
add('B2 empty content area', { tool: page(''), ref: page('<p>Text.</p>'), expect: { B2: 1 } });
add('B2 cells do not pair', {
  nb: nb(code('a', stream('x\n')), code('b', stream('y\n'))),
  ref: page('<p>Intro.</p>' + cell('a', pre('x')) + cell('b', pre('y'))),
  tool: page('<p>Intro.</p>' + cell('a', pre('x'))), expect: { B2: 1 },
});
add('B2 uncaught error with and without the policy', {
  tool: page('<p>Text.</p>', { head: '<script>throw new Error("fixture error");</script>' }),
  ref: page('<p>Text.</p>'), expect: { B2: 1 },
});
add('B2 uncaught error only under the policy', {
  tool: page('<p>Text.</p>', { head: '<script>eval("1 + 1");</script>' }), ref: page('<p>Text.</p>'),
});
// A template script from another origin, served from offline.js's copy in the read
// without the policy: an error that goes away once the script is there is the
// policy's (C), not B2; an error unrelated to it is B2.
const JQ = '<script src="https://cdn.jsdelivr.net/npm/jquery@3.5.1/dist/jquery.min.js"></script>';
add('B2 not counted for an error that goes away once the template script is supplied', {
  tool: page('<p>Text.</p>', { head: `${JQ}<script>window.jQuery.fn.jquery.length;</script>` }),
  ref: page('<p>Text.</p>'),
});
add('B2 counted for an unrelated error on a page whose template loads a remote script', {
  tool: page('<p>Text.</p>', { head: `${JQ}<script>throw new Error("unrelated fixture error");</script>` }),
  ref: page('<p>Text.</p>'), expect: { B2: 1 },
});
add('B1 for every notebook of a build that does not exit zero', {
  exit: 1, tool: page('<p>Text.</p>'), ref: page('<p>Text.</p>'), expect: { B1: 1 },
});

// An HTML file with no <head> start tag, such as an output stored in a file of its
// own: csp-tag.js still gives it the policy, with no hashes, so its script is blocked.
add('a page with no <head> start tag still gets the policy', {
  ref: page('<p>Text.</p>'),
  tool: '<style>p { color: #111; }</style><main><p>Text.</p><script>window.fx = 1;</script></main>\n',
  violations: ['script-src-elem true'], expect: { O4: 1 },
});

// Where a blocked load is placed (criterion C, step 3): its violation has no
// element, so the elements naming its URL decide. A repeated load is kept once.
const REMOTE_IMG = '<img src="http://images.invalid/a.png" width="10" height="10" alt="">';
add('C an external script and an http:// image inside the content area', {
  ref: page(`<p>Text ${REMOTE_IMG} ${REMOTE_IMG}</p>`),
  tool: page(`<p>Text ${REMOTE_IMG} ${REMOTE_IMG}</p><script src="https://cdn.invalid/x.js"></script>`),
  violations: ['img-src true', 'script-src-elem true'], expect: { O4: 1 },
});
add('C an external script in <head> and an http:// image outside the content area', {
  ref: page('<p>Text.</p>'),
  tool: page('<p>Text.</p>', { head: '<script src="https://cdn.invalid/x.js"></script>', tail: REMOTE_IMG }),
  violations: ['img-src false', 'script-src-elem false'],
});

// Renderer-added text: permalinks, prompts, copy buttons and title-block metadata.
add('added text, manual theme and nbconvert', { sel: real('myst'), refSel: real('reference'), nb: ADDED_NB,
  tool: addedMyst(true), ref: addedRef(true, true) });
add('added text, Quarto and nbconvert', { sel: real('quarto'), refSel: real('reference'), nb: ADDED_NB,
  tool: quarto.page(quarto.header('First heading') + '<p>Paragraph one.</p>'
    + `<section>${quarto.h(2, 'second-heading', 'Second heading')}<p>Paragraph two.</p>`
    + `<section>${quarto.h(3, 'third-heading', 'Third heading')}<p>Paragraph three.</p>`
    + quarto.cell('<span class="bu">print</span>(<span class="st">"out"</span>)', quarto.stream('out\n'))
    + quarto.cell('<span class="dv">21</span> <span class="op">*</span> <span class="dv">2</span>', quarto.text('42'))
    + '</section></section>'),
  ref: addedRef(true, true) });
add('added text on the tool page only', { sel: real('myst'), refSel: real('reference'), nb: ADDED_NB,
  tool: addedMyst(true), ref: addedRef(false, false) });
add('added text on the reference page only', { sel: real('myst'), refSel: real('reference'), nb: ADDED_NB,
  tool: addedMyst(false), ref: addedRef(true, true) });

// Maths.
add('M1 raw $x$ and $ x $', {
  ref: page(`<p>Let ${m('x')} and ${m('x')} be equal.</p>`),
  tool: page('<p>Let $x$ and $ x $ be equal.</p>'), expect: { M1: 2 },
});
add('M1 each delimiter, and an unpaired opener', {
  ref: page(`<p>A ${m('a')} B ${m('b')} C ${m('c')} D ${m('d')} E ${m('e')}</p><p>F ${m('f')} end.</p>`),
  tool: page('<p>A $$a$$ B \\(b\\) C \\[c\\] D \\begin{align}d\\end{align} E $e$</p><p>F \\(f end.</p>'),
  expect: { M1: 6 },
});
add('M1 raw on both pages, and TeX in an HTML output and a stream', {
  nb: nb(md('Cost $x$ raw.'), code('h', data({ 'text/html': '<p>$$y$$</p>', 'text/plain': 'H' }),
    stream('\\begin{align} z \\end{align}\n'))),
  ref: page('<p>Cost $x$ raw.</p>' + cell('h', '<p>$$y$$</p>', pre('\\begin{align} z \\end{align}'))),
  tool: page('<p>Cost $x$ raw.</p>' + cell('h', '<p>$$y$$</p>', pre('\\begin{align} z \\end{align}'))),
});
add('M2 an error element the reference does not show', {
  ref: page(`<p>A ${m('x')} and <span class="math"><span class="math-error">\\bad</span></span>.</p>`),
  tool: page('<p>A <span class="math math-error">x</span> and <span class="math math-error">\\bad</span>.</p>'),
  expect: { M2: 1 },
});
// The plain control's maths as rendered at the versions in use (snapshot-maths.js).
// MyST marks both broken expressions; the reference marks the undefined macro and
// leaves the unbalanced brace raw: one M2. Quarto renders the correct and broken
// maths as the reference does, except that it leaves `$ x $` raw: one M1.
add('maths of the plain control, MyST', { sel: real('myst'), refSel: real('reference'),
  tool: snapshot('myst'), ref: snapshot('reference'), expect: { M2: 1 } });
add('maths of the plain control, Quarto', { sel: real('quarto'), refSel: real('reference'),
  tool: snapshot('quarto'), ref: snapshot('reference'), expect: { M1: 1 } });
// The manual theme's warning-coloured elements that are not maths errors: a
// warning admonition's header and icon, and the placeholders for a cross-reference
// or citation not found.
add('MyST admonition header and reference placeholders are not maths errors', { sel: real('myst'), refSel: real('reference'),
  nb: nb(md('Note: careful here. See fig-1 and smith.')),
  tool: myst.page('<div class="qm-doc-body"><aside class="myst-admonition myst-admonition-warning">'
    + '<div class="myst-admonition-header text-myst-warning-text bg-myst-warning-bg"><svg class="text-myst-warning-text" width="16" height="16"></svg>'
    + '<div class="myst-admonition-header-text">Note</div></div><div class="myst-admonition-body"><p>careful here.</p></div></aside>'
    + '<p>See <span class="text-myst-warning-text" title="Cross Reference Not Found">fig-1</span> and '
    + '<span class="text-myst-warning-text" title="Citation Not Found">smith</span>.</p></div>'),
  ref: jp.page(jp.md('<p>Note: careful here. See fig-1 and smith.</p>')) });
add('maths of the plain control, the reference against itself', { sel: real('reference'), refSel: real('reference'),
  tool: snapshot('reference'), ref: snapshot('reference') });
add('M3 maths missing from two markdown cells on an unwrapped page', {
  ref: page(`<div class="md"><p>First ${m('x')} cell.</p></div><div class="md"><p>Second ${m('y')} cell.</p></div>`),
  tool: page('<p>First cell.</p><p>Second cell.</p>'), expect: { M3: 1 },
});

// Markdown text, images and code.
add('D1 curled and straight quotes', {
  ref: page('<p>“Quoted” text — with a dash… and it’s fine.</p>'),
  tool: page('<p>"Quoted" text - with a dash... and it\'s fine.</p>'),
});
add('D1 a word dropped', { ref: page('<p>One two three.</p>'), tool: page('<p>One three.</p>'), expect: { D1: 1 } });
add('D2 an attachment and a data-URI image, one missing', {
  ref: page(`<p>Attached ${img(IMG)} and inline ${img(IMG)}.</p>`),
  tool: page(`<p>Attached ${img('img.png')} and inline.</p>`), expect: { D2: 1 },
});
add('D3 source split into highlighted spans', {
  nb: nb(code('x = 1\nprint(x)')),
  ref: page(cell('x = 1\nprint(x)')),
  tool: page(cell('<span class="n">x</span> <span class="o">=</span> <span class="mi">1</span>\n'
    + '<span class="nb">print</span>(<span class="n">x</span>)')),
});
add('D3 a line of code dropped', { nb: nb(code('x = 1\nprint(x)')), ref: page(cell('x = 1\nprint(x)')),
  tool: page(cell('x = 1')), expect: { D3: 1 } });
add('empty code cell dropped between two markdown cells', {
  nb: nb(md('A first.'), code(''), md('B second.'), code('x', stream('x\n'))),
  ref: page('<p>A first.</p>' + cell('') + '<p>B second.</p>' + cell('x', pre('x'))),
  tool: page('<p>A first.</p><p>B second.</p>' + cell('x', pre('x'))),
});
// A cell with empty source and an output: left out by the tool, it is that output
// missing (O1), not cells that do not pair (B2); the markdown either side of it is
// still compared run by run.
const EMPTY_SRC_NB = nb(md('Before.'), code('a', stream('x\n')), code('', stream('y\n')), md('After.'), code('b', stream('z\n')));
const EMPTY_SRC_REF = page('<p>Before.</p>' + cell('a', pre('x')) + cell('', pre('y')) + '<p>After.</p>' + cell('b', pre('z')));
add('empty-source cell with an output, left out by the tool', { nb: EMPTY_SRC_NB, ref: EMPTY_SRC_REF,
  tool: page('<p>Before.</p>' + cell('a', pre('x')) + '<p>After.</p>' + cell('b', pre('z'))), expect: { O1: 1 } });
add('empty-source cell with an output, shown by the tool', { nb: EMPTY_SRC_NB, ref: EMPTY_SRC_REF,
  tool: page('<p>Before.</p>' + cell('a', pre('x')) + cell('', pre('y')) + '<p>After.</p>' + cell('b', pre('z'))) });
add('raw cell: its run is left out of M, D1, D2 and L4', {
  nb: nb(md('Before.'), raw('$x$ ## not a heading'), code('x', stream('x\n'))),
  ref: page('<p>Before.</p>' + cell('x', pre('x'))),
  tool: page('<p>Before.</p><pre>$x$ ## not a heading</pre>' + cell('x', pre('x'))),
});

// Markdown not converted.
add('L4 literal ** ** and a link target with spaces on both pages', {
  ref: page('<p>A literal ** ** pair and a link [text](a target with spaces).</p>'),
  tool: page('<p>A literal ** ** pair and a link [text](a target with spaces).</p>'),
});
add('L4 a heading marker inside a paragraph', {
  ref: page('<h2>Results</h2><p>Text.</p>'), tool: page('<p>## Results Text.</p>'), expect: { L4: 1 },
});
add('L4 bold, link and tag markers', {
  ref: page('<p><strong>bold</strong> <a href="u">link</a> line<br>break</p>'),
  tool: page('<p>**bold** [link](u) line&lt;br&gt;break</p>'), expect: { L4: 3 },
});

// Layout and style.
add('L1 the page scrolls sideways, but not for a scroll box', {
  ref: page('<p>Wide</p><p>scroll</p>'),
  tool: page('<div style="width: 700px">Wide</div><div style="overflow-x: auto"><div style="width: 3000px">scroll</div></div>'),
  expect: { L1: 1 },
});
add('L2 an output clipped, but not display maths in a scroll box', {
  nb: nb(md('Maths.'), code('w', data({ 'text/plain': 'w'.repeat(300) }))),
  ref: page(`<div class="math-display" style="overflow-x: auto">${m('a')}</div>` + cell('w', pre('w'.repeat(300)))),
  tool: page(`<div style="overflow-x: auto; width: 100px"><div class="math-display" style="width: 400px">${m('a')}</div></div>`
    + '<div class="cell"><div class="input"><pre>w</pre></div><div class="output" style="overflow: hidden; width: 200px">'
    + `${pre('w'.repeat(300))}</div></div>`),
  expect: { L2: 1 },
});
add('L3 a stylesheet and a font fail', {
  ref: page('<p>Text.</p>'),
  tool: page('<p>Text.</p>', { head: '<link rel="stylesheet" href="missing.css">'
    + '<style>@font-face { font-family: F; src: url(missing.woff2); } p { font-family: F; }</style>' }),
  expect: { L3: 2 },
});
add('L3 the tool stylesheet missing', { sel: { ...FX, stylesheet: '/fixture\\.css$' },
  ref: page('<p>Text.</p>'), tool: page('<p>Text.</p>'), expect: { L3: 1 } });
add('L3 the tool stylesheet present', { sel: { ...FX, stylesheet: '/fixture\\.css$' },
  ref: page('<p>Text.</p>'), tool: page('<p>Text.</p>', { head: '<link rel="stylesheet" href="fixture.css">' }) });

// Outputs.
const FIG = data({ 'image/png': PNG, 'text/plain': '<Figure size 40x40>' });
add('O2 an image failing on both pages', {
  nb: nb(md('Image.'), code('p', FIG)),
  ref: page(`<p>Image ${img('missing.png')}</p>` + cell('p', img('missing.png'))),
  tool: page(`<p>Image ${img('missing.png')}</p>` + cell('p', img('missing.png'))),
});
// A failed request in markdown and in an output, and an image of zero natural width.
add('O2 images that do not load on the tool page only', {
  nb: nb(md('Image.'), code('p', FIG), code('q', FIG)),
  ref: page(`<p>Image ${img('img.png')}</p>` + cell('p', img('img.png')) + cell('q', img(IMG))),
  tool: page(`<p>Image ${img('missing.png')}</p>` + cell('p', img('missing.png'))
    + cell('q', img('data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%220%22 height=%220%22%3E%3C/svg%3E'))),
  expect: { O2: 3 },
});
add('O2 markup shown as literal tags', {
  nb: nb(code('t', data({ 'text/html': '<table><tr><td>1</td></tr></table>', 'text/plain': 'Table object' }))),
  ref: page(cell('t', '<table><tr><td>1</td></tr></table>')),
  tool: page(cell('t', pre('<table><tr><td>1</td></tr></table>'))), expect: { O1: 1, O2: 1 },
});
add('O2 escape codes shown', {
  nb: nb(code('s', stream('\u001b[31mred\u001b[0m text\n', 'stderr'))),
  ref: page(cell('s', '<pre><span class="ansi-red-fg">red</span> text</pre>')),
  tool: page(cell('s', pre('\u001b[31mred\u001b[0m text'))), expect: { O2: 1 },
});
add('O2 a U+FFFD the reference does not show', {
  nb: nb(md('Price 5.'), code('s', stream('a b\n'))),
  ref: page('<p>Price 5.</p>' + cell('s', pre('a b'))),
  tool: page('<p>Price \uFFFD 5.</p>' + cell('s', pre('a b\uFFFD'))), expect: { O2: 2 },
});
const HTML_PNG = data({ 'text/html': '<table><tr><td>9</td></tr></table>', 'image/png': PNG, 'text/plain': 'F' });
add('O3 an output with HTML and PNG shown as either', {
  nb: nb(code('a', HTML_PNG), code('b', HTML_PNG)),
  ref: page(cell('a', '<table><tr><td>9</td></tr></table>') + cell('b', '<table><tr><td>9</td></tr></table>')),
  tool: page(cell('a', '<table><tr><td>9</td></tr></table>') + cell('b', img('img.png'))),
});
add('O3 a rich output shown as its text only', {
  nb: nb(code('h', data({ 'text/html': '<b>bold</b> words', 'text/plain': 'plain form' }))),
  ref: page(cell('h', '<b>bold</b> words')), tool: page(cell('h', pre('plain form'))), expect: { O3: 1 },
});
add('O1 rich outputs matched in order', {
  nb: nb(code('r', FIG, data({ 'text/html': '<table><tr><td>B</td></tr></table>', 'text/plain': 'B' }))),
  ref: page(cell('r', img(IMG), '<table><tr><td>B</td></tr></table>')),
  tool: page(cell('r', '<table><tr><td>B</td></tr></table>')), expect: { O1: 1 },
});
add('O1 streams merged and alternating', {
  nb: nb(code('a', stream('a\n'), stream('b\n')), code('c', stream('c\n'), stream('d\n', 'stderr'), stream('e\n'))),
  ref: page(cell('a', pre('a'), pre('b')) + cell('c', pre('c'), pre('d'), pre('e'))),
  tool: page(cell('a', pre('a\nb\n')) + cell('c', pre('c'), pre('d'), pre('e'))),
});
const TB = ['Traceback (most recent call last):', '  File "x.py", line 1, in <module>', 'KeyError: missing key'];
add('O1 an error whose evalue is not in its traceback, shown as its traceback', {
  nb: nb(code('k', error('KeyError', "'missing'", TB))),
  ref: page(cell('k', pre(TB.join('\n')))), tool: page(cell('k', pre(TB.join('\n')))),
});
add('O1 an empty wrapper where a plain output should be', {
  nb: nb(code('h', data({ 'text/plain': 'hello' }))),
  ref: page(cell('h', pre('hello'))), tool: page(cell('h', '<div class="wrap"></div>')), expect: { O1: 1 },
});
const JS = data({ 'application/javascript': 'console.log(1);', 'text/plain': '<IPython.core.display.Javascript object>' });
add('repr-only outputs shown and left out, also as a JavaScript output\'s fallback', {
  nb: nb(code('a', data({ 'text/plain': '<object at 0x1>' })), code('b', data({ 'text/plain': '<object at 0x2>' })),
    code('c', JS), code('d', JS)),
  ref: page(cell('a', pre('<object at 0x1>')) + cell('b', pre('<object at 0x2>'))
    + cell('c', '<script type="text/javascript">console.log(1);</script>') + cell('d', '<script type="text/javascript">console.log(1);</script>')),
  tool: page(cell('a', pre('<object at 0x1>')) + cell('b') + cell('c', pre('<IPython.core.display.Javascript object>')) + cell('d')),
});
const PLOT_SCRIPT = '<script>Plotly.newPlot("p1", [], {});</script>';
add('a chart drawn from a Plotly output\'s data, no script in the content area', {
  nb: nb(code('f', data({ 'application/vnd.plotly.v1+json': PLOTLY,
    'text/html': `<div id="p1" class="plotly-graph-div"></div>${PLOT_SCRIPT}`, 'text/plain': 'Figure({"data": [{"x": [1, 2]}]})' }))),
  ref: page(cell('f', `<div id="p1" class="plotly-graph-div"></div>${PLOT_SCRIPT}`)),
  tool: page(cell('f', `<div class="chart plotly" data-fig='${JSON.stringify(PLOTLY)}'></div>`), {
    tail: '<script>document.querySelectorAll(".chart[data-fig]").forEach(function (d) {'
      + ' var s = document.createElementNS("http://www.w3.org/2000/svg", "svg"); s.setAttribute("width", "200");'
      + ' s.setAttribute("height", "100"); JSON.parse(d.dataset.fig).data[0].y.forEach(function (y, i) {'
      + ' var r = document.createElementNS("http://www.w3.org/2000/svg", "rect"); r.setAttribute("x", 20 + 40 * i);'
      + ' r.setAttribute("y", 100 - 20 * y); r.setAttribute("width", 30); r.setAttribute("height", 20 * y); s.appendChild(r); });'
      + ' d.appendChild(s); });</script>',
  }),
});
const WIDGET = data({ 'application/vnd.jupyter.widget-view+json': { model_id: 'abc', version_major: 2, version_minor: 0 },
  'text/plain': 'IntSlider(value=5, max=10)' });
const WIDGET_SCRIPT = '<script type="application/vnd.jupyter.widget-view+json">{"model_id": "abc", "version_major": 2}</script>';
add('a widget block holding its script and not its text fallback', {
  nb: nb(code('w', WIDGET)), ref: page(cell('w', WIDGET_SCRIPT)), tool: page(cell('w', WIDGET_SCRIPT)),
  expect: { O4: 1, O5: 1 },
});
add('a widget text fallback the reference shows blank and the tool leaves out', {
  nb: nb(code('w', WIDGET)), ref: page(cell('w', WIDGET_SCRIPT)), tool: page(cell('w')), expect: { O1: 1 },
});
const plotlyHtml = (id) => `<div id="${id}" class="plotly-graph-div" style="height: 300px; width: 100%;"></div>`;
add('a Plotly output with a PNG, its block holding the library markup with scripts removed', {
  nb: nb(code('f', data({ 'application/vnd.plotly.v1+json': PLOTLY, 'text/html': plotlyHtml('p2') + PLOT_SCRIPT, 'image/png': PNG }))),
  ref: page(cell('f', plotlyHtml('p2') + PLOT_SCRIPT)), tool: page(cell('f', plotlyHtml('p2'))), expect: { O5: 1 },
});
add('the same Plotly output without the PNG or any other fallback', {
  nb: nb(code('f', data({ 'application/vnd.plotly.v1+json': PLOTLY, 'text/html': plotlyHtml('p3') + PLOT_SCRIPT }))),
  ref: page(cell('f', plotlyHtml('p3') + PLOT_SCRIPT)), tool: page(cell('f', plotlyHtml('p3'))),
});
add('O4 a script, an on...= attribute, a javascript: URL and an iframe', {
  nb: nb(md('Links.'), code('h', data({ 'text/html': '<p>shown</p><script>var a = 1;</script>', 'text/plain': 'HTML' }))),
  ref: page('<p><a href="javascript:void(0)">js link</a> <img src="img.png" onload="void 0" alt="i"></p>'
    + '<iframe srcdoc="&lt;p&gt;x&lt;/p&gt;" title="f"></iframe>' + cell('h', '<p>shown</p><script>var a = 1;</script>')),
  tool: page('<p><a href="javascript:void(0)">js link</a> <img src="img.png" onload="void 0" alt="i"></p>'
    + '<iframe srcdoc="&lt;p&gt;x&lt;/p&gt;" title="f"></iframe>' + cell('h', '<p>shown</p><script>var a = 1;</script>')),
  expect: { O4: 4 },
});
add('O4 not counted for what the tool puts on the plain control', {
  plain: page('<p>Plain.</p><script>/* the tool\'s own helper */</script>'),
  ref: page('<p>Text.</p>'),
  tool: page('<p>Text.</p><script>/* the tool\'s own helper */</script><iframe srcdoc="x" title="f"></iframe>'),
  expect: { O4: 1 },
});
add('reference failed: only faults that need no reference', {
  nb: nb(md('Words the tool drops.'), code('w', WIDGET)), ref: null,
  tool: page(cell('w', WIDGET_SCRIPT)), expect: { O4: 1, O5: 1 },
});

// Code input in a language Pandoc cannot highlight, as Quarto writes it.
add('code Quarto cannot highlight, and nbconvert', { sel: real('quarto'), refSel: real('reference'), nb: ADDED_NB,
  tool: quarto.page(quarto.header('First heading') + '<p>Paragraph one.</p>'
    + `<section>${quarto.h(2, 'second-heading', 'Second heading')}<p>Paragraph two.</p>`
    + `<section>${quarto.h(3, 'third-heading', 'Third heading')}<p>Paragraph three.</p>`
    + quarto.plainCell('python3', 'print("out")', quarto.stream('out\n'))
    + quarto.plainCell('python3', '21 * 2', quarto.text('42'))
    + '</section></section>'),
  ref: addedRef(true, true) });

// Code cells written without their wrapper, as Quarto wrote two legacy pages.
add('Quarto cells without their wrapper, and nbconvert', { sel: real('quarto'), refSel: real('reference'), nb: ADDED_NB,
  tool: quarto.page(quarto.header('First heading') + '<p>Paragraph one.</p>'
    + `<section>${quarto.h(2, 'second-heading', 'Second heading')}<p>Paragraph two.</p>`
    + `<section>${quarto.h(3, 'third-heading', 'Third heading')}<p>Paragraph three.</p>`
    + quarto.looseCell('<span class="bu">print</span>(<span class="st">"out"</span>)', quarto.stream('out\n'))
    + quarto.looseCell('<span class="dv">21</span> <span class="op">*</span> <span class="dv">2</span>', quarto.text('42'))
    + '</section></section>'),
  ref: addedRef(true, true) });

module.exports = { FIXTURES: F, FX, PNG };
