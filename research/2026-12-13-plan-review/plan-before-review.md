> **Superseded.** Kept as dated evidence from the review of 13 December 2026. The current design is [`docs/design.md`](../../docs/design.md); the plan is the project tracker.

# QuantEcon Notes: project plan

Status: draft. Decisions in section 10 were taken on 2026-12-13. Last updated 2026-12-13.

## 1. Summary

QuantEcon Notes is a gallery where people share Jupyter notebooks on computational economics and discuss
them. The current implementation ([Bookshelf](https://github.com/QuantEcon/Bookshelf)) is a React, Express
and MongoDB application on an always-on server. Its last commit was in June 2019.

This plan rebuilds Notes as a static site:

- notebooks and their metadata live in this Git repository;
- GitHub Actions validates submissions and builds the site;
- GitHub Pages hosts it;
- an AI-assisted checker screens submissions, with a maintainer in the loop for new contributors;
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
 author ──▶ issue form or PR ──▶ validation + AI check ──▶ merge (maintainer, or automatic for known authors)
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
          comments and reactions   notebook.link, Colab, download   (Google Analytics)
```

### 4.1 Feature mapping

| Bookshelf feature | Replacement | Notes |
|---|---|---|
| Submissions in MongoDB | An entry per notebook in `notebooks/<slug>/`; the file is stored here or in the author's repo | Full history and diffs |
| Submit form | Issue form that opens a PR; direct PRs | Publication waits for the checks and a build |
| Edit a submission | PR against the notebook folder | |
| Admin panel, flagging, invites | AI-assisted check, PR review, known-authors list, GitHub moderation | |
| Server-side nbconvert | Build in CI | Outputs are rendered as submitted |
| Comments and replies | giscus, one Discussion per notebook | Requires a GitHub account |
| Email notifications | GitHub notifications | |
| Up and down votes | Reactions on the Discussion | Public and attributed, not anonymous |
| Sort by votes or comments | Counts fetched at build time | Fresh as of the last build |
| Search | Pagefind client-side index | |
| Topic and language filters | Static listing pages plus client-side filtering | |
| User profiles | Author pages generated from metadata | Not editable in-site |
| View counts | Google Analytics, read at build time | Approximate; fresh as of the last build |
| Four sign-in providers | GitHub only | The main loss; see section 11 |

### 4.2 New capabilities

- **Run in browser:** Launch buttons per notebook (section 7).
- **Version history:** every change to a notebook is a reviewable diff.
- **Reader corrections:** anyone can propose a fix as a PR.
- **Citable releases:** Zenodo DOIs and a BibTeX entry on each page.
- **Reproducibility badge:** opt-in scheduled execution (section 8).
- **Author-owned sources:** an entry may point to a notebook in the author's own repository, pinned to a commit.
- **Screening for quality:** every submission gets an automated report on relevance and quality.

## 5. Repository layout

Every notebook has an entry in this repository. The notebook file itself lives in one of two places:

- **Stored here.** The simplest route for authors, and the route for all migrated notebooks. The page offers
  Colab and download.
- **Stored in the author's repository**, pinned to a commit. The build fetches that snapshot to render it. The
  page also offers a notebook.link launch, because notebook.link takes its environment from the repository it
  opens (section 7).

```
notebooks/
  <slug>/
    meta.yml              # metadata (below); always present
    notebook.ipynb        # present when the notebook is stored here
    assets/               # optional data and figures, size-limited
known-authors.yml         # GitHub accounts whose submissions may merge automatically (section 6.3)
topics.yml                # controlled topic list
site/                     # site configuration, templates, theme
scripts/                  # validation, fetching, index generation
.github/
  ISSUE_TEMPLATE/submit.yml
  workflows/              # validate, check, build, deploy, nightly refresh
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
license: CC-BY-4.0         # from the short list in section 5.2; `not-stated` for legacy only
published: 2026-12-13
source:                    # only when the notebook lives in the author's repository
  repo: janedoe/aiyagari
  path: aiyagari.ipynb
  ref: 3f2a9c1             # a full commit SHA; branches are not accepted
legacy:                    # only for notebooks migrated from Bookshelf
  id: 5b1f...              # old submission id, used for redirects
  score: 12
  views: 3400
```

Topics come from `topics.yml`, so filters stay tidy. Adding a topic is a PR.

A notebook in an author's repository is launchable on notebook.link only if that repository has an
`environment.yml` (at the root or in `.nblink/`) and is under notebook.link's 50 MB limit. Validation checks
this and sets the Launch buttons accordingly.

### 5.2 Licences

New submissions choose a licence from a short list: CC BY 4.0 or CC BY-SA 4.0 for the notebook as a whole,
and BSD-3-Clause or MIT for those who prefer a software licence. The exact list is settled with the schema.

Bookshelf recorded no licence. Migrated notebooks are shown as "licence not stated; all rights reserved by
the author" until the author chooses one, and they get no Launch buttons that copy the content elsewhere.

### 5.3 One repository or several

Start with this one repository for the gallery. Split the build tooling into its own repository only if
contributor PRs and deploy rights need a harder boundary, if another group wants to reuse the tooling, or if
notebook outputs make the history unpleasant to clone. The `notebooks/<slug>/` layout does not change in a
split.

giscus ties comment threads to one repository's Discussions, so this repository should be treated as the
permanent home of the discussions.

## 6. Submission and build

### 6.1 Submission

1. The author opens the **Submit a notebook** issue form and either attaches an `.ipynb` or gives the
   repository, path and commit of one in their own public repository, plus the metadata fields.
2. A workflow creates `notebooks/<slug>/` on a branch and opens a PR that references the issue.
3. Validation and the AI-assisted check run on the PR and post a report and a preview link.
4. The PR is merged by a maintainer, or automatically for known authors (section 6.3). The site rebuilds and
   the page goes live.

Experienced contributors can open the PR directly.

GitHub added `.ipynb` to the file types accepted as issue attachments in August 2025, but its documentation
is inconsistent on this. Test a real upload before relying on it; the fallback is a URL field only.

### 6.2 Validation

Deterministic checks, run on every PR without secrets:

- valid notebook format (`nbformat`) and valid `meta.yml` against a schema;
- size limits on the notebook and assets;
- for author-owned sources: the repository is public, `ref` is a full commit SHA, and the file exists;
- outputs sanitised: scripts and unsafe HTML stripped at render time;
- a licence from the list is stated;
- no secrets or obvious personal data (a basic scan).

### 6.3 AI-assisted check and merge policy

A language model reads each submission and reports on three things: whether the content is appropriate,
whether it is a notebook on economics, and a quality rating against a short published rubric (for example:
clear purpose, explanation alongside code, outputs present). It posts the report on the PR and applies a
`pass`, `borderline` or `fail` label.

Who merges depends on the author:

| Author | `pass` | `borderline` or `fail` |
|---|---|---|
| New contributor | A maintainer reads the report and merges | A maintainer decides |
| Known author | Merges automatically | A maintainer decides |

`known-authors.yml` lists GitHub accounts. It is pre-populated by the maintainers, and an author is added
when their first submission is approved. Removing an account from the list is a one-line change.

Design constraints:

- **The submission is untrusted input.** Notebook text can try to instruct the model to pass it. The model
  gets the notebook as data only, returns a structured verdict, and has no tools. Its verdict alone never
  publishes a new contributor's work.
- **The API key stays out of reach of submitted code.** The check runs in a workflow that reads the PR's files
  as data and never executes them, and fork PRs cannot alter that workflow.
- **Changes outside the author's own notebook folder never merge automatically**, whoever the author is.
- **The rubric and prompt are public** in this repository, so authors can see how they are assessed.
- **Cost is bounded:** one call per submission or update, with a size cap on what is sent.

Still to settle: which model provider to use and who holds the API account.

### 6.4 Build

- **Renderer:** MyST (Jupyter Book 2) renders the notebook pages, matching the toolchain QuantEcon uses for
  lectures.
- **Index:** a script in this repository reads every `meta.yml` and generates the gallery, topic, language
  and author pages. The phase 1 spike also tries the `myst-listing` plugin from the `myst-contrib`
  organisation, which Project Pythia's gallery runs on. It is labelled experimental; adopt it only if it
  covers our filters and sorting by votes.
- **Author-owned sources:** the build fetches each pinned snapshot and caches it by commit SHA.
- **Search:** Pagefind indexes the built HTML.
- **Counts:** a nightly workflow fetches reaction and comment counts through the GitHub API and per-page view
  counts through the Google Analytics Data API, then rebuilds. "Top voted", "most discussed" and "most
  viewed" listings are as fresh as the last build.
- **Incremental builds:** rendered notebooks are cached by content hash, so a new submission does not
  re-render the whole gallery.

### 6.5 Security

- Workflows triggered by fork PRs run without secrets and without write permission.
- Deployment runs only from `main`.
- The issue-form workflow treats all form input as untrusted data: it never interpolates it into shell
  commands, and it fetches remote notebooks with size and type limits.
- Submitted notebooks are never executed in the default build.
- Secrets in use: the model API key (check workflow) and a Google Analytics service-account key (nightly
  workflow). Neither is available to workflows triggered from forks.

## 7. Running notebooks

Each page shows Launch buttons, chosen per notebook from where it is stored, its language and its licence.

| Option | Runs where | Cost to us | Available for |
|---|---|---|---|
| notebook.link | Reader's browser (WebAssembly) | None | Python and R notebooks in an author's repository that is notebook.link ready |
| Google Colab | Reader's Google account | None | Python notebooks, including those needing JAX, PyTorch or a GPU |
| Download | Reader's machine | None | Everything, including Julia |

### 7.1 notebook.link assessment

[notebook.link](https://notebook.link) is a hosted JupyterLite service from QuantStack, announced in January
2026. Code runs in the visitor's browser; the service serves only static files. Public sharing is free.

It is a good fit as a Launch target and costs us no compute. It is not a gallery and has no comments or
curation, so it complements this site.

What the documentation and related sources establish:

- **Link format.** `https://notebook.link/github/{owner}/{repo}/commit/{sha}/` opens a repository snapshot;
  branch, tag and pull-request forms also exist. A link can name a document to open and use a
  single-document interface.
- **Per-repository environment.** The environment comes from `environment.yml` at the repository root or in
  `.nblink/`, with an optional `nblink-lock.json` for a stable solve. There is one environment per
  repository.
- **Size limit.** Repositories must be under 50 MB.
- **numba works.** QuantStack published numba and llvmlite on emscripten-forge in August 2026.
  [QuantEcon.py#925](https://github.com/QuantEcon/QuantEcon.py/issues/925) tracks browser support for the
  `quantecon` library and reports that it imports and runs in the xeus-python kernel.
- **Known gaps.** That issue lists two open upstream bugs (jitted generators hang; a warm-cache linking
  failure), a single-threaded runtime, and no JAX package yet. Julia is not among the listed kernels.
- **Proprietary service, open stack.** The hosted service is proprietary. JupyterLite, the xeus kernels and
  emscripten-forge are open source, so a self-built JupyterLite site is a fallback.

The per-repository environment and the size limit are why notebooks stored in this repository do not get a
notebook.link button: this repository will hold many unrelated notebooks and exceed the limit.

Not yet verified: whether notebook.link can be embedded in an iframe.

### 7.2 Partnership

QuantEcon is already in contact with QuantStack through the QuantEcon.py browser-support work. Build on that
with a concrete proposal: Notes becomes a showcase of economics notebooks that launch on notebook.link.
Things to raise:

1. the two upstream bugs that affect `quantecon` content;
2. a "launch on notebook.link" badge and attribution guidance;
3. whether an embed mode exists or is planned;
4. whether a single notebook in a large multi-notebook repository could be launched, which would extend
   launch to notebooks stored here;
5. JAX packaging, already under discussion in QuantEcon.py#925.

In return we offer real workloads for testing, bug reports, and visibility in the economics community.

Launch links are generated per notebook at build time, so retargeting them if the service changes is a
change to one template.

## 8. Reproducibility check (opt-in)

Authors can opt in to a scheduled run by providing an `environment.yml` (in their own repository, or in the
notebook folder here). A workflow executes the notebook in a
sandboxed job with no secrets, a time limit and no deploy rights, then records the result. The page shows
"runs as of <date>" or "last ran successfully on <date>".

This is opt-in to keep CI use within the free allowance and to avoid running untrusted code by default.

## 9. Migration from Bookshelf

1. **Export** the MongoDB collections to private storage. The dump contains email addresses and OAuth
   identifiers and must not be committed to this public repository.
2. **Convert** each non-deleted submission into `notebooks/<slug>/` with `meta.yml`, keeping the original
   publication date, authors' display names, topics and language. Licence is `not-stated`.
3. **Comments:** render existing comments as a static, read-only "archived discussion" block on each page,
   with display names and dates, above the new comment thread. Removal on request.
4. **Scores and views:** show the old score and view count as a small "on the previous site" note. They do
   not count towards ranking.
5. **Known authors:** use the export to draft the initial `known-authors.yml`, for maintainers to confirm.
6. **Redirects:** map old `/submission/<id>` and `/user/<id>` URLs to the new pages.
7. **Notice:** tell existing users before cutover, with a route to have content removed and an invitation to
   choose a licence.
8. **Cutover:** repoint `notes.quantecon.org`, take a final backup, shut the server down and archive the
   Bookshelf repository.

## 10. Decisions

Taken on 2026-12-13.

| # | Decision | Outcome |
|---|---|---|
| 1 | Where notebooks live | Hybrid: every notebook has an entry here; the file is stored here or in the author's repository pinned to a commit |
| 2 | Site tooling | MyST for notebook pages, with our own index script; try `myst-listing` in the phase 1 spike |
| 3 | Comments and votes | giscus, backed by this repository's Discussions |
| 4 | notebook.link | Use as a Launch target for author-owned repositories, and pitch Notes to QuantStack as a showcase |
| 5 | Review before publication | AI-assisted check on every submission. A maintainer merges for new contributors; known authors merge automatically on a pass |
| 6 | Legacy comments | Read-only archive on each migrated page |
| 7 | Legacy votes and views | Shown as a legacy note; not counted in ranking |
| 8 | Licences | Short list for new submissions; migrated notebooks flagged as not stated |
| 9 | Analytics | Google Analytics, as on other QuantEcon sites, with per-page counts read through its Data API |

**Still open**

- Model provider and API account for the AI-assisted check.
- The quality rubric and where the `pass` threshold sits.
- The exact licence list.
- A submission route for people without a GitHub account (current proposal: email a maintainer).
- Cookie consent for Google Analytics, following whatever the other QuantEcon sites do.

## 11. Risks

| Risk | Mitigation |
|---|---|
| GitHub-only sign-in excludes some students | Document a "submit by email to a maintainer" route; revisit if it proves a barrier |
| Submission is slower than an in-site upload | PR preview links; fast checks; automatic merge for known authors |
| notebook.link changes terms or disappears | Launch buttons are per-notebook links, easy to retarget; self-built JupyterLite as fallback |
| Browser runtime gaps (open numba bugs, no JAX, no Julia) | Colab and download buttons; track QuantEcon.py#925 |
| The AI check is fooled, or wrongly rejects good work | Maintainer merges for new contributors; public rubric; a maintainer can always override the label |
| An author's repository is deleted or rewritten | Sources are pinned to a commit and the rendered page is cached; offer to store a copy here when the licence allows |
| Build time grows with the gallery | Content-hash caching of rendered notebooks |
| Repository grows from embedded outputs | Size limits; split tooling from content if needed |
| Spam submissions or comments | AI-assisted check and maintainer merge for new contributors; GitHub moderation on Discussions |

**When to add a backend.** If there is sustained demand for private drafts, anonymous voting or non-GitHub
submission, add a serverless function with a hosted database for that feature alone. The content layout does
not need to change.

## 12. Phases

**Phase 0: export and groundwork**
- Export the Bookshelf database to private storage; count submissions, languages and comment volume.
- Take the Notes proposal to QuantStack.
- Enable Discussions and Pages; settle the remaining open items in section 10.

**Phase 1: minimum viable site**
- Metadata schema, topic list, licence list and validation script.
- Renderer spike with around ten migrated notebooks, including a trial of `myst-listing`.
- Fetching and caching of author-owned sources.
- Gallery index, topic and language pages, search.
- Build and deploy workflows; preview deployment on a staging URL.

**Phase 2: community**
- giscus on notebook pages.
- Issue-form submission workflow and PR previews.
- AI-assisted check, known-authors list and automatic merge.
- Nightly counts (reactions, comments, views) and sorted listings.
- Author pages; contributor guide.

**Phase 3: running and reproducibility**
- Launch buttons with per-notebook target selection.
- Opt-in scheduled execution and badges.
- Zenodo integration and citation blocks.

**Phase 4: migration and cutover**
- Convert all legacy submissions, archived comments and legacy scores.
- Redirects, user notice, DNS change.
- Decommission the server; archive Bookshelf.

Each phase is a milestone in this repository, with one issue per bullet.

## 13. References

- [QuantEcon/Bookshelf](https://github.com/QuantEcon/Bookshelf)
- [notebook.link](https://notebook.link), its [documentation](http://notebook.link/docs/), and the pages on
  [creating a link](https://notebook.link/docs/user-guide/create-a-link/) and
  [preparing a repository](https://notebook.link/docs/user-guide/enable-your-github-repository/)
- [Numba in the browser](https://notebook.link/blog/numba-in-the-browser/) (QuantStack, August 2026)
- [QuantEcon.py#925: browser support tracking issue](https://github.com/QuantEcon/QuantEcon.py/issues/925)
- [Rebuilding Project Pythia's gallery on reusable MyST tooling](https://2i2c.org/blog/pythia-cookoff-myst-tooling/)
- [GitHub changelog: expanded attachment file types](https://github.blog/changelog/2025-08-14-expanded-file-type-support-for-attachments-across-issues-pull-requests-and-discussions)
- [Serverless scientific computing: how notebook.link scales without backends](https://prefix.dev/blog/serverless-scientific-computing-how-notebook-link-scales-without-backends)
- [giscus](https://giscus.app)
- [Pagefind](https://pagefind.app)
- [MyST Markdown](https://mystmd.org)
