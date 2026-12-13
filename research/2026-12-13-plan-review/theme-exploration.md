> **Superseded.** Kept as dated evidence from the review of 13 December 2026. The current design is [`docs/design.md`](../../docs/design.md); the plan is the project tracker.

# QuantEcon Notes: theme plan

Status: draft for team discussion. Last updated 2026-12-13.

Companion to [PLAN.md](plan-before-review.md). That document covers the site as a whole; this one covers the custom MyST
theme that makes it look and behave like its own site.

## 1. Summary

MyST's stock themes are built for books and articles. Their options stop at a logo, a stylesheet and a few
toggles, and MyST plugins cannot yet add renderers or page layouts. A gallery with discussion needs its own
theme.

QuantEcon already maintains one: [`QuantEcon/quantecon-theme.mystmd`](https://github.com/QuantEcon/quantecon-theme.mystmd)
is a workspace that ships three MyST themes (lecture, book and manual) from shared code. **The recommendation
is to build the Notes theme as a fourth theme in that workspace**, `themes/notes`, released as
`quantecon-theme-notes.zip` on a `notes-vX.Y.Z` tag series.

This gives Notes the existing build, release, test and upstream-tracking machinery, and shared components for
search, colour scheme, maths and SEO. What remains to build is the part that is specific to a gallery.

## 2. What exists today

Read from `quantecon-theme.mystmd` at its `manual-v0.2.1` release (13 December 2026).

| Area | What is there |
|---|---|
| Stack | React Router 8, Vite, Tailwind CSS, React 19, Node 22.22 or later |
| Upstream packages | `@myst-theme/site`, `providers`, `jupyter`, `search`, `search-minisearch`, `styles`, `common`, `prerender` (2.1.x) |
| Shared package | `packages/common` (`@quantecon/theme-common`): Document, Search, ColorSchemeToggle, LanguageSwitcher, LongCell, PageHeaderHistory, ProjectFrontmatter, ErrorBoundary, SEO and i18n helpers, self-hosted KaTeX, content-server loaders and routes |
| Themes | `themes/lecture`, `themes/book`, `themes/manual`, each a thin React Router app with its own tokens, `template.yml`, changelog and tests |
| Build-time plugin | `plugins/git-metadata.mjs`: a transform that attaches per-page git history to the page AST as `mdast.data.git_metadata` |
| Static export | Each theme has a `renderer.ts` that `myst build --html` runs, using `@myst-theme/prerender`; needs mystmd 1.11 or later |
| Tests | Unit tests, smoke tests and Playwright suites (visual regression, static export) against a fixture site per theme |
| Release | A zip attached to a GitHub Release per tag series; sites pin the release URL in `site.template` |
| Upstreaming | `UPSTREAM-CANDIDATES.yml` records features that could be contributed to `jupyter-book/myst-theme` |

Two rules from that repository shape this plan:

- **The theme only renders.** It runs over pre-built content JSON and never sees the source repository.
  Anything derived from the repository must be injected before the theme runs, by a MyST plugin or a CI step.
- **Options are declared.** The MyST CLI drops any `site.options` key not declared in `template.yml`.

## 3. Design direction

Initial mockups cover four screens: the gallery home, a notebook page, the submit page and an author page.
They are a starting point for discussion, with sample content throughout.

**Principles**

1. **The notebook is the hero.** Reading width, typography and code come first; chrome stays out of the way.
2. **Discussion is part of the page**, not an afterthought below a fold of related links.
3. **Show the work.** Gallery cards lead with the notebook's own key figure, not a stock image or an icon.
4. **One click to run.** Launch options sit beside the title on every notebook that supports them.
5. **Honest status.** Licence, version, last successful run and legacy origin are visible, not buried.

**Draft tokens used in the mockups**

| Token | Value | Use |
|---|---|---|
| Ground | `#F6F7F9` | Page background |
| Surface | `#FFFFFF` | Cards, header, notebook body |
| Ink | `#111827` | Text |
| Muted | `#4B5563` | Secondary text |
| Border | `#E3E6EB` | Dividers and card edges |
| Accent | `#3447D4` | Links, primary buttons, plot lines |
| Deep | `#1B2559` | Feature panels |
| Warm | `#C2410C` | Votes and replies |
| Positive | `#0F766E` | "Runs in browser" and run status |
| Type | Space Grotesk (headings), Inter (body), JetBrains Mono (code) | |

**Brand question for the team.** The existing QuantEcon themes use the lecture link blue `#0072bc`, and the
manual theme uses Atkinson Hyperlegible Next, IBM Plex Mono and PT Serif, all self-hosted. The mockups use a
different accent and typefaces to explore a fresh identity for Notes. The team should decide whether Notes
sits visibly inside the QuantEcon family (shared blue, shared typefaces) or has its own look with a QuantEcon
mark. Fonts will be self-hosted either way, as the manual theme does.

## 4. Pages and components

### 4.1 Page types

Every page is a MyST page, so static export and search cover it without special cases. Listing pages are
small generated Markdown files whose frontmatter names a layout; the theme picks the layout from that.

| Page | Source | Layout |
|---|---|---|
| Gallery home | Generated `index.md` | `gallery` |
| Notebook | The `.ipynb` plus injected metadata | `notebook` |
| Topic | Generated, one per topic | `listing` |
| Author | Generated, one per author | `author` |
| Collection | Hand-written Markdown listing notebook slugs | `collection` |
| Submit, About, FAQ, Code of conduct | Hand-written Markdown | `page` |
| Not found | Theme | `error` |

### 4.2 Components to build

| Component | Purpose | Notes |
|---|---|---|
| Shell: Header, Footer, Nav | Site frame, search entry, Submit button, colour toggle | Search and the toggle come from `packages/common` |
| NotebookCard | Thumbnail figure, topic, title, authors, language, counts, run badge | Used by every listing |
| GalleryControls | Sort tabs and language and topic filters | Client-side, over the gallery data file |
| CollectionTile | Curated sets on the home page | |
| NotebookHeader | Title, summary, authors, date, version, language, licence, topics | |
| LaunchPanel | Run in browser, Colab, Download, chosen per notebook | Rules in PLAN.md section 7 |
| RunStatus | "Ran successfully on <date>" badge | Only for opted-in notebooks |
| Outline | In-page contents, including Discussion | Adapt the manual theme's `Outline` |
| CellFrame | Code cell chrome: cell number, Copy, Discuss | Wraps upstream's output renderers |
| Conversation | "Notebooks in conversation": builds on, replies | See section 6 |
| Discussion | The giscus thread, vote button, sign-in prompt | `@giscus/react`; follows the colour scheme |
| ArchivedDiscussion | Read-only legacy comments and score note | Collapsed by default |
| CitePanel | Citation text, Copy BibTeX, Suggest an edit, version list | Version list from git metadata |
| AuthorHeader | Name, links, counts | |
| SubmitGuide | Route choice, checklist, what happens next | Links out to the GitHub issue form |

### 4.3 Reused from the workspace

Search, colour-scheme handling, KaTeX, long-cell collapsing, SEO and OpenGraph tags, error boundary,
content-server loaders and static routes (`sitemap.xml`, `robots.txt`, search index), and the release and
test tooling. The `git-metadata` plugin already produces the per-page history that the version list needs,
for notebooks stored in the Notes repository.

## 5. Data the theme needs

Following the workspace rule, all of it is prepared before the theme runs.

| Data | Produced by | Reaches the theme as |
|---|---|---|
| Notebook metadata (`meta.yml`) | New plugin `notes-metadata.mjs`, modelled on `git-metadata.mjs` | `mdast.data.notes` on the notebook page |
| Version history | Existing `git-metadata.mjs` | `mdast.data.git_metadata` |
| Gallery index (all notebooks, with counts) | Index script in the Notes repository | A JSON file in the site's public files |
| Thumbnails | Index script: the first figure output, or a per-topic fallback | Image files in the site's public files |
| Vote, comment and view counts | Nightly workflow | Fields in the gallery index |
| Conversation links | Index script, from `builds_on` and `replies_to` in `meta.yml` | Fields in `mdast.data.notes` |
| Archived comments | Migration script | A JSON file per legacy notebook |
| Site settings (giscus repo and category, analytics) | `myst.yml` | `site.options`, declared in `template.yml` |

## 6. New ideas

Each is optional. The last column is the extra work beyond the baseline theme.

| Idea | What the reader sees | Extra work |
|---|---|---|
| Figure-first cards | Each card shows the notebook's own key plot | Small: thumbnail extraction in the index script |
| Notebooks in conversation | A notebook can declare that it builds on or replies to another; both pages show the link | Small: two metadata fields and one component |
| Collections | Curated reading lists such as "Start here" or a reading group's sequence | Small: one page type |
| Runs-in-browser collection and badge | Readers can filter to notebooks that launch with nothing to install | Small: derived from existing metadata |
| Version history on the page | Version pill, change notes, "Suggest an edit" | Small: reuses `git-metadata` |
| Cite panel | Formatted citation and BibTeX on every notebook | Small |
| Run status | Date of the last successful scheduled run | Depends on the opt-in execution check in PLAN.md |
| Discuss this cell | A link on each code cell that starts a comment quoting that cell, and a count of comments that reference it | Medium: giscus has no per-cell threads, so this is a convention plus build-time counting |
| Keyboard search | Press `/` to search notebooks, authors and topics | Small: the shared Search component |
| Gallery density switch | Cards or a compact list | Small |

## 7. Behaviour in the browser

- **Filtering and sorting** run client-side over the gallery index, with the selection kept in the URL so a
  filtered view can be shared.
- **Discussion** loads giscus only when the section nears the viewport, so notebook pages stay fast.
- **Counts on cards** are as fresh as the last nightly build. The vote button on the notebook page reflects
  the live thread.
- **Colour scheme:** light and dark, using the shared toggle; plots that are images keep a light backing.
- **No client-side dependency for reading.** A notebook page is complete HTML from the static export;
  scripts add discussion, filtering and search.

## 8. Accessibility and quality bar

- Keyboard reachable throughout, visible focus, real buttons and links.
- Text contrast of at least 4.5:1, including small labels.
- Status never carried by colour alone: badges have text.
- Works from 360 px wide; side rails stack below the content.
- Right-to-left and translation support come with the shared package and should not be broken.
- Performance target: a notebook page is readable before any script runs.

## 9. Testing and release

Follow the workspace's conventions:

- a fixture site under `themes/notes/tests/fixture` with a handful of notebooks covering Python, Julia and R,
  a legacy notebook, and one of each page type;
- Playwright visual-regression and static-export suites, as for the manual theme;
- unit tests for helpers such as launch-target selection and filter state;
- a `CHANGELOG.md` and `notes-vX.Y.Z` tags; the Notes repository pins a release URL in `myst.yml`;
- candidates for upstream (for example a comments slot, or listing support) recorded in
  `UPSTREAM-CANDIDATES.yml`.

## 10. Work packages

In order. Sizes are relative: S is days, M is a week or two, L is several weeks for one person familiar with
the workspace.

| # | Package | Size | Depends on |
|---|---|---|---|
| T0 | Spike: scaffold `themes/notes` from the manual theme; render three notebooks; prove metadata injection, a generated listing page and static export | S | Sample notebooks from the export |
| T1 | Tokens, typography, shell (header, footer, nav, colour scheme) | M | Brand decision |
| T2 | Notebook page: header, cell frame, outline, launch panel, cite panel | M | T1, `notes-metadata` plugin |
| T3 | Gallery: card, controls, home page, topic and collection pages | M | T1, gallery index script |
| T4 | Discussion: giscus, vote button, archived discussion | S | T2, Discussions enabled |
| T5 | Author pages, submit guide, static pages, error page | S | T1 |
| T6 | Conversation links, run status, discuss-this-cell | M | T2, T4 |
| T7 | Dark mode pass, accessibility audit, phone layouts, visual-regression baseline | M | T2 to T5 |
| T8 | First release `notes-v0.1.0` and pin in the Notes repository | S | T7 |

## 11. Risks

| Risk | Mitigation |
|---|---|
| Upstream `@myst-theme` packages change under us | The workspace already tracks upstream across three themes; pin versions and upgrade together |
| A fourth theme adds maintenance load to the workspace | Keep Notes-specific code in `themes/notes`; move only general pieces into `packages/common` |
| Generated listing pages do not fit MyST's page model cleanly | Proven or disproven in T0; the fallback is theme-level routes fed by the gallery index |
| Custom page data does not survive MyST's frontmatter validation | Use the AST route the `git-metadata` plugin already uses; verify in T0 |
| giscus styling or behaviour limits the design | It runs in an iframe with its own themes; supply a custom giscus theme stylesheet, and keep the vote button outside the iframe as a link into the thread if needed |
| The design drifts from the QuantEcon family | Settle the brand question before T1 |

## 12. Questions for the team

1. Should Notes share the QuantEcon blue and typefaces, or have its own identity?
2. Is `quantecon-theme.mystmd` the right home, and who reviews a fourth theme there?
3. Which of the new ideas in section 6 are in the first release?
4. Is "discuss this cell" worth its extra work, given giscus has no per-cell threads?
5. Do author pages show activity counts, or only the list of notebooks?
6. Should collections be curated by maintainers only, or open to submissions?
7. Is dark mode required for the first release?

## 13. References

- [`QuantEcon/quantecon-theme.mystmd`](https://github.com/QuantEcon/quantecon-theme.mystmd)
- [QuantEcon manual: website themes](https://manual.quantecon.org/tools/themes.html)
- [MyST theme developer guide](https://mystmd.org/guide/theme-developer)
- [MyST website templates and options](https://mystmd.org/guide/website-templates)
- [MyST plugins](https://mystmd.org/guide/plugins)
- [`jupyter-book/myst-theme`](https://github.com/jupyter-book/myst-theme)
- [giscus](https://giscus.app)
