---
title: TraceWeaver skill selection review for the frozen CE surface
date: 2026-12-04
status: candidate_recommendation_owner_decision_pending
change: CHG-TW-2026-12-04-001 (owner direction D1 and D2)
proposed_requirement: REQ-TW-146 (candidate)
authority_effect: none until the owner decides and a change record approves each removal
---

# Skill Selection Review for the Frozen CE Surface

## 1. Question

The owner accepted freeze-and-shrink (D1): CE stays pinned at 3.20.0, and the
project moves gradually toward TraceWeaver-native skills. The owner then asked
(D2) for a review of which skills benefit the workflow, including:

- CE skills;
- specialist reviewer agents;
- the systems-engineering skills TraceWeaver built.

This document recommends what to **keep**, **drop**, **add**, and **rebuild
natively**. It changes no files. Each removal needs its own change record,
because removals touch pinned hashes, the model-context map, smoke tests, and
the CE closure audit.

## 2. Selection Test

A skill or agent stays on the packaged surface only if it passes all of these:

1. **Role.** It serves a step in the core flow: idea, brainstorm, plan, work,
   review, compound learning. Otherwise it serves a TraceWeaver authority step:
   requirements, authority gate, traceability, V&V, or baseline control.
2. **Reach.** A `tw-*` wrapper, `lfg`, or `tw-auto` actually routes to it, or a
   reviewer uses it as a lens.
3. **Authority fit.** It does not open an off-host, publication, or remote-rule
   path that TraceWeaver must then neutralize.
4. **Upkeep.** Its value is worth its share of overlay conflicts and pinned
   hashes. Under the freeze, that upkeep is now mostly ours.

The facts in this document come from the packaged tree on branch
`claude/ce-3.40-refresh`. Line counts are Markdown lines per skill directory.
I did not measure real usage, because no usage telemetry exists. Every "drop"
below is therefore a **candidate**, to be confirmed by the W1 behavioral check
in the effectiveness review plan, or by the owner.

## 3. Facts

- **Size.** The package has 55 skills. 18 are `ce-*`, holding about 23,800
  Markdown lines. The other 37 are `lfg`, 28 `tw-*` wrappers, 7
  systems-engineering runtime skills, and `using-agent-skills`.
- **Wrapping.** Every packaged `ce-*` skill has a `tw-*` wrapper, except
  `ce-setup` (`tw-setup` does not call it).
- **Review personas are lenses.** `tw-code-review` and `tw-doc-review` run
  **one** reviewer. They apply CE checklists and personas "only as lenses
  inside this reviewer", and forbid nested reviewer subagents. So the 43 files
  in `plugins/traceweaver-core/agents/` are prompt text used as lenses, not
  agents that are spawned.
- **Agents never referenced.** Three agent files are referenced by no packaged
  skill: `ce-ankane-readme-writer`, `ce-design-implementation-reviewer` and
  `ce-design-iterator`.
- **Agents upstream has removed or renamed.** By 3.40.0 upstream removed or
  renamed `ce-swift-ios-reviewer`, `ce-deployment-verification-agent`,
  `ce-data-migration-reviewer` and `ce-julik-frontend-races-reviewer`.
- **Upstream compound refresh.** Upstream itself folded `ce-compound-refresh`
  into `ce-compound mode:refresh`.
- **New upstream skills.** 3.40.0 adds 21 skills that TraceWeaver does not
  package. Section 6 covers them.

## 4. CE Skills: Recommendation

