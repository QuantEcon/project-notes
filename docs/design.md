# QuantEcon Notes: design

This page describes what is being built and why. It is product documentation, rewritten
in place as the design changes. The plan, its order and its state live in the project
tracker and its sub-issues, not here.

Evidence behind the choices is in
[`research/2026-12-13-plan-review/`](../research/2026-12-13-plan-review/README.md).

## 1. What Notes is

QuantEcon Notes is a public gallery where anyone, from a high-school student to a
researcher, can share a Jupyter notebook on economics and discuss it with others.

The first version (`QuantEcon/Bookshelf`, 2017–2019) was a web application with a
database and a server. It was switched off on 11 February 2025. About 106 notebooks
survive in `QuantEcon/notebook-gallery`, and `notes.quantecon.org` redirects there.

The rebuild has three aims:

- **Cheap to run:** a static site built by GitHub Actions, with one small serverless
  function for uploads and a mail service for mail to legacy authors. No server or
  database to maintain.
- **Open to the whole audience:** submitting needs a GitHub account but no knowledge of
  git.
- **Built for dialogue:** every notebook has a discussion thread, and an author who
  submitted it is told when someone replies.

Notes is not the [Community Library](https://github.com/QuantEcon/community-library).
The library is curated, tied to the SCE working group, and compares solutions to common
baseline models. Notes is open to any notebook on economics at any level. The two share
some mechanics (a schema-checked metadata file, AI disclosure) and nothing else.

### The main risk

The main risk is that few people contribute, not that hosting costs too much. The first
site gathered roughly 106 notebooks in six years, and `notebook-gallery` has invited
pull requests since February 2025 with almost no response. The design answers this in
four ways: an upload form that needs no git, a named person who publishes and curates,
notification so that authors and readers actually meet, and a small first release so
that real use is observed early. The tracker's done-when includes a contribution target
for the first year.

## 2. Audience and levels

Every notebook declares a level: `school`, `undergraduate`, `graduate` or `research`.
The gallery filters by level, and the screening step checks that the stated level fits
the content. A notebook is never judged against a level it does not claim.

Submitting needs a GitHub account, by either route (section 5). Notes runs no age checks
of its own: GitHub's terms set the minimum age. The conduct, privacy and takedown
policies are published before the site opens (section 9).

## 3. Repositories

| Repository | Role |
|---|---|
| `QuantEcon/project-notes` | Planning: the tracker, tasks, this design and the research notes. No production code. |
| `QuantEcon/notes` | Created at build time. Holds notebook content, metadata, the site build and the discussion threads. |
| `QuantEcon/quantecon-theme.mystmd` | Home of the Notes theme, if MyST wins the bake-off (section 6). |
| `QuantEcon/quantecon-plugins.mystmd` | Home of any MyST plugin Notes needs. |
| `QuantEcon/actions` | Shared build, preview and publish actions that the Notes workflows consume. |
| `QuantEcon/skills` | Home of the screening prompt and rubric (section 5.3). |
| Private intake repository | Uploaded submissions awaiting review, the merged pull requests of published uploads and the closed ones of declined uploads, the legacy review reports, the export of discussion threads and the list of removed slugs (section 9). Named when it is created. |
| Private storage | The restored Bookshelf backup. It holds emails and sign-in identifiers and never enters a public repository. |

`QuantEcon/Bookshelf` and `QuantEcon/notebook-gallery` are archived when the new site
opens.

## 4. Content model

Every notebook has one folder in `QuantEcon/notes`:

```
notebooks/<slug>/
  meta.yml          # metadata, checked against a JSON schema
  notebook.ipynb    # the file that is rendered
```

The slug is assigned at publication and never changes. Titles can change; addresses do
not.

### 4.1 Two ways in

- **Upload:** the author sends a file. It is stored in the folder.
- **Link:** the author points at a notebook in their own GitHub repository at a commit
  hash. The build saves a snapshot of the file at that hash into the folder, and records
  the repository, path and hash as the notebook's source.

A linked notebook therefore always has a copy in `QuantEcon/notes`. The page still
builds if the author's repository is deleted or rewritten, and the whole site can be
cloned and rebuilt anywhere.

A linked notebook is updated by changing its hash. The author can request it, or a
weekly job notices a newer commit and proposes the update for a maintainer to approve.
Each update replaces the snapshot, and the page shows the version history.

Upload is in the first release. Linking, update proposals and the version history
follow in the second.

### 4.2 Metadata

```yaml
slug: mccall-search-model          # immutable
title: Job search with the McCall model
authors:
  - name: A. Author
    github: aauthor                 # optional
    orcid: 0000-0000-0000-0000      # optional
summary: One or two sentences.
level: undergraduate               # school | undergraduate | graduate | research
topics: [labour, computational]
language: python                   # python | julia | r | other
license: CC-BY-4.0 AND MIT         # SPDX expression; `not-stated` only with a legacy id
published: 2027-02-01              # the date it went live on Notes
updated: 2027-02-01
ai_level: 1                        # AI disclosure, as in the Community Library
ai_used_for: editing
discussion: 42                     # number of the thread; written at publication
pick: false                        # editor's pick
status: active                     # active | archived (no longer runs)
source:                            # linked notebooks only
  repo: aauthor/macro-notebooks
  path: search/mccall.ipynb
  ref: 3f2c9e1...                  # full commit hash
legacy:                            # migrated notebooks only
  id: 5c3f...                      # old submission id, for redirects
  date: 2018-03-14                 # optional; original submission date
```

Topics come from a fixed list in `topics.yml`: the old site's 22 fields, so that legacy
notebooks keep their topics.

### 4.3 Limits

- A notebook's folder holds only `meta.yml` and `notebook.ipynb`. A notebook that needs
  data loads it from a public URL.
- A notebook is at most 10 MB.
- Notebooks are rendered from their stored outputs. The build never executes them.
- Counts, caches and build products are never committed.

### 4.4 Licences

New submissions default to CC BY 4.0 for text and MIT for code, pre-selected on the
form. MIT follows the organisation's decision on code (QuantEcon/meta#303). An author
whose work already carries other terms may choose from a short list. The prose default
is revisited if QuantEcon/meta#302 settles on something else.

The submitter confirms that they wrote the notebook or have permission to share it,
including its data and figures.

Legacy notebooks are handled in section 8.

## 5. Submission, screening and publication

```
upload form ──► function ──► private intake ──► checks + AI screen ──┐
                                                                     ├──► a person publishes ──► QuantEcon/notes
author's own pull request ──► checks + AI screen ────────────────────┘
```

### 5.1 Upload form

The site has a form, and the submitter signs in with GitHub to use it. The form's fields
are file, title, summary, name, an optional ORCID iD, level, topics, licence, AI
disclosure, whether the submitter is one of the authors and which, and the permission
checkbox. The ORCID iD identifies the author; it is not a way to sign in. Notes runs no
age checks of its own (section 2).

The form posts to one small serverless function. The function checks the sign-in, size
and file type, parses the notebook, and places the submission in a **private intake
repository** as a pull request there. Nothing a person uploads is public until a
maintainer has published it. A declined submission is removed from view: its pull
request is closed and its branch deleted. The closed pull request stays in GitHub,
visible to maintainers only, and there is no route to purge it. The function also shows
each signed-in submitter a "Your submissions" page (section 5.4).

The form collects no email, and Notes reaches people through GitHub. The sign-in
identifies the submitter, who may send someone else's notebook with permission
(section 4.4). If the submitter is an author, the function writes their sign-in login
to that author's `authors[].github`. Outcome notices are as in section 5.4. A form
submitter learns of a decline, and its reason, on the "Your submissions" page. Replies
reach the submitter, if an author, through that login (section 6.2).

The function is the only running service in the design. It acts through a GitHub App
installed on the intake repository alone, rate-limits by address, uses a challenge to
deter automated abuse, has a switch that turns submissions off, and raises an alert when
its error or submission rate is unusual.

An author corrects or updates a notebook by a pull request, or by submitting again
through the form with the notebook's address.

### 5.2 Pull request

Anyone comfortable with GitHub can open a pull request against `QuantEcon/notes` that
adds a notebook folder. This arrives from a fork, in public, by the author's own choice.

### 5.3 Screening

Every submission gets the same two steps, whichever way it arrived.

**Deterministic checks.** Metadata against the schema, size, notebook format, slug
uniqueness, a duplicate check by content hash, and the sanitiser of section 7. A folder
not yet published may not set `published`, `updated` or `discussion`, and a pull request
from a fork may not rename or delete a published folder.

**AI screen.** A model reads the notebook as data and posts a checklist:

- Is it about economics?
- Is it spam, abusive or otherwise inappropriate?
- Does it explain itself, or is it code only?
- Does it contain personal data or secrets?
- Does it look like a copy of an existing notebook?
- Does the stated level fit?

The screen gives no grade and applies no failing label. It advises the person who
publishes. The prompt, the checklist and the model name are public. An author who
disagrees replies on the pull request, and a maintainer decides. A form submitter cannot
see the intake pull request; one who disagrees with a decline uses the dispute route
(section 9).

The model has no tools and returns a fixed structure. Notebook text can try to instruct
it, so nothing it says can publish, merge or change anything. Input is truncated to a
fixed size and there is a daily spending cap. Whether notebook text may be sent to a
model provider at all, and to which, is a decision for the project owner.

### 5.4 Publication

A person publishes every notebook, with one action. There is no automatic merge. Authors
with an earlier published notebook are reviewed first in the queue. The target is a
response within five working days.

A slug is proposed from the title at submission and checked for uniqueness against
existing folders and the slugs of removed notebooks (section 9). The checks on a fork's
pull request cannot read that private list (section 7), so the publish action, which
reads the intake repository to copy form submissions, checks the slug against it again.
The action then fixes the slug, copies the notebook folder into `QuantEcon/notes` and
merges. After that it opens the discussion thread (section 6.2) and writes `published`, `updated` and the
thread's number into `meta.yml` on `main`, in one commit of its own. The checks reject
those fields in a folder not yet published (section 5.3), so the action never writes them
to a pull request. Running the action twice creates no second thread. Declining is also
one action, with a reason. A declined submitter may submit again with changes.

**Open for the owner: the publish action's credential.** The action writes to
`QuantEcon/notes`: it copies a form submission in, merges, and commits the publication
fields to `main`, which branch protection guards (section 7). The design's one GitHub
App is installed on the intake repository alone, and a commit made with a workflow's own
token starts no build. Recommendation: a second App, used only by the publish workflow
that a maintainer starts, installed on `QuantEcon/notes` as the only actor allowed to
push to `main` directly, and on the intake repository to read it. Its push starts the build, and its key joins the secrets in
section 7.

No outcome is sent by email. For a pull-request submission, the publish and decline
actions comment on the pull request. A form submission's status is on the "Your
submissions" page, below. Whichever route was used, publication is announced to an
author with a verified login by the mention in the discussion thread (section 6.2).

A form submission is a pull request in the private intake repository, so its submitter
cannot see a comment there. Instead, the upload function, which already has the GitHub
sign-in, shows a "Your submissions" page. A signed-in submitter sees there the status of
each of their submissions and, for a declined one, the reason, read from the intake
repository. Nothing is stored outside the intake repository, nothing on the page is
public, and no service is added. No decline notice is sent: the submitter has to look.

## 6. The site

### 6.1 Renderer

The renderer is chosen by a bake-off on all 106 legacy notebooks, between MyST with a
thin theme and Quarto, against criteria written before the test:

- how many notebooks render without maths, output or layout faults;
- build time and output size with 1,000 notebooks;
- the work needed to get the gallery, search and the discussion panel.

MyST is the expected choice because QuantEcon already maintains a MyST theme workspace
with shared search, maths and sanitising code. The legacy notebooks are plain Jupyter,
though, and MyST has no built-in gallery listing, so the choice is tested before it is
made.

A third option is a small custom renderer built for this one job: notebook to
sanitised HTML, plus the gallery pages. It is not built up front. It is taken up only if
both candidates fail the criteria, or if the theme work for the winner proves too
costly. To keep that door cheap, the contracts between content and site do not depend on
the renderer: `meta.yml`, `gallery.json` and sanitised notebook HTML mean the same
whichever tool draws the pages.

If MyST wins, the first release uses a thin theme with four parts: the page shell, the
notebook header, the notebook card and the discussion panel. The gallery, topic and
level pages are routes in the theme that read one data file, `gallery.json`, produced by
the build. The fuller design in the research folder's theme exploration is a later
project.

### 6.2 Discussion

When a notebook is published, the publish action opens one GitHub Discussion for it in
`QuantEcon/notes` and records its number in `meta.yml`. The thread carries the
notebook's slug, so the action can find an existing thread and never opens a second.

An author is told about replies through GitHub. The thread mentions only verified
logins, so GitHub notifies those authors: a form submitter's sign-in login, written to
their `authors[].github` (section 5.1), and the login that opened a pull request against
`QuantEcon/notes`, if it matches an `authors[].github`. A login merely typed into
`meta.yml` is never mentioned. The pull request or the sign-in on the form identifies the
submitter, who may not be an author (section 4.4). Authors without a verified login are
not told about replies.

The notebook page shows the thread's comments with a "Reply on GitHub" button. The site
rebuilds when a comment is posted, and on a daily schedule as a fallback. Because the thread is tied to a number and not to the page address,
renaming or moving a page cannot orphan it. An embedded comment box can be added later
against the same threads.

Threads are exported to JSON in the private intake repository on a schedule, so the
discussion is not locked into GitHub. The export is not committed to a public
repository.

Commenting needs a GitHub account in the first release. A route without one is a future
feature.

### 6.3 Finding notebooks

- Sort by newest, recently discussed and editor's picks. A pick is a flag in `meta.yml`.
- Filter by topic, language and level.
- Search with the theme's built-in search.
- An RSS feed of new notebooks, and a sitemap.

Vote ranking and view counts are not in the first release. At about 100 notebooks they
are noise. Both are recorded as future features.

### 6.4 Running a notebook

The first release offers Colab for Python notebooks and download for every notebook.
The `.ipynb` download is served from the content repository, `QuantEcon/notes`; the site
carries no `.ipynb` copies.

Two additions follow:

- **Linked notebooks** get a notebook.link button, which opens the author's repository
  at the pinned commit with the author's own environment.
- **A runtime we host** is tested in a spike: a JupyterLite deployed with the site,
  with one shared QuantEcon environment, loads 20 legacy notebooks from
  `QuantEcon/notes`. If at least half run, it ships as "Run in browser" for every Python
  notebook.

Julia and R notebooks have download only until another route is shown to work.

notebook.link's terms of use are read in full before the button ships or QuantStack is
approached about a showcase.

### 6.5 Analytics

The site follows the organisation's analytics standard (QuantEcon/meta#329), including
its approach to consent. No view counts are shown on pages.

## 7. Build, hosting and security

- **Build:** GitHub Actions builds the whole site on each push to `main`, including the
  publish action's commit (section 5.4). There is no incremental cache until a measured
  build exceeds ten minutes.
- **Hosting:** GitHub Pages for production, published with `QuantEcon/actions`. The
  output is plain files and can move to another host unchanged.
- **Previews:** a submission's preview is built only after the deterministic checks
  pass. It is published to a separate preview domain, never under `quantecon.org`, and
  is marked not to be indexed. Previews of uploads are visible to maintainers only.
- **Untrusted content:** notebook outputs can carry HTML and JavaScript. Submissions are
  sanitised at ingestion and again at render time, and the site sets a content security
  policy by meta tag, since GitHub Pages sends no custom headers. Script outputs, widget state and `<script>` tags are removed or the submission
  is rejected. Each notebook's ingestion check runs with a time and memory limit, and a
  notebook over either is rejected as too complex to check. The ingestion pass handles
  what holds for any renderer; the render-time pass handles the chosen renderer's own
  syntax.
- **Untrusted code paths:** workflows that build or check a submission run without
  secrets. Privileged steps (the AI screen, the preview upload, the publish action) run
  separately and treat the submission as data: they never check out or execute it. Workflow files, scripts,
  the schema and the theme are protected by code owners and branch protection.
- **Secrets:** the GitHub App's key, the client secret for GitHub sign-in on the form,
  the model API key, the mail service key, the preview upload token and the form
  challenge secret. None is reachable from a workflow that builds or checks submitted
  content.
- **Rehearsal:** before the public address moves, the whole path is rehearsed on a
  staging address: upload, screen, publish, discuss, and a takedown.

## 8. Legacy content

- **Source of files:** `QuantEcon/notebook-gallery`.
- **Source of metadata and contacts:** one offline restore of the private backup. From
  it come the old submission id, title, date, topics, display name and deleted flag, and
  the author emails. The old id becomes `legacy.id`, and the old date becomes
  `legacy.date`, the original submission date. `published` is the date the notebook went
  live on Notes. Sign-in identifiers, access tokens, votes, viewer lists and flags never
  leave private storage.
- **Legacy authors' emails:** they are held in private storage, never enter a
  repository and are never shared. They are used only for Notes mail to legacy authors.
  How long they are kept, how an author opts out and how they are deleted are set by the
  data policy (#56).
- **Review report:** before the mailing, each legacy notebook is reviewed and a short
  report is written for its author: whether it still runs in a current environment,
  outdated imports and interfaces, missing data files, a suggested level and topics, and
  recommended changes. The run executes old code, so it happens in an isolated
  container with no secrets, no network after package installation and a time limit,
  using one fixed current environment for each of Python, Julia and R. It runs offline
  or in the private intake repository, never in public workflow logs. Reports go to the
  author only and are not published. The same run supplies an inventory of output types
  for the bake-off and the candidates for the runtime spike.
- **Consent:** every legacy author is emailed their report and three choices: publish
  as it is, update and resubmit, or remove. After a 45-day window, notebooks whose
  authors chose to publish, or did not reply, are published as display-only: licence `not-stated`, with a
  download button and no launch buttons. A licence is applied only when the author
  chooses one. A resubmitted notebook goes through the normal route and takes the
  standard licence. A notebook that no longer runs is still published, marked as
  archived. Test and duplicate entries are dropped.
- **Not carried over:** old comments, vote scores and view counts.
- **Old addresses:** each `/submission/<id>` address gets a stub page that forwards to
  the new one.

The consent email is also the first invitation to contribute to the new site.

## 9. Stewardship and policies

One maintainer publishes, moderates and answers takedown requests through the first
release. Once the site is established, the role becomes a named editor with a small
rota.

Published before the site opens:

- a code of conduct for submissions and discussion;
- a takedown and dispute route, including disputes over a decline, with a named contact
  and a response time;
- a privacy note covering what the upload form collects and keeps, and legacy authors'
  emails (section 8);
- who may submit: a GitHub account is required (section 2);
- a contributor guide, including how outputs with JavaScript degrade.

A takedown deletes the notebook's folder from `QuantEcon/notes` and, where needed, from
its history. The discussion thread is locked and its opening post says the notebook was
removed; the thread is deleted only when the request concerns personal data or harm in
the thread itself. For a legacy notebook, its file is also removed from the archived
`QuantEcon/notebook-gallery`, and from its history where needed. GitHub still shows a
removed file at its commit address unless GitHub Support agrees to remove it, which it
does only for sensitive data. The removed notebook's slug is added to a list in the
private intake repository, which the slug check covers (section 5.4), so the slug is not
reused and no later notebook is attached to a locked thread.

## 10. Future features

Each has an issue with no parent, to be scheduled on evidence:

- vote ranking and a top-voted sort;
- view counts and a most-viewed sort;
- commenting without a GitHub account;
- collections and reading lists;
- notebooks in conversation (builds-on and replies-to links);
- per-cell discussion;
- citation with DOIs;
- an execution record at submission;
- author pages;
- the full visual design and theme.
