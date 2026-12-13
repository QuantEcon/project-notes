## Adversarial review: running, licensing, migration, analytics, sequencing

Web checks were done 13 Dec 2026. I could not open the GitHub API for the QuantEcon repos, so repo facts come from public web pages.

| # | Decision | Verdict | Strongest objection | Do instead |
|---|---|---|---|---|
| 1 | notebook.link for author repos only; gallery-stored notebooks get no browser launch | **Change, after a test** | The easiest submission route and all legacy content get the worst experience. The service is live and "free for all" for public sharing, but its terms (21 Nov 2025, French law) give no uptime guarantee, allow changes on notice, and reportedly grant QuantStack a licence over public content including promotion and AI training. | Ship our own JupyterLite (jupyterlite-xeus, one shared `quantecon` environment) with the site for gallery-stored notebooks. Keep notebook.link as an extra button for author repos. Don't lead with the showcase pitch. |
| 1b | Other launch targets | Keep Colab and download | Binder is three federation members (2i2c, GESIS, BIDS), self-described "research pilot, no guarantees". Codespaces bills the reader. marimo needs a format conversion. Thebe needs a kernel anyway. | Binder as an optional button for author repos. Julia has no browser route: Colab or download only. |
| 2 | Opt-in scheduled CI execution with a dated badge | **Change (cut from v1)** | The badge measures dependency drift, not correctness. Unpinned `environment.yml` files will go red within months and nobody will fix them. Cost is not the issue: standard runners are free for public repos. | Execute once at submission in a no-secrets PR job and publish "executed on <date> with <lock file>". Or link the author's own CI badge. |
| 3 | Legacy shown as "licence not stated"; republish and archive comments with only a pre-cutover notice | **Change** | Upload gave at most an implied licence to display on QuantEcon's site. It did not cover relicensing, third-party launch or forks. The notebooks are already public in `notebook-gallery` with no licence file, and the Feb 2025 closure notice said nothing about consent or removal. | Email every author now. Display-only for non-responders after a 30–60 day opt-out window, licence by explicit opt-in, and a public takedown route. The plan's "no launch buttons that copy content" rule is right. |
| 3b | Archived comments with display names | **Change** | Third-party personal data committed to a public git history cannot really be removed (forks, clones). Value is low. | Count them first. Default is not to publish; at most, publish with names removed. |
| 3c | Licence list | Change | CC BY-SA on a whole notebook blocks code reuse. A free choice from four fragments the corpus. | One default: `CC-BY-4.0` for prose and `BSD-3-Clause` for code, as an SPDX expression, plus a checkbox attesting rights to embedded data and figures. |
| 4 | Restore the Mongo dump for metadata, comments, votes, identities | **Keep, but shrink** | The dump's real value is narrow: old IDs, deleted flags, and emails for the consent contact. Votes and views are worthless (views were incremented on every read). | One offline `mongorestore` of the S3 dump; do not boot the AMI. Extract id, slug, date, topics, display name, deleted flag. Keep emails private for one mailing. Drop legacy score and views. |
| 4b | Redirects | Keep, minimal | The site has been dead 22 months and GitHub Pages cannot issue 301s. | Stub pages for `/submission/<id>` only; skip `/user/<id>`. |
| 5 | GA4 with public per-page view counts via the Data API | **Change** | GA4 cookies need opt-in consent for EU visitors. With a banner plus ad-blockers, counts undercount badly, and at ~100 notebooks the ranking is noise. It also adds a second secret to CI. | No public view counts in v1; sort by date and reactions. If the org needs GA4 for reporting, load it only after consent and don't display counts. Otherwise use a cookieless counter, as the owner's original proposal did. |
| 6 | One Zenodo DOI per notebook | **Change** | The GitHub integration archives the whole repo per release under one concept DOI. Per-notebook DOIs need API deposits with a token in CI, and the records are permanent, which conflicts with takedown and unlicensed content. | v1: a citation block with a commit permalink, an optional author-supplied `doi:` field, and `CITATION.cff`. Software Heritage IDs for the repo. Opt-in API deposits later, for licensed notebooks only. |
| 7 | Five phases, migration last | **Change** | Section 9 is stale: the server was switched off in Feb 2025, so there is nothing to cut over or decommission. Legacy content is the seed content, not phase 4. | See below. |

## Top 5 changes, ranked

1. **Test demand before building anything.** The riskiest assumption is that economists will submit through GitHub. The old site gathered roughly 106–120 notebooks in about six years, and `notebook-gallery` has invited PRs since Feb 2025 yet shows only 9 commits. Cheapest experiment: the consent email you must send anyway, plus a Discourse post, linking a one-page static prototype and asking for submissions by PR. Count replies and submissions over six weeks.
2. **Move author contact and consent to phase 0.** Publish only consented or non-objected notebooks, and curate them: the README lists 120 entries including "Test Notebook" and duplicates.
3. **Cut v1 down.** Keep MyST render, index, Pagefind, PR-only submission, giscus, and Colab and download buttons. Cut the AI check and auto-merge (at one or two submissions a month a maintainer can read them), the issue-form bot, nightly counts, view counts, Zenodo, scheduled execution and author-repo fetching.
4. **Run a browser-runtime spike before committing to either launch design.** Try 20 legacy notebooks in a shared xeus-python environment and record how many run. I expect few: old APIs, Julia content, a single-threaded runtime, and two numba bugs still open with no upstream reply since 20 Aug 2026. If under about half run, ship Colab and download only.
5. **Drop GA4 view counts and legacy comments, scores and views from the public site.** Never commit emails, OAuth IDs or access tokens (the owner's proposal says tokens were stored in user documents), viewer arrays, per-user votes, flags or deleted submissions. Confirm the old backup git repo is private.

## Verified notebook.link facts

- Commit URL form: `notebook.link/github.com/{owner}/{repo}/commit/{sha}/`, with `/github/…` as the canonical form.
- 50 MB repository limit; `environment.yml` at the root or in `.nblink/`.
- Kernels: xeus-python, xeus-r, xeus-cpp, xeus-octave. No Julia.
- numba 0.67 is on emscripten-forge, single-threaded. `quantecon` imports and runs. JAX is not packaged; funding for that is under discussion.

## Could not verify

- Bookshelf's actual terms of use; I found none.
- The exact wording of notebook.link terms Article 9.2 (AI training), and whether it applies to repos that are merely linked. Read it before pitching.
- One environment per repo (implied, not stated), iframe embedding, and the URL parameter for opening a specific file.
- PR count, licence and file count of `notebook-gallery`; the Julia share of legacy notebooks.
- Whether Colab accepts a commit SHA in its GitHub URL, and its native Julia runtime (both from memory).
- Current Binder capacity, and the size of the GA4 undercount.
- A reported Oct 2026 change to GitHub Actions billing (secondary sources only).
- That cookieless counters need no consent in every EU state.
