# Contributor guide

> **Draft for the project owner.** Not yet approved, and not legal advice.

QuantEcon Notes publishes Jupyter notebooks on economics, at any level. You need a
GitHub account to submit one: see [who may submit](who-may-submit.md). A person reads
every notebook before it is published, and every published notebook gets a discussion
thread.

## Before you submit

- **It is about economics.** Any level is welcome.
- **It explains itself.** Say in words what the code does and what the results mean.
- **It has its outputs saved.** Notes shows the outputs stored in your file. It never
  runs your notebook. Run every cell, then save.
- **It is at most 10 MB.** Large images and long printed output make a file big.
- **It has no personal data or secrets,** such as passwords or keys.
- **It is yours to share.** You wrote it, or you have permission to share it, including
  its data and figures.

A notebook's folder on Notes holds only the notebook file and its details (`meta.yml`),
so it cannot hold data files. If your notebook needs data, load it from a public URL, or
put a small amount in the notebook itself, within the 10 MB limit.

Choose a **level**: `school`, `undergraduate`, `graduate` or `research`. Your notebook
is checked against the level you choose, and never against one it does not claim.

Read the [code of conduct](code-of-conduct.md).

## Two ways to submit

### The upload form

You sign in with GitHub to use the form. You do not need to know git.

The form asks for: the file, a title, a short summary, the authors' names, an optional
ORCID iD, the level, topics from a fixed list, the licence, how you used AI, whether you
are one of the authors and which, and your confirmation that you may share the work. It
does not ask for your email.

You may submit someone else's notebook with their permission. If you are one of the
authors, your GitHub login is added to your author entry.

Your notebook then goes to a private place for review. Nothing is public until a
maintainer publishes it. See the [privacy note](privacy.md).

### A pull request

If you are comfortable with GitHub, you can open a pull request on `QuantEcon/notes` that
adds one folder:

```
notebooks/<slug>/
  meta.yml          # details of the notebook
  notebook.ipynb    # your notebook
```

The slug is the short name in the notebook's web address. It is checked to be unique,
fixed when the notebook is published, and never changed after that. Titles can change.

In `meta.yml`, put your GitHub login in your entry under `authors`, so that the
notebook's discussion thread can mention you. Leave out `published`, `updated` and
`discussion`: the publish action writes them.

A pull request that adds a notebook must not also change the validator, the schema, the
topic list or the workflows. If it does, its checks fail.

A pull request comes from your own fork and is public from the start.
**[Placeholder: a link to the `meta.yml` template and its schema.]**

### Later: linking from your own repository

A later release will let you point Notes at a notebook in your own GitHub repository at
a particular commit. Notes will keep a copy, so the page still works if your repository
changes or goes away.

## What happens next

1. **Automatic checks.** The details you gave are checked, along with the size, the
   file format, the slug and whether the notebook is a duplicate. Unsafe content is
   cleaned out (see [below](#outputs-that-notes-removes)).
2. **AI screen.** **[Placeholder: whether a model reads submissions, and which
   ([#41](https://github.com/QuantEcon/project-notes/issues/41)).]** If one does, it
   answers a short checklist for the maintainer. It gives no grade and does not
   decide. Its instructions, checklist and model name are public.
3. **A person decides.** We aim to answer within five working days. Authors with a
   published notebook already are reviewed first.
4. **Published.** Your notebook is added to `QuantEcon/notes` and its discussion thread
   opens. The thread mentions each author with a verified GitHub login (see
   [after publication](#after-publication)).
5. **Declined.** The maintainer gives a reason. A declined pull request is closed but
   stays public. A declined form submission is removed from view, as the
   [privacy note](privacy.md) explains.

Notes sends no email about the outcome:

- **Pull request:** the outcome, and the reason for a decline, are posted as a comment
  on your pull request.
- **Upload form:** sign in on the form's site and open "Your submissions". It shows the
  status of each of your submissions and, for a declined one, the reason. No notice is
  sent, so check there.

If you disagree with a decline of a pull request, reply on it, and a maintainer decides.
If you used the form, you can submit again with changes, or use the
[dispute route](takedown-and-dispute.md#disputes).

## After publication

Each notebook has a discussion thread on GitHub. The notebook page shows the comments
and a "Reply on GitHub" button. Commenting needs a GitHub account.

The thread mentions each author with a verified GitHub login, so GitHub tells them about
replies. A login is verified if:

- you submitted through the form as one of the authors: your sign-in login is used;
- you opened the pull request, and the same login is in your author entry.

A login only typed into `meta.yml` is never mentioned. Authors without a verified login
are not told about replies.

## Correcting a published notebook

You can correct a notebook either way:

- **By pull request:** change the files in the notebook's folder.
- **Through the form:** submit again, giving the notebook's address.
  **[Placeholder: how Notes checks that the new file comes from the author.]**
- **If your notebook is linked** (a later release): ask for the new commit to be used.
  A weekly job also spots newer commits and proposes the update to a maintainer.

The address never changes. A pull request from a fork that renames or deletes a
published notebook's folder fails its checks. Older versions stay in the public
repository's history. If something must be removed, not just corrected, use [takedown
and dispute](takedown-and-dispute.md).

## Licence

New notebooks are published under these licences by default. They are already chosen on
the form:

- **CC BY 4.0** for the text: anyone may share and adapt it if they credit you.
- **MIT** for the code: anyone may use it if they keep the copyright notice.

If your work already carries other terms, you can choose from a short list.
**[Placeholder: the short list of other licences.]** The default for text may change if
QuantEcon settles on a different one (QuantEcon/meta#302).

These summaries are not the licences themselves. The licences cannot be withdrawn from
copies that others have already made. You confirm that you wrote the notebook or have
permission to share it, including its data and figures.

## AI disclosure

The form asks whether you used AI tools, and what for. Notes uses the same levels as
QuantEcon's Community Library. **[Placeholder: the levels and their wording.]** Your
answer is part of your notebook's public details.

This is separate from the AI screen described above.

## Outputs that Notes removes

Notes shows the outputs saved in your notebook, after cleaning them.

- **JavaScript.** Interactive charts, widgets and maps need JavaScript, and JavaScript
  in a notebook could harm readers. Script outputs, widget state and `<script>` tags are
  removed, or the submission is rejected.
  **[Placeholder: which outputs are removed and which lead to rejection.]**
  **[Placeholder: whether a still image saved with an interactive output is shown in its
  place.]**
- **SVG.** SVG outputs are removed. Save figures as PNG.
- **Styles.** `<style>` blocks in outputs are removed. Simple inline styles on tables are
  kept.

What you can do:

- show each key result as a PNG image or a table as well;
- describe the result in words;
- remember that readers can download the notebook and run it themselves.

## Running a notebook

Readers can open Python notebooks in Colab and download any notebook. Downloads come
from the `QuantEcon/notes` repository. Julia and R notebooks can be downloaded only, for
now. Later releases may add more ways to run a notebook.

## Questions for the project owner

- Does a model read submissions, and which? ([#41](https://github.com/QuantEcon/project-notes/issues/41), design §5.3)
- Where do the `meta.yml` template and schema live for pull-request authors? (design §4.2, [#10](https://github.com/QuantEcon/project-notes/issues/10))
- How does Notes check that a form resubmission comes from an author? (design §5.1)
- Does a correction go through the full checks, AI screen and five-day target? (design §5.3, §5.4)
- Which outputs are removed, and which cause rejection? (design §7)
- Is a still image saved alongside an interactive output shown in its place? (design §7, §9)
- What is the short list of other licences? (design §4.4)
- What are the AI disclosure levels, and are they shown on the notebook page? (design §4.2)
