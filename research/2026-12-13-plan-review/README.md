# Plan review, 13 December 2026

Dated evidence for the design in [`docs/design.md`](../../docs/design.md). This folder is
frozen: it records what was read, what was tested and what was found on the day. It is
not a plan and not instructions. Later reviews get their own dated folder.

## Files

| File | Contents |
|---|---|
| [`findings.md`](findings.md) | Each earlier choice, the objection raised against it, and the outcome. |
| [`adversarial-architecture.md`](adversarial-architecture.md) | Independent review of the content model, renderer, build, hosting and search. |
| [`adversarial-community.md`](adversarial-community.md) | Independent review of discussion, votes, submission, the AI check and identity. |
| [`adversarial-run-legal-migration.md`](adversarial-run-legal-migration.md) | Independent review of running notebooks, licences, migration, analytics and sequencing. |
| [`adversarial-final-plan.md`](adversarial-final-plan.md) | Independent review of the revised design and the draft task list, before the issues were filed. |
| [`plan-before-review.md`](plan-before-review.md) | The plan as it stood before this review. Superseded. |
| [`theme-exploration.md`](theme-exploration.md) | The full custom-theme study and design direction. Superseded in scope by the thin theme; kept as input to the future visual-design work. |

The reviewers were briefed with a narrower audience (researchers and students) than the
one later confirmed (high school through researcher). Their recommendations were
re-tested against the wider audience before any was adopted; `findings.md` notes where
that changed the outcome.

## Resources reviewed

"Read" means the source was read in full or in the relevant part. "Partly" and "not
readable" are stated where they apply.

### The first version of Notes

