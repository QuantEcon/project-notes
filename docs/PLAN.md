# QuantEcon Notes: project plan

Status: draft for discussion. Last updated 2026-12-13.

## 1. Summary

QuantEcon Notes is a gallery where people share Jupyter notebooks on computational economics and discuss
them. The current implementation ([Bookshelf](https://github.com/QuantEcon/Bookshelf)) is a React, Express
and MongoDB application on an always-on server. Its last commit was in June 2019.

This plan rebuilds Notes as a static site:

- notebooks and their metadata live in this Git repository;
- GitHub Actions validates submissions and builds the site;
- GitHub Pages hosts it;
- comments and votes are delegated to GitHub Discussions;
- running a notebook is delegated to third-party services that execute in the reader's browser or account.

The result has no server, database, OAuth applications or mail service to pay for or maintain.

## 2. Goals and non-goals

**Goals**

- Keep the core of Notes: submit a notebook, browse and search the gallery, read it rendered, discuss it.
- Hosting cost of zero, and no service that needs patching or on-call attention.
- Make the content durable: the whole site can be cloned and rebuilt anywhere.
- Add what the old site lacked: version history, citable releases, run-in-browser, reproducibility checks.

**Non-goals (for now)**

- Executing arbitrary submitted notebooks on infrastructure we pay for.
- Accounts other than GitHub for submitting or commenting.
- Private drafts and anonymous voting.

These three would need a small backend. Section 11 says when to revisit them.

## 3. What Bookshelf does today

| Area | Implementation |
|---|---|
| Client | React and Redux single-page app |
| API | Express, around 17 route modules |
| Data | MongoDB: `Submission`, `User`, `Comment`, `Announcement`, `AdminList`, `EmailList` |
| Rendering | `jupyter nbconvert` invoked from the server with a custom template |
| Sign-in | GitHub, Google, Twitter and Facebook OAuth, with JWT sessions |
| Email | Mailgun notifications |
| Deployment | Docker Compose (server and MongoDB) on one machine |

Features: submit and edit notebooks, co-authors, threaded comments, up and down votes, view counts, topic
and language filters, text search, flagging, an admin panel, invitations and announcements.

Most of the running cost and maintenance comes from accounts, sessions and the database, which exist to
support comments and votes.

## 4. Architecture

```
 author ──▶ issue form or PR ──▶ validation (Actions) ──▶ review and merge
                                                              │
                                                              ▼
                                  build (Actions): render notebooks, index, search
                                                              │
                                                              ▼
                                          GitHub Pages: notes.quantecon.org
                                                              │
                    ┌─────────────────────────┬───────────────┴──────────┐
                    ▼                         ▼                          ▼
          giscus (Discussions):        Launch buttons:             analytics
          comments and reactions   notebook.link, Colab, download   (optional)
```

### 4.1 Feature mapping

| Bookshelf feature | Replacement | Notes |
|---|---|---|
| Submissions in MongoDB | `notebooks/<slug>/` in this repo | Full history and diffs |
| Submit form | Issue form that opens a PR; direct PRs | Publication waits for review and a build |
| Edit a submission | PR against the notebook folder | |
| Admin panel, flagging, invites | PR review, CODEOWNERS, GitHub moderation | |
| Server-side nbconvert | Build in CI | Outputs are rendered as submitted |
| Comments and replies | giscus, one Discussion per notebook | Requires a GitHub account |
| Email notifications | GitHub notifications | |
| Up and down votes | Reactions on the Discussion | Public and attributed, not anonymous |
| Sort by votes or comments | Counts fetched at build time | Fresh as of the last build |
| Search | Pagefind client-side index | |
| Topic and language filters | Static listing pages plus client-side filtering | |
| User profiles | Author pages generated from metadata | Not editable in-site |
| View counts | Analytics service, or dropped | Approximate |
| Four sign-in providers | GitHub only | The main loss; see section 10 |

### 4.2 New capabilities

- **Run in browser:** Launch buttons per notebook (section 7).
- **Version history:** every change to a notebook is a reviewable diff.
- **Reader corrections:** anyone can propose a fix as a PR.
- **Citable releases:** Zenodo DOIs and a BibTeX entry on each page.
- **Reproducibility badge:** opt-in scheduled execution (section 8).
- **Author-owned sources:** an entry may point to a notebook in the author's own repository, pinned to a commit.

## 5. Repository layout

```
notebooks/
  <slug>/
    notebook.ipynb        # the submission, with outputs
    meta.yml              # metadata (below)
    environment.yml       # optional; enables Launch and the reproducibility check
    assets/               # optional data and figures, size-limited
site/                     # site configuration, templates, theme
scripts/                  # validation and index generation
.github/
  ISSUE_TEMPLATE/submit.yml
  workflows/              # validate, build, deploy, nightly refresh
docs/PLAN.md
```

### 5.1 Metadata

```yaml
title: Solving the Aiyagari model with EGM
authors:
  - name: Jane Doe
    github: janedoe        # optional
    orcid: 0000-0000-0000-0000   # optional
summary: One or two sentences shown in the gallery.
topics: [heterogeneous-agents, dynamic-programming]
language: python           # python | julia | r | other
license: CC-BY-4.0
published: 2026-12-13
source:                    # optional: author-owned source
  repo: janedoe/aiyagari
  path: aiyagari.ipynb
  ref: 3f2a9c1
```

Topics come from a controlled list in the repository, so filters stay tidy. Adding a topic is a PR.

### 5.2 One repository or several

Start with this one repository. Split the build tooling into its own repository only if contributor PRs and
deploy rights need a harder boundary, if another group wants to reuse the tooling, or if notebook outputs
make the history unpleasant to clone. The `notebooks/<slug>/` layout does not change in a split.

giscus ties comment threads to one repository's Discussions, so this repository should be treated as the
permanent home of the discussions.

## 6. Submission and build

### 6.1 Submission

1. The author opens the **Submit a notebook** issue form and either attaches an `.ipynb` or gives a URL to
   one in a public repository, plus the metadata fields.
2. A workflow creates `notebooks/<slug>/` on a branch and opens a PR that references the issue.
3. Validation runs on the PR (below) and posts a preview link.
4. A maintainer reviews and merges. The site rebuilds and the page goes live.

Experienced contributors can open the PR directly.

### 6.2 Validation

- valid notebook format (`nbformat`) and valid `meta.yml` against a schema;
- size limits on the notebook and assets;
- outputs sanitised: scripts and unsafe HTML stripped at render time;
- a licence is stated;
- no secrets or obvious personal data (a basic scan).

### 6.3 Build

- **Renderer:** MyST (Jupyter Book 2), which matches the toolchain QuantEcon already uses for lectures.
  A spike in phase 1 confirms it handles a gallery of unrelated notebooks well; the fallback is nbconvert
  plus a general static site generator.
- **Index:** a script reads every `meta.yml` and generates the gallery, topic, language and author pages.
- **Search:** Pagefind indexes the built HTML.
- **Counts:** a nightly workflow fetches reaction and comment counts through the GitHub API and rebuilds, so
  "most discussed" and "top voted" listings stay current.
- **Incremental builds:** rendered notebooks are cached by content hash, so a new submission does not
  re-render the whole gallery.

### 6.4 Security

- Workflows triggered by fork PRs run without secrets and without write permission.
- Deployment runs only from `main`.
- The issue-form workflow treats all form input as untrusted data: it never interpolates it into shell
  commands, and it fetches remote notebooks with size and type limits.
- Submitted notebooks are never executed in the default build.

## 7. Running notebooks

Each page shows Launch buttons, chosen per notebook from its language and environment.

| Option | Runs where | Cost to us | Use for |
|---|---|---|---|
| notebook.link | Reader's browser (WebAssembly) | None | Python and R notebooks whose packages are available |
| Google Colab | Reader's Google account | None | Notebooks needing numba, JAX, PyTorch or a GPU |
| Download | Reader's machine | None | Everything, including Julia |

### 7.1 notebook.link assessment

[notebook.link](https://notebook.link) is a hosted JupyterLite service from QuantStack, announced in January
2026. Code runs in the visitor's browser; the service serves only static files. It offers permalinks to
notebooks, including ones in public GitHub repositories, and public sharing is free.

It is a good fit as a Launch target and costs us no compute. It is not a gallery and has no comments or
curation, so it complements this site rather than replacing it.

Findings to date:

- The emscripten-forge WebAssembly channel that was checked (`emscripten-forge-dev`, `emscripten-wasm32`)
  includes numpy, scipy, pandas, matplotlib, statsmodels and scikit-learn.
- It does **not** include `numba` or `llvmlite`. The `quantecon` library depends on numba, so a large share
  of Notes content would not run there today. JAX and PyTorch are also absent.
- Julia is not among the listed kernels (Python, R, C++, Octave, SQL).
- The hosted service is proprietary. The stack underneath (JupyterLite, xeus kernels, emscripten-forge) is
  open source, so a self-built JupyterLite site on GitHub Pages is a fallback.

Not yet verified: the exact URL format for launching a GitHub-hosted notebook with an environment, and
whether embedding in an iframe is supported. Only one package channel was checked.

### 7.2 Partnership

Approach QuantStack through their Zulip (`notebook.zulipchat.com`) with a concrete proposal: Notes becomes a
showcase of economics notebooks that launch on notebook.link. Things to ask for:

1. numba (or a path to it) on emscripten-forge, and a `quantecon` build that works there;
2. a stable, documented URL scheme for "this notebook at this commit with this environment";
3. an embed mode;
4. guidance on a badge and attribution.

In return we can offer real workloads for testing, bug reports, and visibility in the economics community.

## 8. Reproducibility check (opt-in)

Authors who include `environment.yml` can opt in to a scheduled run. A workflow executes the notebook in a
sandboxed job with no secrets, a time limit and no deploy rights, then records the result. The page shows
"runs as of <date>" or "last ran successfully on <date>".

This is opt-in to keep CI use within the free allowance and to avoid running untrusted code by default.

## 9. Migration from Bookshelf

1. **Export** the MongoDB collections to private storage. The dump contains email addresses and OAuth
   identifiers and must not be committed to this public repository.
2. **Convert** each non-deleted submission into `notebooks/<slug>/` with `meta.yml`, keeping the original
   publication date, authors' display names, topics and language.
3. **Comments:** render existing comments as a static, read-only "archived discussion" block on each page
   (see the open decision in section 10).
4. **Redirects:** map old `/submission/<id>` URLs to the new pages.
5. **Notice:** tell existing users before cutover, with a route to have content removed.
6. **Cutover:** repoint `notes.quantecon.org`, take a final backup, shut the server down and archive the
   Bookshelf repository.

## 10. Open decisions

| # | Decision | Options | Recommendation |
|---|---|---|---|
| 1 | Comments backend | giscus; or threads embedded from the QuantEcon Discourse forum | giscus. Simplest, and no server dependency. Discourse keeps non-GitHub commenters but relies on that server |
| 2 | Legacy comments | Archive as static HTML with display names; or drop | Archive, with removal on request |
| 3 | Legacy votes and views | Carry over as a starting count; or reset | Reset; the old and new measures are not comparable |
| 4 | Review before publication | Maintainer review; or auto-merge when validation passes | Review at first, revisit once volume is known |
| 5 | Licence for submissions | Require an open licence; or allow any stated licence | Require one from a short list |
| 6 | Analytics | GoatCounter, Plausible, or none | Decide in phase 2 |
| 7 | Renderer | MyST; or nbconvert plus a static site generator | MyST, subject to the phase 1 spike |

## 11. Risks

| Risk | Mitigation |
|---|---|
| GitHub-only sign-in excludes some students | Document a "submit by email to a maintainer" route; revisit Discourse comments if it proves a barrier |
| Submission is slower than an in-site upload | PR preview links; fast validation; consider auto-merge |
| notebook.link changes terms or disappears | Launch buttons are per-notebook links, easy to retarget; self-built JupyterLite as fallback |
| numba stays unavailable in the browser | Colab button for those notebooks |
| Build time grows with the gallery | Content-hash caching of rendered notebooks |
| Repository grows from embedded outputs | Size limits; split tooling from content if needed |
| Spam submissions or comments | Review before merge; GitHub moderation on Discussions |

**When to add a backend.** If there is sustained demand for private drafts, anonymous voting or non-GitHub
submission, add a serverless function with a hosted database for that feature alone. The content layout does
not need to change.

## 12. Phases

**Phase 0: decisions and export**
- Agree the open decisions in section 10.
- Export the Bookshelf database to private storage; count submissions, languages and comment volume.
- Contact QuantStack.

**Phase 1: minimum viable site**
- Metadata schema and validation script.
- Renderer spike with around ten migrated notebooks.
- Gallery index, topic and language pages, search.
- Build and deploy workflows; preview deployment on a staging URL.

**Phase 2: community**
- giscus on notebook pages.
- Issue-form submission workflow and PR previews.
- Nightly counts and "top voted" / "most discussed" listings.
- Author pages; contributor guide.

**Phase 3: running and reproducibility**
- Launch buttons with per-notebook target selection.
- Opt-in scheduled execution and badges.
- Zenodo integration and citation blocks.

**Phase 4: migration and cutover**
- Convert all legacy submissions and archived comments.
- Redirects, user notice, DNS change.
- Decommission the server; archive Bookshelf.

Each phase becomes a milestone in this repository, with one issue per bullet.

## 13. References

- [QuantEcon/Bookshelf](https://github.com/QuantEcon/Bookshelf)
- [notebook.link](https://notebook.link) and its [documentation](http://notebook.link/docs/)
- [Serverless scientific computing: how notebook.link scales without backends](https://prefix.dev/blog/serverless-scientific-computing-how-notebook-link-scales-without-backends)
- [giscus](https://giscus.app)
- [Pagefind](https://pagefind.app)
- [MyST Markdown](https://mystmd.org)