| Skill | Lines | Flow role | Recommendation | Reason |
|---|---:|---|---|---|
| `ce-brainstorm` | 2,703 | brainstorm | **Keep**, then rebuild natively first | Core step. It is also the step where SE needs capture belongs, so it should become a TraceWeaver-native skill early (section 7). |
| `ce-plan` | 5,066 | plan | **Keep** | Core step. Largest skill. `tw-plan` already owns the requirements preflight in front of it. |
| `ce-work` | 1,650 | work | **Keep** | Core step, and `lfg`/`tw-auto` route to it. |
| `ce-code-review` | 3,141 | review | **Keep** | It is the lens catalog for `tw-code-review`. Its peer-runner `start` is now refused. |
| `ce-doc-review` | 2,381 | review | **Keep** | It is the lens catalog for `tw-doc-review`, and the natural home for requirement-quality scoring. |
| `ce-debug` | 865 | work | **Keep** | Small, local, and useful. No authority conflicts. |
| `ce-compound` | 1,748 | compound learning | **Keep** | It is the "compound" in Compound Engineering, which the product intent names. |
| `ce-ideate` | 2,553 | idea | **Keep for now** | It is the first step of the flow. It is large, so it is a candidate to merge into a native brainstorm later. |
| `ce-commit` | 101 | publication | **Keep** | Tiny. `tw-commit` holds it behind publication gates. |
| `ce-commit-push-pr` | 456 | publication | **Keep** | It is the engine behind the `tw-commit-push-pr` capsule route (REQ-TW-053). |
| `ce-worktree` | 88 | support | **Keep** | Tiny and local. |
| `ce-resolve-pr-feedback` | 591 | review follow-up | **Keep** | Useful after review. It needs `ce-pr-comment-resolver`. |
| `ce-compound-refresh` | 1,049 | compound learning | **Drop (candidate)** | Upstream already merged it into `ce-compound`. Point `tw-compound-refresh` at a native refresh mode of `tw-compound`, or retire it. |
| `ce-sessions` | 404 | evidence | **Drop (candidate)** | Already held. It reads other harnesses' session stores, which is a privacy and provenance risk. Drop it together with `tw-sessions` and `ce-session-historian`. |
| `ce-setup` | 131 | setup | **Drop (candidate)** | No wrapper calls it, and upstream added an unattended publish-as-PR path to it. `tw-setup` stands alone. |
| `ce-strategy` | 329 | upstream grounding | **Drop (candidate)** | It is optional grounding before ideation, and its output is source evidence only. Fold the useful prompt into `tw-ideate`/`tw-brainstorm`. |
| `ce-test-browser` | 340 | verification | **Keep** | It produces verification evidence for web products. |
| `ce-test-xcode` | 208 | verification | **Owner decision** | Keep it only if a consumer product is iOS or macOS. Otherwise drop it with `tw-test-xcode`. |

If all candidate drops are accepted, about 1,900 CE Markdown lines leave the
package, along with 4 `tw-*` wrappers or the CE dependency of one wrapper. The
kept CE set is 14 skills (13 if `ce-test-xcode` goes).

## 5. Specialist Agents (Review and Research Lenses)

The agents are lens prompts, so their cost is upkeep and prompt noise, not
runtime. Curate them into three named sets, and drop the rest.

### 5.1 Keep: code review lenses

| Lens | Why |
|---|---|
| `ce-correctness-reviewer` | Always on. Core defect lens. |
| `ce-testing-reviewer` | Always on. It feeds verification evidence. |
| `ce-maintainability-reviewer` | Always on. |
| `ce-project-standards-reviewer` | Always on. It checks AGENTS.md and CLAUDE.md rules. |
| `ce-security-reviewer` | Conditional. High-consequence. |
| `ce-reliability-reviewer` | Conditional. |
| `ce-performance-reviewer` | Conditional. |
| `ce-api-contract-reviewer` | Conditional. It is an interface lens, which matters for SE. |
| `ce-data-migration-reviewer` | Conditional. Upstream removed it; keep it as TraceWeaver-owned text. |
| `ce-adversarial-reviewer` | Conditional, for large or high-risk diffs. |
| `ce-previous-comments-reviewer` | Conditional. It keeps review findings closed. |

### 5.2 Keep: document review lenses

| Lens | Why |
|---|---|
| `ce-coherence-reviewer` | It catches contradictions and terminology drift, which overlaps the set characteristic RQC-S2. |
| `ce-feasibility-reviewer` | It overlaps RQC-I6 and RQC-S3. |
| `ce-scope-guardian-reviewer` | It catches scope creep beyond the approved authority. |
| `ce-product-lens-reviewer` | It is a validation-side lens: is this the right thing? |
| `ce-security-lens-reviewer` | Plan-level threat gaps. |
| `ce-adversarial-document-reviewer` | For high-stakes documents. |
| `ce-design-lens-reviewer` | Keep only while UI products are in scope. |

### 5.3 Keep: research agents

| Agent | Why |
|---|---|
| `ce-repo-research-analyst` | Grounding for plans. |
| `ce-learnings-researcher` | It reads `docs/solutions`, which closes the compound loop. It is the most referenced agent (11 skills). |
| `ce-spec-flow-analyzer` | It finds gaps in user flows and specs. This is close to SE needs analysis, so it is a strong SE fit. |
| `ce-git-history-analyzer` | Change rationale and impact evidence. |
| `ce-best-practices-researcher`, `ce-framework-docs-researcher`, `ce-web-researcher` | External grounding. Their output stays source evidence only. |
| `ce-pr-comment-resolver` | Needed by `ce-resolve-pr-feedback`. |