| Resource | What it gave us | Status |
|---|---|---|
| [QuantEcon/Bookshelf](https://github.com/QuantEcon/Bookshelf) | Stack, data models, routes, sign-in providers, features to carry over or drop | Read (code) |
| [QuantEcon/notebook-gallery](https://github.com/QuantEcon/notebook-gallery) | The surviving content: 106 notebooks, 58.5 MB, largest 7.4 MB, last commit 2025-09-23 | Read (file listing and sizes; notebooks not opened) |
| `notes.quantecon.org` | Confirmed the old service no longer answers and the domain forwards to the gallery repository | Checked |
| Bookshelf MongoDB backup (AMI and S3) | Known to exist from QuantEcon/meta#145 | Not accessed |

### QuantEcon planning issues (`QuantEcon/meta`)

| Issue | Relevance | Status |
|---|---|---|
| #345 | The July 2026 proposal for this rebuild: features, tiers, taxonomy, redirects, hosting preference | Read in full |
| #145, #151 | Shutdown of the Notes server on 11 February 2025 and its backups | Read |
| #356 | Retirement of the Discourse forum in March 2025 | Read |
| #329 | Analytics standard: GA4 with BigQuery; consent approach pending | Read |
| #326 | Reader-feedback button for lecture sites; Hypothes.is; triage agent | Read |
| #302, #303 | Licence defaults: MIT for code decided; prose open between CC BY and CC BY-SA | Read |
| #352 | Maintenance-agent design: judgement in the agent, authority in deterministic code | Read |
| #301 | AI discoverability: `llms.txt`, crawler rules, training statement | Read |
| #327, #304, #159, #143, #282, #331, #292, #230, #161, #153, #62, #74 | Previews, Pages publishing, theme base, Ghost review, Zenodo, notebook formats | Read (relevant parts) |
| #257 | `nbexecute` idea | Headings only |

### QuantEcon standards (`QuantEcon/qeps`)

| Standard | Relevance | Status |
|---|---|---|
| QEP-2, standard labels | Labels used on this project's issues | Label list read |
| QEP-3, repository naming and types | `project-*` as the planning home; naming of site repositories | Read |
| QEP-5, code of AI use | `Assisted-by:` line on pull requests; AI disclosure | Summary and rules read |
| QEP-6, project trackers and working records | Tracker, tasks, decisions, phases, where documents live | Read |
| QEP-7, project management protocols | Withdrawn | Status only |

### QuantEcon repositories

| Repository | Relevance | Status |
|---|---|---|
| [quantecon-theme.mystmd](https://github.com/QuantEcon/quantecon-theme.mystmd) | Existing MyST theme workspace: shared components, release pipeline, sanitiser in the manual theme | Read (code) |
| [quantecon-plugins.mystmd](https://github.com/QuantEcon/quantecon-plugins.mystmd) | Intended home for MyST plugins | README and file list |
| [quantecon-theme-report.mystmd](https://github.com/QuantEcon/quantecon-theme-report.mystmd) | Precedent for a theme in its own repository | README |
| [actions](https://github.com/QuantEcon/actions) | Shared build, preview and publish actions; security guidance | Docs for previews and Pages publishing read |
| [community-library](https://github.com/QuantEcon/community-library) | Neighbouring project with a different purpose; metadata schema and AI-disclosure fields | README, metadata, workflow read |
| [skills](https://github.com/QuantEcon/skills) | Home for agent skills; `workplan` skills | Skill descriptions read |
| [dashboards](https://github.com/QuantEcon/dashboards) | Shared design kit; collector-to-JSON-to-Pages pattern | File list |
| [lecture-wasm](https://github.com/QuantEcon/lecture-wasm), [QuantEcon.py-wasm](https://github.com/QuantEcon/QuantEcon.py-wasm) | In-browser execution work | READMEs |
| [QuantEcon.py#925](https://github.com/QuantEcon/QuantEcon.py/issues/925) | Tracking issue for browser support; open bugs #927 and #944 | Read |
| [website](https://github.com/QuantEcon/website) | Where Notes is linked from the main site | README |
| `project-themes`, `workspace-themes`, `project-community-library`, `atlas.quantecon.org`, `projects`, `status-projects`, `project-analytics`, `manual`, `cli` | Possibly relevant | Not readable from the review session |

Only 81 of roughly 245 organisation repositories could be listed, and only public ones
were read.

### Running notebooks in the browser

| Resource | What it gave us | Status |
|---|---|---|
| [notebook.link](https://notebook.link) and [its documentation](http://notebook.link/docs/) | Link format, environment files, 50 MB repository limit, kernels | Partly read |
| [prefix.dev: how notebook.link scales without backends](https://prefix.dev/blog/serverless-scientific-computing-how-notebook-link-scales-without-backends) | Architecture of the service | Read |
| [QuantStack announcement](https://medium.com/@QuantStack/introducing-notebook-link-the-future-of-notebook-sharing-5de900a97b4a) | Launch post | Not readable (403) |
| notebook.link terms of use (21 November 2025) | No uptime guarantee; reported licence over public content | Reported by a reviewer; not read in full |
| emscripten-forge package channel | numba 0.67 and llvmlite available since August 2026; JAX not packaged | Checked |
| mybinder.org, Colab, Codespaces, marimo, Thebe | Alternatives for launch buttons | Reviewer assessment; partly from memory |

### Site tooling

| Resource | What it gave us | Status |
|---|---|---|
| [MyST website templates](https://mystmd.org/guide/website-templates), [plugins](https://mystmd.org/guide/plugins), [theme developer guide](https://mystmd.org/guide/theme-developer) | What a stock theme can be configured to do, and what needs a custom theme | Read |
| [myst-theme](https://github.com/executablebooks/myst-theme) | Packages a custom theme builds on | Read (structure) |
| `myst-listing` | Gallery listing plugin; experimental | Reported; production use unverified |
| Quarto listings and notebook rendering | Candidate renderer | From memory; to be tested in the bake-off |
| giscus | Embedded Discussions comments; commit cadence | Reviewer check |
| GitHub issue forms `upload` element and attachment rules | `.ipynb` not accepted by the form element; 25 MB general attachments | Reviewer check; live test still needed |
| GitHub Pages, Cloudflare Pages limits | Hosting constraints, fork previews | Partly from memory |
| Hypothes.is | Text-anchored annotation for per-cell discussion | Not verified |
| Zenodo GitHub integration | One DOI per repository release, not per notebook | Reviewer assessment |

### Comparable galleries

Named by reviewers as reference points; none was studied in depth: nbviewer, Kaggle
notebooks, Observable, Project Pythia cookbooks, the Jupyter Book gallery, Distill,
econ-ark REMARK, the PyMC examples gallery.

## Not verified

- Usage of the old site: sign-in mix, comment and vote volumes, why activity fell.
- The exact text of notebook.link's terms on content rights.
- Whether a dragged `.ipynb` works in an issue form, and the attachment address format.
- mystmd build time and file count at 1,000 notebooks; whether it caches across runs.
- Whether Colab accepts a commit hash in its GitHub address.
- The share of Julia and R notebooks among the 106.
- Consent rules for cookieless counters across EU states.
