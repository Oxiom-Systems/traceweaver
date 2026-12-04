---
title: Session handover - TraceWeaver review, CE freeze-and-shrink, requirement quality
date: 2026-12-04
from: Claude Code cloud session (sandbox ran out of memory for tw-graph)
to: local Mac session (Claude Code or Codex) with enough memory
status: handover_ready
---

# Session Handover (2026-12-04)

## 1. Why Hand Over

The cloud sandbox cannot run `tw-graph refresh`. The authority graph under
`.traceweaver/graph/` is about 2 GB, and the refresh is killed (exit 137)
while re-parsing it. Until the freshness receipt
`.traceweaver/tw-graph-freshness.json` is refreshed, the CI `smoke` job fails
on both open PRs with `tw_graph_finding=stale_freshness_receipt`.

The graph is gitignored. Only the receipt is committed, so the Mac must build
the graph locally and commit the refreshed receipt.

No Mac folder can be attached to the cloud session right now. The listed Mac
folders are either inside `~/Library` or not offered to cloud sessions. So
continue locally, either in Claude Code or Codex on the Mac or by hand.

## 2. State at Handover

### 2.1 Pull requests (both open, both drafts, base `main` at `8a00622`)

| PR | Branch | Head | Content |
|---|---|---|---|
| [#69](https://github.com/Oxiom-Systems/traceweaver/pull/69) | `claude/dazzling-ritchie-vguyl5` | `f5d1d49` | Effectiveness and SE-fidelity review plan (revision 4), challenged by Fable |
| [#70](https://github.com/Oxiom-Systems/traceweaver/pull/70) | `claude/ce-3.40-refresh` | see `git log` | CE freeze-and-shrink: decision evidence, off-host runner refusal, requirement quality scoring, skill selection review, this handover |

### 2.2 Done on PR #70

| Owner decision | Result | Evidence |
|---|---|---|
| D1: freeze CE at 3.20.0 and shrink | Accepted. Recorded in the change record. | `.traceweaver/changes/CHG-TW-2026-12-04-001-ce-freeze-shrink-and-requirement-quality.yml` |
| D2: review which skills to keep | Review written. Owner decisions pending. | `docs/plans/2026-12-04-skill-selection-review.md` |
| D3: block other-vendor model jobs in the runner | Implemented. All 5 `peer-job-runner.py` copies refuse `start` with exit 2. | Smoke `scripts/traceweaver-smoke-offhost-runner-refusal`: **passes in CI** |
| D4: requirement quality scoring | Implemented. Characteristic profile (RQC-I1..I10, RQC-S1..S6), mechanical rules (RQL/RQS), lint script. | `plugins/traceweaver-core/skills/requirements-reviewer/references/requirement-quality-scoring.md`, `.../scripts/requirement-quality-lint.py`; smoke `scripts/traceweaver-smoke-requirement-quality-lint`: **passes in CI** |

Supporting documents on the same branch:

- `docs/plans/2026-12-04-ce-3.40.0-selected-refresh-plan.md`: CE 3.40.0 delta
  and conflict inventory, kept as evidence. The refresh will not run.
- `docs/plans/2026-12-04-workflow-base-decision-memo.md`: CE versus
  Superpowers. It recommends freeze-and-shrink and no switch.

### 2.3 Lint result on `requirements.md` (128 requirements)

| Worst finding | Requirements |
|---|---|
| block | 0 |
| major | 96 |
| minor | 20 |
| note only, or clean | 12 |

The top rules are house style:

| Rule | What it flags | Requirements |
|---|---|---|
| RQL-07 | More than one sentence | 87 |
| RQL-06 | Slash between words | 72 |
| RQL-08 | More than one binding term | 63 |

Every row has intent, verification, validation, source and status filled in.
This is one owner style decision, not 96 defects.

### 2.4 New gap from the owner's observation

`.traceweaver/gaps/GAP-TW-2026-12-04-009-multi-level-multidiscipline-traceability.yml`
records the owner's observation:

- TraceWeaver must trace user requirements to system requirements, then to
  discipline requirements, then to V&V and final approvals.
- That chain is needed so it works on multidisciplinary projects, not only on
  code.

Today the baseline has one requirement level and no allocation table. It has no
approval fields for each level and no shape for non-software evidence. The gap
proposes a direction only; it is not authority.

## 3. Mac Steps

### 3.1 Get the branch

```bash
git clone https://github.com/Oxiom-Systems/traceweaver.git
```

```bash
cd traceweaver
```

```bash
git fetch origin claude/ce-3.40-refresh claude/dazzling-ritchie-vguyl5
```

```bash
git checkout claude/ce-3.40-refresh
```

If you already have a clone, run `git fetch` and then
`git checkout claude/ce-3.40-refresh && git pull`.

Prerequisites: Ruby 3.3 or later (the sandbox used 3.3.6) and Python 3.11 or
later (the sandbox used 3.13). Several smokes need a UTF-8 locale:

```bash
export LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8
```

### 3.2 Refresh the tw-graph receipt for PR #70

```bash
plugins/traceweaver-core/skills/tw-graph/scripts/traceweaver-tw-graph refresh --root . --cycle-id ce-freeze-shrink-20261204
```

```bash
plugins/traceweaver-core/skills/tw-graph/scripts/traceweaver-tw-graph check --root .
```

```bash
scripts/traceweaver-smoke-tw-graph
```

Then commit only the receipt:

```bash
git status --short
```

```bash
git add .traceweaver/tw-graph-freshness.json && git commit -m "chore: refresh tw-graph freshness receipt for CE freeze-and-shrink cycle"
```

```bash
git push origin claude/ce-3.40-refresh
```

If `git status` shows any change besides the receipt, stop and inspect it
before committing.

Watch the memory: on the Mac, check Activity Monitor during the refresh. If it
still fails, report the peak memory. A 2 GB graph is itself a scaling defect
that the effectiveness review should record.

### 3.3 Refresh the receipt for PR #69

```bash
git checkout claude/dazzling-ritchie-vguyl5 && git pull
```

```bash
plugins/traceweaver-core/skills/tw-graph/scripts/traceweaver-tw-graph refresh --root . --cycle-id review-plan-20261204
```

```bash
git add .traceweaver/tw-graph-freshness.json && git commit -m "chore: refresh tw-graph freshness receipt for review plan cycle"
```

```bash
git push origin claude/dazzling-ritchie-vguyl5
```

Each branch needs its own receipt, because each changes a different set of
files. After either PR merges, the other needs a fresh receipt again.

### 3.4 Optional local regression run

```bash
for s in offhost-runner-refusal requirement-quality-lint no-publication skill-execution-contract tw-skill-behavior structured-findings scoped-review; do scripts/traceweaver-smoke-$s >/dev/null 2>&1 && echo "pass $s" || echo "FAIL $s"; done
```

```bash
scripts/traceweaver-audit-ce-closure
```

Known local failures in the cloud sandbox, which are not caused by these PRs:

- `codex` CLI was missing. On the Mac it may be installed.
- Memory limits.
- `v060-real-product-depth` hard-codes a product path under `/Users/...`. It
  may pass on the owner's Mac.
- `ce-replacement-classifier` fails on a Ruby 3.3 YAML `Date` error.
- `traceweaver-audit-plugin-scope` hash drift. It was already failing on
  `main`, and it is not in CI.

### 3.5 Starting a local Claude Code session

Open the repo on the Mac, check out `claude/ce-3.40-refresh`, and start with:

> Read `docs/handover/2026-12-04-traceweaver-review-session-handover.md` and
> continue from section 4. First refresh the tw-graph receipts (section 3).

## 4. Open Work, In Order

1. **Make CI green.** Refresh the receipts on both branches (section 3).
2. **Owner decisions:**
   1. Answer the four questions in section 10 of the skill review: accept the
      candidate drops; keep or drop iOS/Xcode; add the hazard and failure lens;
      decide whether needs capture replaces or sits beside `tw-grill`.
   2. Requirement house style: one obligation per requirement, and either
      `shall` or `must`.
   3. Scope for GAP-TW-2026-12-04-009, multi-level and multidisciplinary
      traceability: which levels, which disciplines, and which pilot project.
3. **Review the candidates.** Run `tw-requirements-review` on REQ-TW-146 to
   148 from the change record, plus candidate requirements written from
   GAP-TW-2026-12-04-009. Then run `tw-authority-gate`.
4. **Promotion check of the scoring reference.** A person must confirm that the
   characteristic and rule tables are not a renamed copy of a source table. Use
   the `promotion_review` block in the change record; the reviewer is still
   `pending_human`.
5. **Document review.** Run `/ce-doc-review` on the skill selection review, the
   workflow memo and the gap record.
6. **Shrink work.** One change record and PR per step, as in section 9 of the
   skill review.
7. **Multi-level traceability work.** Only after step 3 approves requirements.
   Add requirement levels, an allocation table, per-level approvals,
   discipline-neutral evidence types, a final acceptance record, and lint set
   rules for orphans and uncovered parents. Pilot it on one mixed or
   non-software project.
8. **Release.** Bump to 0.6.1 only after the above: five manifests plus a
   CHANGELOG entry.

## 5. Constraints to Keep

- **Private reference corpus.** `Oxiom-Systems/priority-docs` is reference
  only.
  - Public files must use original TraceWeaver wording.
  - Never include source text, close paraphrase, page or source IDs, or a
    list of licensed sources.
  - Run the corpus's public-promotion checklist before committing anything
    derived from it.
  - Do not point agents directly at that repository.
- **No conformance claims.** Do not claim conformance with INCOSE, ISO or IEEE
  documents.
- **The freshness receipt must come from a real refresh.** Never hand-write
  `.traceweaver/tw-graph-freshness.json`.
- **Off-host model execution stays held.** Do not loosen the runner refusal.
- **Pinned files.**
  - `tw-requirements-review/SKILL.md` and other wrapper `SKILL.md` files are
    hash-pinned in `plugins/traceweaver-core/references/skill-execution-contracts.yml`.
  - Editing one means updating the registry and re-running
    `scripts/traceweaver-smoke-skill-execution-contract`.
  - `skills/tw-requirements-review/SKILL.md` still contains the phrase
    `0-5 quality score`, which `tw-skill-behavior` checks for.
- **Advisory mode.** `traceweaver_mode` stays `advisory`. Runtime, U9, release,
  enforcing and `tw-grill` authority claims stay held.

## 6. Where Things Are

| Item | Path |
|---|---|
| Owner decisions D1–D4 and candidate REQ-TW-146..148 | `.traceweaver/changes/CHG-TW-2026-12-04-001-ce-freeze-shrink-and-requirement-quality.yml` |
| Multi-level traceability gap | `.traceweaver/gaps/GAP-TW-2026-12-04-009-multi-level-multidiscipline-traceability.yml` |
| Skill selection review | `docs/plans/2026-12-04-skill-selection-review.md` |
| Workflow base memo | `docs/plans/2026-12-04-workflow-base-decision-memo.md` |
| CE 3.40.0 inventory | `docs/plans/2026-12-04-ce-3.40.0-selected-refresh-plan.md` |
| Effectiveness review plan | `docs/plans/2026-12-04-traceweaver-effectiveness-and-se-fidelity-review-plan.md` (branch of PR #69) |
| Scoring rubric | `plugins/traceweaver-core/skills/requirements-reviewer/references/requirement-quality-scoring.md` |
| Lint script | `plugins/traceweaver-core/skills/requirements-reviewer/scripts/requirement-quality-lint.py` |
| Lint usage | `python3 <lint> requirements.md [--id REQ-TW-001] [--format json] [--allow-term WORD] [--fail-on major]` |
| Runtime inventory (runner hashes) | `docs/validation/traceweaver-core-11-ce-runtime-inventory.md` |
| CI workflow | `.github/workflows/smoke-tests.yml`. The two new smokes run before the tw-graph step. |

## 7. Plans

The plans are on two branches. A local session needs both.

| Plan | Branch | PR | Path |
|---|---|---|---|
| Effectiveness and SE-fidelity review (main plan, challenged by Fable) | `claude/dazzling-ritchie-vguyl5` | [#69](https://github.com/Oxiom-Systems/traceweaver/pull/69) | `docs/plans/2026-12-04-traceweaver-effectiveness-and-se-fidelity-review-plan.md` |
| Workflow base decision memo (freeze and shrink CE) | `claude/ce-3.40-refresh` | [#70](https://github.com/Oxiom-Systems/traceweaver/pull/70) | `docs/plans/2026-12-04-workflow-base-decision-memo.md` |
| CE 3.40.0 inventory (evidence only; the refresh will not run) | `claude/ce-3.40-refresh` | [#70](https://github.com/Oxiom-Systems/traceweaver/pull/70) | `docs/plans/2026-12-04-ce-3.40.0-selected-refresh-plan.md` |
| Skill selection review | `claude/ce-3.40-refresh` | [#70](https://github.com/Oxiom-Systems/traceweaver/pull/70) | `docs/plans/2026-12-04-skill-selection-review.md` |

The main plan's W3 item 5 covers multi-level, multidisciplinary traceability
and links to `GAP-TW-2026-12-04-009`.

## 8. Local Session Log (2026-12-04)

- Section 3.2 and 3.3 were done on the owner's Mac. Both refreshes and checks
  returned `fresh`, and both receipts were pushed.
- Each refresh took about 3 minutes. The peak memory footprint was about
  19 GB (PR #70) and 17 GB (PR #69). This is the scaling defect that
  section 3.2 asks the effectiveness review to record.
- Any later commit on a branch makes its receipt stale. Refresh again after
  each doc change.
- Section 4, step 2 (owner decisions) is done. The answers are recorded as
  D5 to D9 in the change record `CHG-TW-2026-12-04-001`, and as
  `owner_scope_decisions` in `GAP-TW-2026-12-04-009`. The disciplines and the
  pilot project for the gap are still open.
- Next: section 4, step 3 (requirements review of REQ-TW-146 to 148 and the
  candidate requirements from the gap).
