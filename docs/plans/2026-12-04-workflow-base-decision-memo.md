---
id: TW-MEMO-2026-12-04-WORKFLOW-BASE-001
status: draft_for_challenge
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
| Files / Markdown lines / scripts | 288 / ~21.9k / 43 | 80 / ~3.4k (all 15 skills) / few |
| Off-host model execution | Yes: cross-model peers, elevation, acpx, Pi/omp hosts, cheaper worker models | None found |
| Remote content injection | Compound Packs (remote git rule sources) | None |
| Publication paths | Several (commit, commit-push-PR, setup PR, babysit handoff) | One (`finishing-a-development-branch`) |
| Release churn on our surface | 20 minor releases in 4 months; about +31k / −14k lines | v7.x; smaller surface |
| Licence | MIT | MIT |
| Already used by TW | 18 of 28 `tw-*` wrappers delegate to CE engines; 54 overlaid files; 27 conflict on refresh | SessionStart hook mechanism (REQ-TW-079) |

What a large share of TraceWeaver's CE overlay work does:

- holds CE features: off-host execution and autonomous publication;
- reconciles CE churn.

Neither of these is systems-engineering value.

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
| compound learning | ce-compound | none (writing-skills is adjacent) |
| browser / xcode test, sessions | ce-test-*, ce-sessions | none |

### Constraint

INTENT-TW-004, INTENT-TW-007 and INTENT-TW-008 define TraceWeaver as "the
Compound Engineering method repackaged". Changing the base is therefore a
**stakeholder-intent change**. It needs change control and requirements
review, not just a refactor.

## Options

| | Option | Gains | Costs and risks |
|---|---|---|---|
| A | Stay on CE, refresh to 3.40.0 (PR #70) | No intent change; full coverage | Large, permanent overlay and refusal burden; CE's direction (more autonomy, more off-host routes) diverges from TraceWeaver's |
| B | Switch the base to Superpowers | About 6× smaller surface; aligned philosophy (TDD, evidence-before-claims, approval gate); almost no refusal work; one publication point | Gaps in ideate, strategy, doc-review, compound, PR feedback and test skills; intent change; migration for current users; Superpowers' own bootstrap competes with TW's; single-maintainer dependency |
| C | Own a lean TraceWeaver-native core and vendor nothing wholesale | About 8–10 TW-owned workflow skills written for authority/V&V from the start; borrows ideas from both under MIT with attribution; no refresh debt | Most up-front writing; loses "familiar CE names" positioning; TraceWeaver must maintain the craft content itself |
| D | Hybrid: Superpowers as the base, plus a few kept TW-native pieces | B's gains, with the coverage gaps closed by small TW-native compound, doc-review and ideate skills | Two lineages to track; coherence risk |

## Preliminary recommendation (to be challenged)

1. **Pause the CE 3.40.0 refresh** (PR #70 → hold). Do not spend U1–U8 on a
   base we may drop. The 3.20.0 pin is still functional.
2. Decide with evidence, not taste. Add a **Superpowers arm** to W1 of the
   effectiveness review (PR #69), so that P1, P2 and P4 run under:
   - CE-only;
   - Superpowers-only;
   - TraceWeaver over CE.

   This tests whether the base matters for authority behaviour and overhead.
3. Leaning: **D or C**. TraceWeaver's value is the authority, V&V and
   traceability layer, not the craft workflow. A small, stable, aligned base
   (Superpowers) or TraceWeaver-owned skills minimise wrapper work and match
   the review's "lean core" direction.
4. If D or C is chosen, raise a change record amending INTENT-TW-004, 007 and
   008, then run `tw-requirements-review` before any implementation.

## Open decisions for the owner

1. Pause PR #70 now?
2. Add the Superpowers arm to the review (W1)?
3. Is it acceptable to change the "CE repackaged" product identity?
