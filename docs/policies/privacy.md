# Privacy note

> **Draft for the project owner.** Not yet approved, and not legal advice. It may go for outside review ([#42](https://github.com/QuantEcon/project-notes/issues/42)).

This note says what QuantEcon Notes collects about you, where it is kept, who can see
it and for how long.

Notes is run by QuantEcon. **[Placeholder: the organisation legally responsible for
this data, and how to contact it.]**

## When you read the site

Notes has no accounts and no sign-in of its own. It is a set of web pages.

- **Hosting.** The site is hosted on GitHub Pages. GitHub records visitors' internet
  addresses for security, under GitHub's own privacy statement.
- **Analytics.** The site follows QuantEcon's analytics standard
  (QuantEcon/meta#329), including its approach to consent.
  **[Placeholder: what is measured, by which service, and for how long it is kept.]**
  No view counts are shown on pages.
- **Running a notebook.** If you open a notebook in Colab, you leave Notes for a Google
  service, and Google's terms apply.

## When you submit through the upload form

The form asks for the items below. Nothing you upload is public until a maintainer
publishes it. A preview of your page is visible to maintainers only.

| Item | Public once published? |
|---|---|
| The notebook file | Yes |
| Title and summary | Yes |
| Your name | Yes, as the author's name. If you are under 18, see [the rules](contributors-under-18.md). |
| Level, topics, licence and AI disclosure | Yes |
| Your email | Never |
| Whether you are under 18 | No |
| Your confirmation that you may share the work | No |

What is public is kept in `QuantEcon/notes`, a public repository on GitHub. Your email
is kept in a private repository on GitHub, as the next section explains.
**[Placeholder: who has access to the private repository.]**
**[Placeholder: where the under-18 answer and the permission confirmation are kept, and
for how long.]**

The form also:

- limits how many submissions can come from one address.
  **[Placeholder: whether this is your internet address or your email address, whether
  it is stored, and for how long.]**
- uses a challenge to stop automated abuse.
  **[Placeholder: which service runs the challenge, and what it collects.]**

On the way, your submission passes through other services that Notes uses:

- the host of the small upload service that receives the form.
  **[Placeholder: which host, and what it logs.]**
- the host of previews, which are visible to maintainers only.
  **[Placeholder: which host, and how long previews are kept.]**
- the mail service, described below.

If your submission is declined, it is deleted from the private repository.
**[Placeholder: whether that deletion includes the repository's history.]**

**[Placeholder: whether the form also asks for an optional GitHub username or ORCID,
and whether these are published.]**

## Your email

Notes keeps your email only in the private repository. It is never put in the public
one. The upload service and the mail service handle it on the way.

It is used to:

- tell you whether your notebook was published, and why if it was not;
- tell you about new comments on your notebook.
  **[Placeholder: whether this is every form author, or only those with no GitHub
  account.]**

Emails are sent through a mail service.
**[Placeholder: which mail service, and where it keeps data.]**

**How long it is kept:** **[Placeholder: the retention period for submitters'
emails.]**

**[Placeholder: whether the email is ever used for anything else, such as news about
Notes.]**

## When you submit by pull request

A pull request is public from the start, by your own choice. Your GitHub username, your
fork and everything in your files can be seen by anyone. Notes does not ask for your
email this way. GitHub tells you about activity on your pull request and your
notebook's thread.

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

Your email is used to send you one message: a report on your notebook and three choices
(publish, update or remove). The report goes to you only and is not published. The
same message is also the first invitation to contribute to the new site.
**[Placeholder: whether a model helps draft the report (#41).]**
**[Placeholder: how long the backup and your email are kept after that message.]**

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
- Does this note need outside review before the form goes live? ([#42](https://github.com/QuantEcon/project-notes/issues/42))
- How long are submitters' emails kept? (design §5.1 says this note states it)
- Where are the under-18 declaration and the permission confirmation kept, and for how long? (design §5.1)
- Does "rate-limits by address" mean the internet address, and is it logged? (design §5.1)
- Which service runs the form's challenge, and what does it collect? (design §5.1)
- Which mail service sends notices, and where does it keep data? (design §1)
- Who hosts the upload function, and what does it log? (design §1, §5.1)
- Who hosts previews, and how long are they kept? (design §7)
- Are comment notices emailed to every form author (design §6.2) or only to those with no GitHub account (design §5.1)?
- What do analytics collect, under QuantEcon/meta#329? (design §6.5)
- Who has access to the private intake repository? (design §3)
- Does "a declined submission is deleted from intake" include the repository's history? (design §5.1)
- Does the form ask for a GitHub username or ORCID? §5.1 lists neither, but §4.2 and §6.2 imply them.
- Are submitters' emails used for anything beyond the outcome and reply notices? (design §5.1)
- How long are thread exports kept, and are deleted comments purged from them? (design §6.2)
- Does a model help draft the legacy review reports? ([#41](https://github.com/QuantEcon/project-notes/issues/41), design §8)
- How long are the backup and legacy emails kept after the mailing? §8 says emails "never leave private storage" yet are used for the mailing.
- Some legacy authors may have been under 18 in 2017–2019. If they do not reply in 45 days, they are published under their old display name: is that acceptable? (design §2, §8)
- How does a person ask what is kept about them, or have it deleted? (design §9)
