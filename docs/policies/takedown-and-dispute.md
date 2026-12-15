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
  the work or the person named);
- how we can reach you.

## What happens

1. We tell you we have your request.
2. If it involves personal data or a risk of harm:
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

1. **The site.** A maintainer deletes the notebook's folder from `QuantEcon/notes`. The
   site is rebuilt and the page goes.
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
5. **Private copies.** Notes keeps some things in a private repository: the pull
   requests of form submissions, a copy of the discussion threads, and the review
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
- Notifications already sent by GitHub, which may still hold a comment's text after it
  is deleted.
- Records kept by the host of the upload service and by the mail service.
  **[Placeholder: what these services keep, and whether Notes can have it deleted.]**
- Copies others made under the notebook's licence. The licence lets people reuse the
  work, and taking it off Notes does not undo that.
- A copy kept by a model provider, if one reads submissions
  ([#41](https://github.com/QuantEcon/project-notes/issues/41)).
  **[Placeholder: whether the provider keeps submitted text, and whether Notes can have
  it deleted.]**

This is why a name cannot be fully withdrawn once it is published.

You can also report content to GitHub itself, under GitHub's own rules.
**[Placeholder: whether Notes threads also use GitHub's "Report content" button; see
the [code of conduct](code-of-conduct.md).]**

## Disputes

### About a decline

If you disagree with a decline of your submission, or with the results of its checks:

- **Pull request:** reply on your pull request. A maintainer decides.
- **Upload form:** you cannot see the review of a form submission, so write to the
  contact above. You can also submit again with changes.

### About a takedown or a conduct decision

You may disagree with a takedown or a conduct decision, whether it was about your own
work or about a request you made. Write to the contact above.

**[Placeholder: by when to respond, and who decides a dispute sent to the contact.]**

If two people disagree about who wrote a notebook or who should be credited:
**[Placeholder: how such a dispute is settled.]**

## Questions for the project owner

- Who is the named contact, and how is it reached? (design §9)
- Should Notes confirm every request it receives and give a reason for every decision, as steps 1 and 4 propose? (design §9)
- What is the response time? The five working days in design §5.4 is for new submissions, not takedowns.
- May an author withdraw a published notebook at any time, given its open licence? (design §4.4)
- Is an item hidden at once while an urgent request is looked into? (design §9)
- Is the author told of a request and given time to reply before a takedown? (design §9)
- Which cases need removal from history: personal data, or work shared without permission? (design §4.4, §5.3)
- A history rewrite changes later commit ids and affects open pull requests and forks: who approves one? (design §7)
- What does a removed notebook's address show: a notice, or nothing? (design §4, §8)
- Is the discussion thread deleted, locked or kept? (design §6.2)
- Are deleted comments removed from the private thread export? (design §6.2, [#56](https://github.com/QuantEcon/project-notes/issues/56))
- Are previews removed in a takedown, and how long are previews kept otherwise? (design §7)
- Are the private copies (intake pull request, thread export, legacy review report) removed too? Design §5.1 gives no route to purge a closed intake pull request. (design §3, §5.1, §6.2, §8)
- Does a takedown of a legacy notebook also cover `QuantEcon/notebook-gallery`, its history and the backup's record? (design §3, §8)
- What do the upload host and the mail service keep, and can Notes have it deleted? (design §1, §5.1)
- Does a model provider keep submitted text, and can Notes have it deleted? ([#41](https://github.com/QuantEcon/project-notes/issues/41), design §5.3)
- Should Notes threads use GitHub's "Report content" button? (design §6.2; also asked on the code of conduct)
- By when must a dispute be sent, and who decides one sent to the contact, a form submitter's dispute over a decline included, while one maintainer does everything? (design §5.3, §9)
- How are authorship and credit disputes settled? (design §4.4)
- Does the takedown rehearsal on the staging address test this procedure, history rewrite included? (design §7)
