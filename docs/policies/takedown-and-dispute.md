# Takedown and dispute

> **Draft for the project owner.** Not yet approved, and not legal advice.

This page says how to ask for something to be removed from QuantEcon Notes, what
happens when you do, and how to disagree with a decision.

## Contact

- **Who to write to:** **[Placeholder: the named contact for takedown requests.]**
- **How fast we answer:** **[Placeholder: the response time.]**

Through the first release, one maintainer answers every takedown request.

## When to ask

You can ask for a takedown if, for example:

- your work was published on Notes without your permission;
- a notebook or comment shows personal data about you or someone else;
- a contributor under 18 is named in a way that breaks the
  [rules for contributors under 18](contributors-under-18.md);
- something breaks the [code of conduct](code-of-conduct.md);
- you wrote a notebook for the old Notes site and want it removed.

If you are the author of a published notebook and want it removed:
**[Placeholder: whether an author may withdraw a published notebook at any time.]**

You can delete a comment you wrote yourself on GitHub, unless the thread has been
locked; then ask us to remove it. It leaves the notebook page the next time the site is
rebuilt, which happens at least once a day. A copy of the thread kept in Notes' private
repository may still hold it.
**[Placeholder: whether deleted comments are removed from that copy.]**

## What to put in your request

- the address of the notebook or comment;
- what you want removed;
- why, and how you are connected to it (for example, you are the author, the owner of
  the work, the person named, or their parent or guardian);
- how we can reach you.

## What happens

1. We tell you we have your request.
2. If it involves personal data, a contributor under 18 or a risk of harm:
   **[Placeholder: whether the item is hidden at once while we look into it.]**
3. We look into it. **[Placeholder: whether the author is told and given time to
   reply, and how long.]**
4. We decide, and tell you what we decided and why.
5. If we agree, we carry out the takedown as below.

## How a takedown is carried out

Every published notebook lives in `QuantEcon/notes`, a public repository on GitHub. A
repository keeps every past version of every file. So removing a notebook from today's
site does not, by itself, remove it from the repository's history.

A takedown covers each place that Notes controls where a copy can be:

1. **The site.** The notebook's folder is deleted from `QuantEcon/notes`. The site is
   rebuilt and the page goes.
   **[Placeholder: what the notebook's old address shows afterwards.]**
2. **The discussion thread.**
   **[Placeholder: whether the thread is deleted, locked or kept.]**
3. **The repository's history, where needed.** The old versions are rewritten out of
   the history, and GitHub is asked to clear the copies it keeps, for example in old
   pull requests.
   **[Placeholder: which cases need removal from history.]**
4. **The preview.** Before publication, a preview of the page is built on a separate
   preview address. **[Placeholder: whether previews are removed in a takedown, and how
   long they are kept otherwise.]**
5. **Private copies.** Notes keeps some things in a private repository: form
   submissions, submitters' emails, a copy of the discussion threads, and the review
   reports written for authors of notebooks from the old site.
   **[Placeholder: whether these copies are removed too.]**
6. **Notebooks from the old site.** These are also in `QuantEcon/notebook-gallery`, a
   public repository that is kept as an archive. The old site's private backup also
   holds a record of each one.
   **[Placeholder: whether a takedown also removes them from `notebook-gallery`,
   history included, and what happens to the backup's record.]**

### Copies outside Notes

Copies held by others are outside Notes' control:

- Copies in other people's forks, clones and downloads of the repository.
- A notebook submitted by pull request stays in its author's fork.
- A linked notebook stays in its author's own repository. We remove only our copy.
- Copies kept by search engines and web archives.
- Feed readers that have already fetched the site's feed of new notebooks.
- Emails already sent: GitHub's notification emails, and Notes' own emails about new
  comments, may still hold a comment's text after it is deleted.
- Records kept by the mail service and by the host of the upload service.
  **[Placeholder: what these services keep, and whether Notes can have it deleted.]**
- Copies others made under the notebook's licence. The licence lets people reuse the
  work, and taking it off Notes does not undo that.
- A copy kept by a model provider, if one reads submissions
  ([#41](https://github.com/QuantEcon/project-notes/issues/41)).
  **[Placeholder: whether the provider keeps submitted text, and whether Notes can have
  it deleted.]**

This is why a name cannot be fully withdrawn once it is published, and why contributors
under 18 publish under a first name or a pseudonym. See
[contributors under 18](contributors-under-18.md).

You can also report content to GitHub itself, under GitHub's own rules.
**[Placeholder: whether Notes threads also use GitHub's "Report content" button; see
the [code of conduct](code-of-conduct.md).]**

## Disputes

### About your submission

If you disagree with a decision on your submission, or with the results of its checks,
reply on your pull request or to the email that told you the outcome. A maintainer
decides.

### About a takedown or a conduct decision

You may disagree with a takedown or a conduct decision, whether it was about your own
work or about a request you made. **[Placeholder: how to respond, by when, and who
decides.]**

If two people disagree about who wrote a notebook or who should be credited:
**[Placeholder: how such a dispute is settled.]**

## Questions for the project owner

- Who is the named contact, and by what route (email, form or both)? (design §9)
- Should Notes confirm every request it receives and give a reason for every decision, as steps 1 and 4 propose? (design §9)
- What is the response time? The five working days in design §5.4 is for new submissions, not takedowns.
- May an author withdraw a published notebook at any time, given its open licence? (design §4.4)
- Is an item hidden at once while an urgent request is looked into? (design §9)
- Is the author told of a request and given time to reply before a takedown? (design §9)
- Which cases need removal from history: personal data, a minor's name, work shared without permission? (design §2)
- A history rewrite changes later commit ids and affects open pull requests and forks: who approves one? (design §7)
- What does a removed notebook's address show: a notice, or nothing? (design §4, §8)
- Is the discussion thread deleted, locked or kept? (design §6.2)
- Are deleted comments removed from the private thread export? (design §6.2)
- Are previews removed in a takedown, and how long are previews kept otherwise? (design §7)
- Are the private copies (intake submission, email, thread export, legacy review report) removed too? (design §3, §6.2, §8)
- Does a takedown of a legacy notebook also cover `QuantEcon/notebook-gallery`, its history and the backup's record? (design §3, §8)
- What do the mail service and the upload host keep, and can Notes have it deleted? (design §1, §5.1)
- Does a model provider keep submitted text, and can Notes have it deleted? ([#41](https://github.com/QuantEcon/project-notes/issues/41), design §5.3)
- Should Notes threads use GitHub's "Report content" button? (design §6.2; also asked on the code of conduct)
- How does someone dispute a takedown or conduct decision, by when, and who decides while one maintainer does everything? (design §9)
- How are authorship and credit disputes settled? (design §4.4)
- Does the takedown rehearsal on the staging address test this procedure, history rewrite included? (design §7)