### 5.4 Drop (candidates)

| Agent | Reason |
|---|---|
| `ce-ankane-readme-writer` | Unreferenced. Specific to Ruby gems. |
| `ce-design-implementation-reviewer`, `ce-design-iterator`, `ce-figma-design-sync` | Unreferenced, or tied to Figma. Outside the SE scope. |
| `ce-swift-ios-reviewer` | Removed upstream. Keep it only if `ce-test-xcode` stays. |
| `ce-julik-frontend-races-reviewer` | Renamed upstream and tied to one framework. Fold the race-condition idea into the reliability lens. |
| `ce-deployment-verification-agent` | Removed upstream. Deployment is a held claim in TraceWeaver. |
| `ce-architecture-strategist`, `ce-code-simplicity-reviewer`, `ce-data-integrity-guardian`, `ce-pattern-recognition-specialist`, `ce-performance-oracle`, `ce-security-sentinel` | Older generalists that overlap the persona lenses in 5.1. Keeping both doubles the prompt text with no new lens. |
| `ce-agent-native-reviewer` | Niche. Keep it only if TraceWeaver reviews agent tooling as a product. |
| `ce-slack-researcher`, `ce-issue-intelligence-analyst` | They pull external organization data. That is a provenance risk, and it is not needed for the flow. |
| `ce-session-historian` | Goes with `ce-sessions`. |

The result is 11 code lenses, 7 document lenses and 8 research or support
agents (26 files), down from 43.

## 6. New Upstream 3.40.0 Skills

Under the freeze, nothing is imported. The table records whether an idea is
worth rebuilding natively later. Each assessment rests on the skill's upstream
description only; none of them were run.

| Upstream skill | What it does (per its description) | Recommendation |
|---|---|---|
| `ce-simplify-code` | Simplifies code while preserving behavior, after implementation and before review | **Rebuild natively (high).** It fits between `tw-work` and `tw-code-review`, and needs no off-host path. |
| `ce-retro` | Finds what in the repo's environment keeps costing agents time | **Rebuild natively, inside `tw-compound`.** It extends compound learning. |
| `ce-handoff` | Session handoff and resume | **Consider.** It overlaps task capsules, so a native version should write a capsule. |
| `ce-help` | Orients the user and recommends the next command | **Consider, natively.** It overlaps the "next step" rule in AGENTS.md. A small `tw-help` could print the gate state. |
| `ce-noslop` | Plain-prose rewrite | **Optional.** Useful for public docs, but not a workflow step. |
| `ce-explain`, `wtf`, `ce-pov` | Explanation and judgment helpers | Skip. They are host-model behavior, not workflow. |
| `ce-prototype`, `ce-bakeoff` | Throwaway prototypes and competing solutions | **Consider later as an SE trade study.** A native version should record alternatives and selection criteria as a design decision (section 7). |
| `ce-optimize` | Measured optimization loop | Skip for now. |
| `ce-babysit-pr`, `ce-polish`, `ce-dogfood` | Long-running PR watch, live UX polish, autonomous browser QA that commits | **Skip.** Autonomous commits and publication conflict with held publication claims. |
| `ce-proof`, `ce-promote`, `ce-product-pulse`, `ce-sweep`, `ce-riffrec-feedback-analysis` | External publishing, marketing, and feedback ingestion | **Skip.** They depend on external services, which is a provenance risk. |
| `ce-retune`, `ce-skill-work` | Skill corpus maintenance | Skip for the product. They may be useful as internal tools for maintaining TraceWeaver itself. |

## 7. TraceWeaver Systems-Engineering Skills

