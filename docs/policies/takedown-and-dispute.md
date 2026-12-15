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
**[Placeholder: whether deleted comments are removed from that copy. The data policy
([#56](https://github.com/QuantEcon/project-notes/issues/56)) will set this.]**

## What to put in your request

- the address of the notebook or comment;
- what you want removed;
- why, and how you are connected to it (for example, you are the author, the owner of
  the work or the person named);
- how we can reach you.

## What happens

1. If it involves personal data or a risk of harm:
   **[Placeholder: whether the item is hidden at once while we look into it.]**
2. We look into it. **[Placeholder: whether the author is told and given time to
   reply, and how long.]**
3. We decide. If we agree, we carry out the takedown as below.

## How a takedown is carried out

The maintainer deletes the notebook's folder from `QuantEcon/notes`, and the page goes
when the site is rebuilt. Where needed, the notebook is also removed from the
repository's history. GitHub still shows it in any pull request on `QuantEcon/notes`
that added it, and at its commit address, unless GitHub Support agrees to remove them,
which it does only for sensitive data.

The notebook's discussion thread is locked, and its opening post says the notebook was
removed. The thread is deleted only when the request concerns personal data or harm in
the thread itself. The removed notebook's address is not given to another notebook.

For a notebook from the old gallery, its file is also removed from the archived
`QuantEcon/notebook-gallery`, and from that repository's history where needed. There
too, GitHub shows the file at its commit address unless GitHub Support agrees to remove
it.

A form submission's pull request in the private intake repository cannot be purged;
what happens to Notes' other private copies is for the data policy
([#56](https://github.com/QuantEcon/project-notes/issues/56)) to set. Copies elsewhere,
such as forks, other people's clones and web archives, may remain.

## Disputes

To disagree with a decision, or with the results of a submission's checks:

- **On a pull request:** reply on the pull request.
- **Otherwise:** write to the contact above. This covers a declined form submission,
  whose review you cannot see, and a takedown or conduct decision, whether it was about
  your own work or about a request you made. After a decline, you can also submit again
  with changes.

A maintainer decides.

If two people disagree about who wrote a notebook or who should be credited:
**[Placeholder: how such a dispute is settled.]**

## Questions for the project owner

- Who is the named contact, and how is it reached? (design §9)
- What is the response time? The five working days in design §5.4 is for new submissions, not takedowns.
- May an author withdraw a published notebook at any time, given its open licence? (design §4.4)
- Is an item hidden at once while an urgent request is looked into? (design §9)
- Is the author told of a request and given time to reply before a takedown? (design §9)
- How are authorship and credit disputes settled? (design §4.4)
