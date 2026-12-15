# Privacy note

> **Draft for the project owner.** Not yet approved, and not legal advice.

This note says what QuantEcon Notes collects about you, where it is kept and who can see
it.

Notes is run by QuantEcon. **[Placeholder: the organisation legally responsible for
this data, and how to contact it.]**

## When you read the site

Reading Notes needs no account and no sign-in. It is a set of web pages.

- **Hosting.** The site is hosted on GitHub Pages, and notebook downloads come from
  `QuantEcon/notes` on GitHub. GitHub records visitors' internet addresses for security,
  under GitHub's own privacy statement.
- **Analytics.** The site follows QuantEcon's analytics standard
  (QuantEcon/meta#329), including its approach to consent.
  **[Placeholder: what is measured, by which service, and for how long it is kept.]**
  No view counts are shown on pages.
- **Running a notebook.** If you open a notebook in Colab, you leave Notes for a Google
  service, and Google's terms apply.

## When you submit through the upload form

You sign in with GitHub to use the form. The form collects the items below, along with
the GitHub login you sign in with. It does not ask for your email.

| Item | Public once published? |
|---|---|
| The notebook file | Yes |
| Title and summary | Yes |
| The authors' names, and an ORCID iD if given | Yes |
| Level, topics, licence and AI disclosure | Yes |
| Whether you are one of the authors, and which | Only through your login, below |
| Your GitHub login | Yes, on your author entry, if you are one of the authors. Otherwise no. |
| Your confirmation that you may share the work | No |

What is public is kept in `QuantEcon/notes`, a public repository on GitHub. Your
submission, with everything you gave on the form, is kept as a pull request in a private
repository on GitHub, the intake repository. Only maintainers can see it. Nothing you
upload is public until a maintainer publishes it, and a preview of your page is visible
to maintainers only.

After you sign in, the form's site shows you a "Your submissions" page: the status of
each of your submissions and, for a declined one, the reason. It is read from the
intake repository and is not public.

If your submission is published, its pull request in the intake repository is merged
and kept there.

If your submission is declined, it is removed from view: its pull request is closed and
its branch deleted. The closed pull request stays in GitHub, visible to maintainers
only, and there is no route to purge it.

The form also:

- limits how many submissions can come from one address.
  **[Placeholder: whether this is your internet address, whether it is stored, and for
  how long.]**
- uses a challenge to stop automated abuse.
  **[Placeholder: which service runs the challenge, and what it collects.]**

On the way, your submission passes through other services that Notes uses:

- the host of the small upload service that receives the form.
  **[Placeholder: which host, and what it logs.]**
- the host of previews, which are visible to maintainers only.
  **[Placeholder: which host, and how long previews are kept.]**

## When you submit by pull request

A pull request is public from the start, by your own choice. Your GitHub login, your
fork and everything in your files can be seen by anyone. The outcome is posted as a
comment on your pull request.

The commits in your pull request carry the name and email set in your git settings.
Anyone can see them, and they stay with the pull request on `QuantEcon/notes` even if
it is declined. GitHub lets you use a private address instead, if you set it up first.

## Who reads your notebook before it is published

- **Automatic checks** test its format, its size and the details you gave.
- **A person** reads it and decides whether to publish it.
- **An AI model**, perhaps. Whether a model provider reads your notebook is not yet
  decided ([#41](https://github.com/QuantEcon/project-notes/issues/41)). The options
  are: one named provider reads every submission; a provider reads new submissions
  only, with your agreement on the form; or no model reads submissions at all.
  **[Placeholder: the decision on #41 and, if a provider is used, its name, where it
  handles the text, and whether it keeps the text or learns from it.]**

If a model is used, it reads your notebook cut to a fixed length. It has no tools and
cannot publish or change anything. Its name, its instructions and its checklist are
public.

## Discussion threads

Comments are posted on GitHub, under your GitHub account, and are public. GitHub's
privacy statement applies to them. The notebook page shows the thread's comments.

A copy of every thread is saved in the private repository on a schedule, so the
discussion is not locked into GitHub.
**[Placeholder: how long the copies are kept, and whether a deleted comment is removed
from them.]**

## If you wrote for the old Notes site

The old site's backup holds emails and sign-in details. It stays in private storage and
never enters a public repository.

Your email is held in private storage. It never enters a repository and is never
shared. It is used only for Notes mail to authors from the old site. The mail service
sends that mail and handles your email on Notes' behalf, for that purpose only.
**[Placeholder: which mail service, and where it keeps data.]**

**[Placeholder: how long your email is kept, how you opt out of further mail, and how it
is deleted. The data policy ([#56](https://github.com/QuantEcon/project-notes/issues/56))
will set these.]**

The first message is a report on your notebook and three choices (publish, update or
remove). The report goes to you only and is not published. The same message is also the
first invitation to contribute to the new site.
**[Placeholder: whether a model helps draft the report (#41).]**

If you do not reply within 45 days, your notebook is published with the display name
from the old site, with no licence stated and no button to run it. Old comments, votes
and view counts are not carried over.

## What cannot be taken back

Once a notebook is published, it and its author's name are in a public repository's
history. They can be removed from the site and, where needed, from the history, but
not from copies that others have already made. See
[takedown and dispute](takedown-and-dispute.md).

## Asking about your data

**[Placeholder: how to ask what Notes keeps about you, to correct it or to have it
deleted, and who answers.]**

## Questions for the project owner

- Which organisation is legally responsible for this data, and what is its contact? (design §9)
- May notebook text go to a model provider, and which one? If so, where does it handle the text, and does it keep the text or learn from it? ([#41](https://github.com/QuantEcon/project-notes/issues/41), design §5.3)
- Does "rate-limits by address" mean the internet address, and is it logged? (design §5.1)
- Which service runs the form's challenge, and what does it collect? (design §5.1)
- Who hosts the upload function, and what does it log? (design §1, §5.1)
- Who hosts previews, and how long are they kept? (design §7)
- What do analytics collect, under QuantEcon/meta#329? (design §6.5)
- How long are thread exports kept, and are deleted comments purged from them? (design §6.2, [#56](https://github.com/QuantEcon/project-notes/issues/56))
- Which mail service sends mail to legacy authors, and where does it keep data? (design §1, §8)
- How long are legacy authors' emails kept, how does an author opt out, and how are they deleted? ([#56](https://github.com/QuantEcon/project-notes/issues/56), design §8)
- Does a model help draft the legacy review reports? ([#41](https://github.com/QuantEcon/project-notes/issues/41), design §8)
- How does a person ask what is kept about them, or have it deleted? (design §9, [#56](https://github.com/QuantEcon/project-notes/issues/56))
