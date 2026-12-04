---
id: TW-MEMO-2026-12-04-WORKFLOW-BASE-001
status: revised_after_fable_challenge_awaiting_owner_decision
revision: 2
date: 2026-12-04
authority_effect: none
decision_owner: Oxiom Systems product owner
---

# Which workflow base should TraceWeaver wrap: CE, Superpowers, or its own?

The owner asked whether TraceWeaver should keep Compound Engineering (CE) as
its workflow base. They suggested that `obra/superpowers` may fit better. This
memo sets out the facts and options; it changes nothing.

## Facts (measured 2026-12-04)

| | CE (selected 17 skills, 3.40.0) | Superpowers 7.0.2 |
|---|---|---|
| Files / all-Markdown lines / scripts | 269–288 / ~21.4–21.9k / 36–43 | 80 / ~8.5k (≈3.4k in SKILL.md alone) / few. Like-for-like, CE is **≈2.5× larger in lines and ≈3.6× in files**, not 6× |
| Off-host model execution | Yes: cross-vendor peers, elevation, acpx, Pi/omp hosts | No cross-vendor dispatch. It does mandate cheaper-model subagents per role (`subagent-driven-development`) and runs a local brainstorm web server |
| Remote content injection | Compound Packs (remote git rule sources) | None |
| Publication paths | Several (commit, commit-push-PR, setup PR, babysit handoff) | One push/PR point (`finishing-a-development-branch`), but brainstorming and writing-plans commit without a gate |
| Release churn | 57 tags in 4 months (3.20.0 → 3.40.0); about +29–31k / −14–15k lines; mostly `fix` commits | v6.0 → v7.0.2 in about 5 months; brainstorming rewritten in 7.0.x |
| Licence | MIT | MIT |
| Already used by TW | 18 of 28 `tw-*` wrappers delegate to CE engines; 54 overlaid files; 27 conflict on refresh | SessionStart hook mechanism (REQ-TW-079) |

**Correction (from the challenge).** The overlay itself is small:

- about 1,130 changed lines across the 54 files, about 5% of the vendored
  surface;
- of those, about 220 lines are refusals or holds, and about 290 are authority
  or trace lines.

The real cost is **merge conflict against upstream churn**. For example,
`ce-plan/SKILL.md` has 71 TraceWeaver lines against 812 upstream lines.

### Workflow coverage by Superpowers

| TraceWeaver step | CE engine | Superpowers equivalent |
|---|---|---|
| ideate / strategy | ce-ideate, ce-strategy | none |
| brainstorm → spec | ce-brainstorm | brainstorming (design spec with a user approval gate) |
| plan | ce-plan | writing-plans |
| work | ce-work | executing-plans, subagent-driven-development, test-driven-development |
| verification | (inside ce-work) | verification-before-completion ("evidence before claims") |
| code review | ce-code-review | requesting-code-review, receiving-code-review |
| doc review | ce-doc-review | none |
| debug | ce-debug | systematic-debugging |
| worktree | ce-worktree | using-git-worktrees |
| commit / PR | ce-commit, ce-commit-push-pr | finishing-a-development-branch |
| PR feedback | ce-resolve-pr-feedback | receiving-code-review (partial) |
| compound learning | ce-compound | none (`writing-skills` is not compound learning) |
| requirements review | (TraceWeaver-owned) | none |
| browser / xcode test, sessions | ce-test-*, ce-sessions | none |

### Superpowers fit problems (verified)

- **Skill-as-authority bootstrap.** `using-superpowers` says that if there is
  "even a 1% chance a skill might apply ... YOU DO NOT HAVE A CHOICE". It is
  injected at SessionStart. This contradicts TraceWeaver's "skills are
  capabilities, not authority". User instructions do win, but only through an
  overlay on its core skill.
- **Hard chain.** `brainstorming`'s gate forces "invoke writing-plans and no
  other skill". There is no slot for requirements review, the authority gate
  or V&V definition. The approved artefact is a design doc, not a need or
  requirement, and validation is absent.
- **TDD "Iron Law".** It does not fit documents and requirements work, which
  is most of TraceWeaver's own work.
- **Thin review.** One reviewer prompt, against CE's roughly 26 review
  personas, and no doc review.

### Owner capacity (repo history)

Commits per month: 56, 25, 49 and 29 (May–Aug 2026), then 3 in October and 2
in December. `docs/solutions/` holds one learning, so CE's compound loop is
barely used in practice.

### Constraint

INTENT-TW-004, INTENT-TW-007 and INTENT-TW-008 define TraceWeaver as "the
Compound Engineering method repackaged". Changing the base is therefore a
**stakeholder-intent change**. It needs change control and requirements
review, not just a refactor.

## Options

| | Option | Gains | Costs and risks |
|---|---|---|---|
| **A−** | **Freeze and shrink CE.** Stay pinned at 3.20.0 and stop tracking upstream. Cut the packaged CE surface to the engines that carry weight (plan, work, code-review, doc-review, brainstorm, debug). **Delete** off-host files rather than refuse them. Add a runner-level refusal for anything left | No intent change (a scoped change under REQ-TW-059); refresh-conflict cost goes to about zero; smaller surface; keeps review depth | Upstream improvements lost; a frozen fork slowly ages; still CE-shaped |
| C-lite | **Replace frozen engines gradually with TraceWeaver-native skills**, heaviest overlay first (`ce-work`, `ce-commit-push-pr`), with `vv-evidence` as the template | Ends in a lean, TW-owned core built for authority and V&V; paced to capacity | Craft content becomes TraceWeaver's to maintain; amend the intents when the last CE engine goes |
| A | Full refresh to 3.40.0 (PR #70) | Upstream parity; no intent change | 27 conflicts now and again every few months; CE's direction (more autonomy, more off-host routes) diverges from TraceWeaver's |
| D / B | Superpowers as base (with TW-native gap fills) | Smaller, aligned verification ethos | Only about 2.5× smaller; brings its own control philosophy (1% rule, hard chain, TDD law) needing overlays; intent change, migration and invalidated 0.6.0 evidence |
| C | Full TraceWeaver-native rewrite now | Cleanest end state | Not realistic at current capacity |

## Recommendation (revised after challenge)

1. **Adopt A− now, with C-lite as the direction.** The deciding criterion is
   recurring owner-hours spent on non-systems-engineering upkeep, given about
   two commits a month.
2. **Hold PR #70**, the full 3.40.0 refresh. There is one carve-out: refresh
   plan R2 found that the five packaged `peer-job-runner.py` copies have no
   refusal of their own. Add a **runner-level off-host refusal** now. It is
   cheap, does not depend on the pin, and should not wait.
3. **Do not switch to Superpowers.** Borrow ideas from it under MIT with
   attribution, for example the "evidence before claims" verification
   discipline and the design approval gate, when writing C-lite skills.
4. **Do not add a Superpowers arm** to the review. W1 stays CE-only against
   TraceWeaver over CE. Add a lean TW-native arm only if that result is
   ambiguous.
5. Any base or intent change goes through a change record and
   `tw-requirements-review` first.

## Open decisions for the owner

1. Accept A− (freeze and shrink) with C-lite as the direction?
2. Which CE engines to keep in the shrunk surface? The proposal is plan, work,
   code-review, doc-review, brainstorm and debug. Drop ideate, strategy and
   the test skills, or keep them frozen as-is?
3. Approve the runner-level off-host refusal as an immediate small fix?
