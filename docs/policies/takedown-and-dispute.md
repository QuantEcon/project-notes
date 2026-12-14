# Takedown and dispute

> **Draft for the project owner.** Not yet approved, and not legal advice. It may go for outside review ([#42](https://github.com/QuantEcon/project-notes/issues/42)).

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

You can delete a comment you wrote yourself on GitHub at any time. It leaves the
notebook page the next time the site is rebuilt, which happens at least once a day.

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

A takedown covers each place a copy can be:

1. **The site.** The notebook's folder is deleted from `QuantEcon/notes`. The site is
   rebuilt and the page goes.
   **[Placeholder: what the notebook's old address shows afterwards.]**
2. **The discussion thread.**
   **[Placeholder: whether the thread is deleted, locked or kept.]**
3. **The repository's history, where needed.** The old versions are rewritten out of
   the history, and GitHub is asked to clear the copies it keeps, for example in old
   pull requests.
   **[Placeholder: which cases need removal from history.]**
4. **Private copies.** Notes keeps some things in a private repository: form
   submissions, submitters' emails and a copy of the discussion threads.
   **[Placeholder: whether these copies are removed too.]**
5. **Notebooks from the old site.** These are also in `QuantEcon/notebook-gallery`, a
   public repository that is kept as an archive.
   **[Placeholder: whether a takedown also removes them there, history included.]**

### What we cannot remove

- Copies in other people's forks, clones and downloads of the repository.
- A notebook submitted by pull request stays in its author's fork.
- A linked notebook stays in its author's own repository. We remove only our copy.
- Copies kept by search engines and web archives.
- Copies others made under the notebook's licence. The licence lets people reuse the
  work, and taking it off Notes does not undo that.

This is why a name cannot be fully withdrawn once it is published, and why contributors
under 18 publish under a first name or a pseudonym. See
[contributors under 18](contributors-under-18.md).

You can also report content on GitHub directly, under GitHub's own rules.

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
- What is the response time? The five working days in design §5.4 is for new submissions, not takedowns.
- May an author withdraw a published notebook at any time, given its open licence? (design §4.4)
- Is an item hidden at once while an urgent request is looked into? (design §9)
- Is the author told of a request and given time to reply before a takedown? (design §9)
- Which cases need removal from history: personal data, a minor's name, work shared without permission? (design §2)
- A history rewrite changes later commit ids and affects open pull requests and forks: who approves one? (design §7)
- What does a removed notebook's address show: a notice, or nothing? (design §4, §8)
- Is the discussion thread deleted, locked or kept? (design §6.2)
- Are the private copies (intake submission, email, thread export) removed too? (design §3, §6.2)
- Does a takedown of a legacy notebook also cover `QuantEcon/notebook-gallery` and its history? (design §3, §8)
- Who hears an appeal while one maintainer does everything? (design §9)
- How are authorship and credit disputes settled? (design §4.4)
- Does the takedown rehearsal on the staging address test this procedure, history rewrite included? (design §7)
