# Contributor guide

> **Draft for the project owner.** Not yet approved, and not legal advice.

QuantEcon Notes publishes Jupyter notebooks on economics, at any level. Anyone aged 13
or over can submit one. **[Placeholder: #42 may open Notes to adults only at first.]** A
person reads every notebook before it is published, and every published notebook gets a
discussion thread.

## Before you submit

- **It is about economics.** Any level is welcome.
- **It explains itself.** Say in words what the code does and what the results mean.
- **It has its outputs saved.** Notes shows the outputs stored in your file. It never
  runs your notebook. Run every cell, then save.
- **It is at most 10 MB.** Large images and long printed output make a file big.
- **It has no personal data or secrets,** such as passwords or keys.
- **It is yours to share.** You wrote it, or you have permission to share it, including
  its data and figures.

A notebook's folder on Notes holds only the notebook file and its details
(`meta.yml`). **[Placeholder: whether a notebook may come with data files, and how.]**

Choose a **level**: `school`, `undergraduate`, `graduate` or `research`. Your notebook
is checked against the level you choose, and never against one it does not claim.

Read the [code of conduct](code-of-conduct.md). If you are under 18, also read
[contributors under 18](contributors-under-18.md).

## Two ways to submit

### The upload form

You do not need a GitHub account or any knowledge of git.

The form asks for: the file, a title, a short summary, your name, your email, the level,
topics from a fixed list, the licence, how you used AI, whether you are under 18, and
your confirmation that you may share the work.

Your notebook then goes to a private place for review. Nothing is public until a
maintainer publishes it. See the [privacy note](privacy.md).

### A pull request

If you use GitHub, you can open a pull request on `QuantEcon/notes` that adds one folder:

```
notebooks/<slug>/
  meta.yml          # details of the notebook
  notebook.ipynb    # your notebook
```

The slug is the short name in the notebook's web address. It is checked to be unique,
fixed when the notebook is published, and never changed after that. Titles can change.

A pull request comes from your own fork and is public from the start.
**[Placeholder: a link to the `meta.yml` template and its schema.]**

### Later: linking from your own repository

A later release will let you point Notes at a notebook in your own GitHub repository at
a particular commit. Notes will keep a copy, so the page still works if your repository
changes or goes away.

## What happens next

1. **Automatic checks.** The details you gave are checked, along with the size, the
   file format, the slug and whether the notebook is a duplicate. Unsafe content is
   cleaned out (see [below](#outputs-that-need-javascript)).
2. **AI screen.** **[Placeholder: whether a model reads submissions, and which
   ([#41](https://github.com/QuantEcon/project-notes/issues/41)).]** If one does, it
   answers a short checklist for the maintainer. It gives no grade and does not
   decide. Its instructions, checklist and model name are public.
3. **A person decides.** We aim to answer within five working days. Authors with a
   published notebook already are reviewed first.
4. **Published.** Your notebook is added to `QuantEcon/notes`, its discussion thread
   opens, and you are told.
5. **Declined.** You are told why. A declined form submission is deleted. A declined
   pull request is closed but stays public.

If you disagree with the result, reply on your pull request or to the email that told
you the outcome. A maintainer decides.

## After publication

Each notebook has a discussion thread on GitHub. The notebook page shows the comments
and a "Reply on GitHub" button. Commenting needs a GitHub account.

You hear about replies:

- **pull request authors** are mentioned in the thread, so GitHub tells them;
- **form authors** are emailed when new comments appear.
  **[Placeholder: whether this is every form author, or only those with no GitHub
  account.]**

## Correcting a published notebook

- **If you used the form:** submit again through the form, giving the notebook's
  address. **[Placeholder: how Notes checks that the new file comes from the author.]**
- **If you used a pull request:** **[Placeholder: how a pull-request author corrects a
  notebook, for example a new pull request that changes the folder.]**
- **If your notebook is linked** (a later release): ask for the new commit to be used.
  A weekly job also spots newer commits and proposes the update to a maintainer.

The address never changes. Older versions stay in the public repository's history. If
something must be removed, not just corrected, use [takedown and
dispute](takedown-and-dispute.md).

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

## Outputs that need JavaScript

Notes shows the outputs saved in your notebook. Some outputs need JavaScript to work:
interactive charts, widgets and maps, for example. JavaScript in a notebook could harm
readers, so Notes cleans every notebook before it is published. Script outputs, widget
state and `<script>` tags are removed, or the submission is rejected.
**[Placeholder: which outputs are removed and which lead to rejection.]**
**[Placeholder: whether a still image saved with an interactive output is shown in its
place.]**

What you can do:

- show each key result as a still image or a table as well;
- describe the result in words;
- remember that readers can run the notebook themselves.

## Running a notebook

Readers can open Python notebooks in Colab and download any notebook. Julia and R
notebooks can be downloaded only, for now. Later releases may add more ways to run a
notebook.

## Questions for the project owner

- Does Notes open to all ages from 13, or to adults only at first? ([#42](https://github.com/QuantEcon/project-notes/issues/42))
- Does a model read submissions, and which? ([#41](https://github.com/QuantEcon/project-notes/issues/41), design §5.3)
- May a notebook come with data files? The folder holds only `meta.yml` and the notebook. (design §4)
- Are comment notices emailed to every form author (design §6.2) or only to those with no GitHub account (design §5.1)?
- Where do the `meta.yml` template and schema live for pull-request authors? (design §4.2, [#10](https://github.com/QuantEcon/project-notes/issues/10))
- How does a pull-request author correct a published notebook? (design §5.1, §5.2)
- How does Notes check that a form resubmission comes from the original author? (design §5.1)
- Does a correction go through the full checks, AI screen and five-day target? (design §5.3, §5.4)
- The publish action "emails the submitter", but a pull-request author gives no email: how are they told? (design §5.4)
- Does a form submitter see the AI checklist, or only the outcome? (design §5.3)
- Which outputs are removed, and which cause rejection? (design §7)
- Is a still image saved alongside an interactive output shown in its place? (design §7, §9)
- What is the short list of other licences? (design §4.4)
- What are the AI disclosure levels, and are they shown on the notebook page? (design §4.2)
- Does the form ask for an optional GitHub username or ORCID? (design §4.2, §5.1, §6.2)
