# Findings: earlier choices, tested

Each row is a choice the project had made before 13 December 2026, the strongest
objection raised in review, and the outcome the project owner chose. The reasoning in
full is in the three reviewer reports in this folder.

| Topic | Before | Strongest objection | Outcome |
|---|---|---|---|
| Purpose and risk | Framed as a hosting-cost problem | The first site faded for lack of contributors, not cost | Adoption is the stated main risk; small first release; contribution target |
| Audience | Researchers and students, implicitly | Owner: anyone from high school to researcher | Level field and filter; naming rule for under-18s; policies before opening |
| Accounts | GitHub needed to submit, comment and vote | Shuts out school students and some professionals; the gallery repository drew almost no pull requests | Upload form with no account; GitHub needed to discuss, for now |
| Discussion | giscus embedded on each page | Threads tied to page addresses; authors not notified; thin maintenance | One Discussion per notebook created by the build, keyed by number, author mentioned |
| Votes and views | Top-voted and most-viewed sorts; views from Google Analytics | Noise at 100 notebooks; consent banner; credential in the build | Neither in the first release; both kept as future features |
| AI check | Quality rating; automatic merge for known authors | A research-standard grade is unfair across levels; prompt injection; account takeover publishes unattended | Checklist with no grade; a person publishes everything |
| Content model | File in the gallery repository, or a pointer to the author's | A pointer breaks when the author's repository changes; two build paths | Upload or link, with a snapshot of every linked notebook at its commit hash |
| Running | notebook.link for linked notebooks only | Uploaded and legacy notebooks get no browser route; service terms unread | Colab and download first; notebook.link for linked notebooks; spike on a runtime we host |
| Renderer | MyST with a full custom theme | Legacy notebooks are plain Jupyter; no native listing; months of theme work | Bake-off on all 106 between MyST with a thin theme and Quarto; custom renderer held as a third option |
| Search | Pagefind | The theme workspace already ships search | Built-in search first |
| Build | Incremental, cached by content hash | No such cache exists in mystmd; premature | Full rebuild until measured as too slow |
| Licences | Author picks from a short list | Fragments the collection; share-alike blocks code reuse | Default CC BY 4.0 and MIT, with a short list as opt-out |
| Legacy notebooks | Republish all, licence not stated | No licence was ever granted beyond display on the old site | Review report and email to each author; 45-day window; display-only by default |
| Legacy comments, scores | Archive comments with names; show old scores | Personal data in public git history cannot be withdrawn; old view counts were inflated | Not carried over |
| Migration | Export from a running server, then decommission | The server was switched off in February 2025 | One offline restore of the backup, for metadata and contacts only |
| Reproducibility | Scheduled re-execution with a dated badge | Measures dependency drift, and nobody fixes red badges | Future feature: an execution record at submission |
| Citation | One Zenodo DOI per notebook | The integration issues one DOI per repository release; records are permanent | Future feature |
| Stewardship | Unstated | Galleries with an editor last; open ones decay | One maintainer through the first release, then an editor and rota |
| Project records | Plan file and milestones in the site repository | QuantEcon standards QEP-3 and QEP-6 | `project-notes` with a tracker and sub-issues; design in `docs/`, evidence in `research/` |

## Where the wider audience changed a reviewer's recommendation

- **Submission:** two reviewers advised pull requests only. With school students in the
  audience the owner chose an upload form, accepting one small function to run.
- **Curation:** one reviewer advised an editor-curated gallery. Notes stays open to any
  notebook on economics, with screening and a person publishing.
- **AI check:** reviewers advised cutting it from the first release. With an open upload
  form it stays, reduced to a checklist.

## Raised by the owner during the review

- A review report for each legacy notebook, sent with the consent email.
- A small custom renderer as a third option, not built up front.

## Faults found in the revised plan, and the fixes

A fourth review read the revised design and the draft task list before any issue was
filed. Its main findings, all applied:

| Fault | Fix |
|---|---|
| An upload opened as a pull request in the public repository would be public, and permanent, before review | Uploads go to a private intake repository; nothing is public until published |
| The build could not record a thread's number: `main` is protected and the field was required before the thread existed | A publish action opens the thread and writes the number; the field is optional before publication |
| The 45-day consent window blocked the whole build | Only the publication of legacy notebooks waits for it |
| No task owned publication, slug assignment or telling the submitter | A publish task was added |
| Authors with no GitHub account would not hear of replies | They are emailed; unverified logins are never mentioned |
| Three open choices sat on the critical path and belong to others or to the owner | Opened as `Decision` issues: model provider, outside review of the under-18 rules, renderer |
| The legacy review had no defined environment or private place to run | Fixed environments per language, an isolated container, run offline or in the private repository |
| Scheduled jobs lapse on a quiet repository; the thread export had no home | Rebuild on each comment with a daily fallback; export to the private repository |
| No rehearsal before the address moved; no takedown drill | A rehearsal task on a staging address |
