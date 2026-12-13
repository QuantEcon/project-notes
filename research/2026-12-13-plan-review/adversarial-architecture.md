## Adversarial review: architecture and build

Web checks were partial; several facts below remain unverified. Local evidence comes from `/home/user/quantecon/quantecon-theme.mystmd`.

| Decision | Verdict | Strongest objection | Do instead |
|---|---|---|---|
| Git repo as database | Keep | At ~0.55 MB per legacy notebook (58 MB / 106), 1,000 notebooks is ~550 MB before edits, and each edit re-stores base64 outputs. `git-metadata.mjs` needs full history, which conflicts with shallow CI clones. | Cap notebook size (e.g. 5 MB) and use blobless clones (`--filter=blob:none`). Skip LFS. Never commit counts. |
| Hybrid storage (file here or pinned pointer) | Change | Pointers contradict the plan's goal that "the whole site can be cloned and rebuilt anywhere". A deleted repo or a garbage-collected SHA loses the page at the next cold build, since the Actions cache is not durable storage. It also doubles the validation, fetch and launch-button paths. | Use one model: always vendor a copy. Keep `source: {repo, path, ref}` as optional provenance that drives the notebook.link button and an "upstream" link. |
| MyST as renderer | Spike | The legacy content is plain Jupyter (MathJax, raw HTML, Julia/R), not MyST, so cross-references and directives buy little. KaTeX and MyST parsing may break third-party maths. Ten notebooks is too small a sample. | Render all 106 with a written pass criterion. Bake off against Quarto (or nbconvert fragments in Astro), as meta-345 section 5.3 originally proposed. Its addendum dropped the bake-off on ecosystem grounds, not on evidence. |
| Custom fourth theme (15 components, T0–T8) | Change | This is two to three months of React for ~100 pages, and MyST has no native listing. `myst-listing` is described by its own maintainers as an experiment. Generating Markdown listing pages and routing data through the AST fights the "theme only renders" rule. | If MyST wins the spike, ship a thin theme: shell, NotebookHeader, NotebookCard, giscus. Build listings as theme routes over one `gallery.json`, not generated Markdown pages. Defer the rest. |
| "Incremental builds cached by content hash" | Change | I know of no mystmd feature that caches rendered pages across CI runs, so this would be custom cache code. Builds without execution should take minutes. | Do a full rebuild on every merge. Measure in the spike with 1,000 synthetic copies and optimise only if it exceeds ~10 minutes. |
| Render stored outputs, no execution | Keep | Widget, Bokeh and Plotly outputs need JavaScript and will degrade. | Define a static-fallback policy per MIME type and state it in the contributor guide. |
| Untrusted HTML in outputs | Change | "Stripped at render time" depends on one theme. The strict allowlist sanitiser exists only in `themes/manual/app/outputHtml.server.ts`, not in `packages/common`. Raw HTML in markdown cells is not obviously covered. | Sanitise or reject at ingestion in CI as well (`application/javascript`, widget state, `<script>`). Move the sanitiser to common and add a meta CSP. A separate production origin is unnecessary because the site holds no credentials. Unreviewed PR previews must not be served under quantecon.org. |
| Issue form opens a PR by workflow | Spike | PRs created with `GITHUB_TOKEN` do not trigger other workflows. With an App token or PAT, untrusted content sits on an in-repo branch, so the "fork PRs get no secrets" defence in section 6.5 no longer applies. | Design this path explicitly: `pull_request` workflows with no secrets, and a privileged `workflow_run` that handles only built artefacts. Or drop the form from v1 and take PRs only. |
| GitHub Pages hosting | Keep for production | It has no response headers (CSP by meta only), no real redirects, and no PR previews. Cloudflare Pages also does not build previews for fork PRs (confirmed in its docs), and its free plan caps a site at 20,000 files, which a MyST export with per-output files may exceed at scale. | Build in Actions so the output is host-neutral. Use Pages for production, with meta-refresh stubs for the ~106 legacy URLs. Publish previews by direct upload to a `*.pages.dev` project from `workflow_run`. Avoid Netlify. |
| Pagefind | Change | The workspace already ships MyST search (`@myst-theme/search-minisearch`, shared `Search.tsx`), so Pagefind is a second index. Facets come from `gallery.json` anyway. | Use built-in search for v1. Add Pagefind only if the index is too large or relevance is poor at 1,000 notebooks. |
| Nightly counts with GA Data API | Change | It adds a service-account secret, a cookie-consent question, and 365 rebuilds a year to sort ~100 items. | v1 sorts by date and topic. Later, fetch reaction and comment counts in the normal build with the built-in token, weekly. Drop view counts. |

### Top 5 changes, ranked

1. **Drop the pointer model.** Vendor every notebook and keep `source` as metadata only. This removes fetch, cache, link-rot and dual-path logic while keeping the notebook.link button.
2. **Make phase 1 a real bake-off on all 106 notebooks.** Compare MyST with a thin theme against Quarto (listings, search and giscus are reportedly configuration there). Record maths and HTML failures, build time at 1,000 notebooks, output file count and site size. Set the kill criteria before starting.
3. **Cut v1 scope.** Defer the AI check and auto-merge, known-authors list, issue-form automation, reproducibility runs, Zenodo, GA views, nightly counts, discuss-this-cell, conversation links, collections, the density switch and the custom incremental cache. Maintainer review of a preview is enough at this volume.
4. **Fix the trust model before building any automation.** Sanitise at ingestion and in shared theme code. Keep previews off the quantecon.org domain. Build without privileges and deploy by `workflow_run`. Resolve the `GITHUB_TOKEN` trigger problem.
5. **Correct stale premises and add what is missing.** Section 9 still plans a MongoDB export and a server shutdown, but the site has been down since February 2025 and the source is `QuantEcon/notebook-gallery`. Add:
   - immutable slugs, and giscus mapping by a slug term rather than pathname, so URL changes do not orphan threads;
   - an RSS feed and a sitemap;
   - a takedown procedure;
   - a decision on republishing legacy notebooks with no stated licence.

### Could not verify

- Current mystmd static-export limits, base-path behaviour beyond `BASE_URL`, and build-time scaling. Search found no benchmarks.
- Whether mystmd has any cross-run cache of rendered pages. I believe not.
- Files emitted per notebook by `myst build --html`, which decides the Cloudflare 20,000-file question.
- Whether `myst-listing` runs Project Pythia's gallery in production. Search confirmed only that it is experimental and that Pythia was a design use-case.
- Quarto: listings from YAML, giscus and no-execute rendering of `.ipynb` are from memory. Build speed at 1,000 notebooks is unknown.
- GitHub Pages limits (1 GB site, 100 GB/month soft bandwidth, no custom headers) came from mirrors and memory, not the live docs page.
- Netlify's current free-tier terms.
- Actual size distribution and output types in `QuantEcon/notebook-gallery`: GitHub access was not enabled for this session, so I used only the 58 MB / 106 figure from the brief.
- Whether the sanitised loader output is the only copy of output HTML in the static export, or whether raw output files also ship in the build folder.
- Whether upstream `@myst-theme/jupyter` sanitises `text/html` in the lecture and book themes.
