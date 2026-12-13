# Adversarial review of the revised design and task list

## Problems, most serious first

1. **Upload PRs break the "no secrets" rule and publish unreviewed content.** A function pushing a branch into `QuantEcon/notes` creates a same-repo PR, so `pull_request` workflows get secrets. A minor's or abuser's file is also public, and permanent in `refs/pull/N`, before anyone reviews it. No credential is "scoped to opening pull requests": it needs a GitHub App with contents and pull-requests write. Fix `upload` and design §5.1/§7: the App pushes to a separate intake fork or repo so PRs are fork PRs; add a check that a declined submission can be purged.

2. **Recording the Discussion number cannot work as written.** The build must commit to `main`, which `repo` protects with required review, and a `GITHUB_TOKEN` push triggers no rebuild. The schema also requires `discussion` before the thread exists. Fix `discussion`, `schema` and §4.2/§6.2: make the field optional and find-or-create the thread by a slug marker, or create it in the publish action before merge. Add a check that a re-run creates no duplicate.

3. **The 45-day window blocks the whole build.** `p2: [p1]` holds every phase 2 task until `consent` closes, yet p1's done-when says only "email sent". Fix: delete `p2: [p1]` and split `consent` into steps, S2 with `Waits for: 45 days after the mailing`. `legacy-publish` alone waits.

4. **No one owns publication.** Slug assignment, the "one action", telling the submitter and prior-author priority fall between `upload`, `screen` and `discussion`. §5.4 assigns the slug at publication, but the folder and the uniqueness check need it in the PR. Reporting outcomes needs the email stored and a mail service, which contradicts "never written", "no database" and "only two secrets" (add preview-deploy and challenge secrets). Fix: add a `publish` task and correct §5.4/§7.

5. **Tracker promises what no task delivers.** "Its author is notified of replies" is false for the no-account authors the project targets; `discussion` only emails them once. Reword it, or add email notification. Unverified logins from the form also let the bot ping arbitrary GitHub users: mention only PR authors.

6. **Missing dependencies.**
   - `discussion`: add `build`, `theme`, `bakeoff`. The discussion panel is in no task's done-when.
   - `sanitise`: add `bakeoff`, for the render-time pass and CSP.
   - `legacy-publish`: add `sanitise`, `theme`, `build`, plus a check that legacy notebooks pass the sanitiser.
   - `upload`: add `build`, `theme`.
   - `gallery`: add `discussion`, for the "recently discussed" sort.
   - `open`: add `launch`, `policies`.
   - `link`: add `upload`, `screen`, `build`.
   - `runtime`: add `legacy-review`, `build`.

7. **Open choices that are Decisions under QEP-6.** Legal review of the minors and privacy rules is made by others and sits on the critical path. So are the renderer ruling (currently a done-when inside `bakeoff`) and whether notebook text may go to a model provider, which also covers `legacy-review` sending unlicensed notebooks before consent. Open each as a `Decision` assigned to @mmcky with native blocks.

8. **Minors.** The form asks no age, so the naming rule cannot be applied. Add to `policies`: minimum age, a self-declared under-18 flag, email retention period, and that names cannot be withdrawn from git history.

9. **`legacy-review` is unbuildable as stated.** "Current environment" is undefined for Python, Julia and R, with no timeout or network rule. Public Actions logs contradict "stored privately", and `project-notes` holds no code. Name a private repo or offline container.

10. **Scheduled jobs die and the export has no home.** GitHub disables schedules after 60 quiet days. Trigger on `discussion_comment`. §4.3 forbids committing the JSON export, and commenters' data in git contradicts the legacy-comments decision. Name a destination.

11. **Schema lacks fields.** Editor's pick, archived and display-only flags are missing, and `not-stated` needs a legacy-only rule.

12. **Contradictions.** `launch` gives Julia "Colab only where known to work" (untestable), while §6.4 gives Colab. §8 says the review run supplies bake-off renders, while `bakeoff` renders without executing. No-account authors cannot "reply on the pull request" (§5.3).

13. **`bakeoff` criteria gaps.** Add: works under a meta-tag CSP (Pages sets no headers), and fits Pages' 1 GB limit at 1,000 × 10 MB.

14. **Shape faults.**
    - Prose `Blocked by:` duplicates native dependencies on `theme`, `gallery`, `legacy-publish`, `nblink`.
    - "Needs from a person: none" is false: #8 and #10 need @mmcky.
    - Phase 3 has no tracker check; add one or unparent it.
    - "If not, the owner reviews" is not a check.
    - `Who must act` is missing on `build`, `upload`, `screen` (accounts, secrets, App install).

15. **Missing work.** Function monitoring and kill switch; cost caps (model input truncation, daily spend); `noindex` previews built only after checks pass; a staging rehearsal before DNS; takedown execution; a fallback if the backup yields few emails; corrections by no-account authors.

16. **Vague checks.** `theme`: "display correctly", "recognisably Notes", "no serious faults" (name the tool and level). `build`: analytics depends on QuantEcon/meta#329.

## Checked and sound
- No dependency cycle.
- Licence defaults, legacy display-only, no auto-merge, votes and views deferred, and a tool-less model all match the owner's decisions.
- The tracker has no checklist, and phases are Tasks.
- Backup privacy checks are sound.

## Not verified
- Whether a workflow token can open threads in a maintainer-only category.
- Status of QuantEcon/meta#329.
- Existing issue numbers and QEP-2 labels.
- Whether the backup has emails.
- Colab's Julia and R support.
