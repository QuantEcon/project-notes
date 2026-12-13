# Working in project-notes

Instructions for people and coding agents. This is a planning repository: it holds no
production code.

- **The plan is the tracker.** The project is one issue of type `Project`; its
  sub-issues, in order, are the plan. Do not add plan, roadmap, status or decision files
  (QEP-6), because a second record drifts from the tracker.
- **Issue bodies follow the QEP-6 shapes** for `Project`, `Task` and `Decision`, and hold
  nothing else. Background belongs in `docs/` or `research/`.
- **An agent never writes a ruling.** A `Decision` is closed by its decider's own
  comment.
- **`docs/design.md` describes what is being built now.** Rewrite it in place when the
  design changes, in the same pull request as the change.
- **`research/YYYY-MM-DD-topic/` is dated and frozen.** Add a new folder for a new
  review; do not edit an old one except to fix an error.
- **Never commit personal data.** The Bookshelf backup holds emails and sign-in
  identifiers. Nothing from it enters this or any public repository except notebook
  metadata an author has agreed to publish.
- **Every pull request carries an `Assisted-by:` line** (QEP-5).
- **Labels follow QEP-2.**

Read `docs/design.md` before changing any task.