| Skill or guide | Current state | Recommendation |
|---|---|---|
| `requirements-reviewer` | runtime skill | **Keep. It is central.** It now carries the characteristic scoring and the lint (D4). Next, wire the lint into `tw-plan`'s preflight as a reported (not blocking) step. |
| `systems-engineering-traceability` | runtime skill | **Keep.** Backbone of the traceability chain. |
| `verification-planner` | runtime skill | **Keep.** Also use it as a **verification-evidence lens** in `tw-code-review`. |
| `validation-planner` | runtime skill | **Keep.** Also use it as a **validation lens** in `tw-doc-review`, next to `ce-product-lens-reviewer`. |
| `risk-gap-change-control` | runtime skill | **Keep.** It is the route for missing authority. |
| `baseline-configuration-control` | runtime skill | **Keep.** Use it as a **baseline lens** before merge, because evidence goes stale when files change. |
| `technical-review-and-audit-gate` | runtime skill | **Keep.** It issues gate decisions. |
| `needs-and-requirements-capture` | guide only (in `tw-brainstorm` references) | **Promote to a runtime skill.** It is the right base for the native brainstorm. Stakeholder needs should come before requirements, and it could replace the candidate `tw-grill` role. |
| `design-decision-reviewer` | guide only (in `tw-plan` references) | **Promote to a lens.** It would check decision records: options, criteria, rationale. Combine it with the trade-study idea from section 6. |
| `architecture-and-interface-reviewer` | guide only (in `tw-plan` references) | **Promote to a lens.** It is an interface lens, paired with `ce-api-contract-reviewer`, and fills the largest SE gap in the CE lenses. |
| `traceweaver-lifecycle-orchestrator` | private only | Keep it private. `tw-auto`/`tw-lifecycle` already cover the public route. |

### 7.1 Proposed new SE specialist lenses

These are lenses, not new skills, so they add no wrapper or hook. Each one
would need a candidate requirement before it is built.

1. **Requirement-quality lens.** It runs `requirement-quality-lint.py`. It is
   used in `tw-doc-review` and the `tw-plan` preflight whenever the reviewed
   document holds requirements.
2. **Interface lens.** Built from `architecture-and-interface-reviewer`. It
   checks that interfaces are identified, owned, versioned and specified on both
   sides.
3. **Design decision lens.** Built from `design-decision-reviewer`. It checks
   that a decision names its options, criteria, rationale and the requirement it
   serves.
4. **Verification-evidence lens.** Built from `verification-planner`. It checks
   that each changed behavior has a method, a pass condition and a result
   artifact.
5. **Validation lens.** Built from `validation-planner`. It checks that the
   validation question is still answerable, and is not answered by test results
   alone.
6. **Hazard and failure lens.** This one is new. It asks what happens when the
   component fails, who notices, and which requirement covers it. It would be
   written from general practice in original TraceWeaver wording, and only if a
   consumer project needs safety or mission assurance. **Owner decision.**

## 8. Resulting Surface (If Accepted)

| Group | Before | After |
|---|---:|---|
| `ce-*` skills | 18 | 14, or 13 without Xcode |
| `tw-*` wrappers and `lfg` | 29 | 27 or 28 (drop `tw-sessions`; retire or retarget `tw-compound-refresh`; retarget `tw-strategy`) |
| SE runtime skills | 7 | 8 (adds needs capture) |
| Lens and agent files | 43 | 26, plus 5 or 6 SE lenses |

The lens and agent "After" figure counts the 11 code lenses, 7 document lenses
and 8 research or support agents in section 5.

## 9. Order of Work

Each step is a separate change record and PR, smallest first:

1. **Drop the unreferenced and removed-upstream agent files.** These are low
   risk. Expect the CE closure audit, the inventory hashes and the
   model-context map to need updates.
2. **Drop `ce-sessions`, `tw-sessions`, `ce-session-historian` and
   `ce-setup`.** These are already held, or unwired.
3. **Fold `ce-compound-refresh` into a native `tw-compound` refresh mode.**
4. **Add the requirement-quality lens** to `tw-doc-review` and the `tw-plan`
   preflight. Promote REQ-TW-148 first.
5. **Promote `needs-and-requirements-capture`** and start the native brainstorm.
6. **Promote the interface and design-decision lenses.**
7. **Later:** a native simplify step, retro inside `tw-compound`, and a
   trade-study step.

## 10. Owner Decisions Needed

1. Do you accept the candidate drops in sections 4 and 5?
2. Should `ce-test-xcode` and `ce-swift-ios-reviewer` stay? Keep them only if a
   consumer ships for iOS or macOS.
3. Should the hazard and failure lens (7.1, item 6) be added?
4. Should `needs-and-requirements-capture` replace the candidate role of
   `tw-grill`, or sit beside it?

## 11. Held

- No skill is removed or added by this document.
- REQ-TW-146 and REQ-TW-148 remain candidates until `tw-requirements-review`.
- No runtime, enforcing, release or conformance claim is made.
