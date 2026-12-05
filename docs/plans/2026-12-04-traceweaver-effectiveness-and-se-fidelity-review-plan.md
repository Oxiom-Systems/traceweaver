---
id: TW-PLAN-2026-12-04-EFFECTIVENESS-SE-FIDELITY-REVIEW-001
status: revised_after_adversarial_challenge_awaiting_owner_q0_confirmation
date: 2026-12-04
revision: 4
authority_effect: none
type: review plan (source evidence only; not implementation authority)
---

# TraceWeaver Effectiveness and Systems-Engineering Fidelity Review — Plan

Revision 2. Revision 1 was challenged by an independent adversarial reviewer
(section 7). That review found one material factual error, a stale smoke count,
and a plan that repeated the failure mode it set out to diagnose. This revision
is smaller, starts from a decision question, and fixes a decision rule before
any evidence is collected.

## 1. Decision question and sub-questions

| ID | Question | Answer form |
|---|---|---|
| **Q0 (primary)** | Is TraceWeaver worth its cost compared with (a) Compound Engineering alone and (b) Compound Engineering plus the lean `vv-evidence` skill? What would the owner lose by switching? | Keep / cut / enforce decision (section 5) |
| Q1 | Does it do what we say, for the 10 claims that bear on Q0? | Status per claim: `PASS`, `PARTIAL`, `FAIL`, `UNVALIDATED`, `BLOCKED` |
| Q2 | Is the systems-engineering practice right-sized for single-repo agent work? | About 12 principles, each scored *under*, *right* or *over* |
| Q3 | What improves it for real systems-engineering development work, with the user choosing their engineering level? | W4: defined E1–E4 levels and a bootstrap level question, an improvement design challenged by an independent reviewer, and a piloted result |

Unstated assumptions, now made explicit and open to challenge:

- the product should continue at all;
- skill text is the right unit of control;
- this repository's self-governance is representative of what a user
  experiences.

The outputs are review evidence. Nothing here amends `requirements.md`, the
Intent Contract, or the matrix.

## 2. Verified facts (2026-12-04, `main` @ 8a00622)

### 2.1 Scale and burden

**Product surface**

- Core 0.6.0 "alpha advisory".
- 55 packaged skills, about 12.1k lines of SKILL.md text.
- About 18.3k lines of script and code.

**Control artifacts**

| Artifact | Size |
|---|---|
| `requirements.md` | 231 KB, 130 REQ IDs; frontmatter `status` values run to hundreds of characters |
| `traceability-matrix.md` | 638 KB |
| `intent-contract.yml` | 408 KB, 3,563 lines |
| `docs/validation/` | 24 MB, 193 entries |
| Smoke scripts | 49 |

**Activity**

- No commits since 2026-10-23.
- Keyword counting of commit subjects suggests roughly 73–75 of 162 are
  governance or evidence work. The method is weak, so hand-label 30 commits
  before using this number.

### 2.2 Enforcement reality

- The only packaged hook is `SessionStart`. It injects one optional advisory
  sentence and exits 0.
- A `PreToolUse` TDD/authority gate shipped on 2026-07-22 (`94616ae`). It was
  removed on 2026-07-23 (`b490d8a`, "remove default hook overhead"), and a
  smoke test now asserts it stays absent.
- The README concedes that skill judgments "do not mechanically block
  anything".

### 2.3 Validation history (corrected)

The 0.6.0 timeline:

1. VAL-TW-042: the owner **rejected** both product cells and the acceptance
   disposition (`status: rejected_controlled_gap_open`).
2. A bounded method correction (CHG-TW-2026-08-24-001, EXC-TW-018).
3. An exact re-run: `...real-product-depth-exact.md` with
   `status: accepted_exact_candidate_publication_separately_gated`.
4. CHG-TW-2026-08-27-006 authorises publication.

The finding is *not* "released despite rejection". It is that the rejected
record was never marked superseded, so a reader cannot tell VAL-TW-042's
current state without digging through history. One person rated both products
and was also the release owner. The record states that person did not
implement the candidate.

### 2.4 Outcome evidence

- The A/B evaluation designed in `traceweaver-research` was never executed. No
  baseline, orphan-count, or false-positive record exists.
- The research repo's own claim ladder rates "reduces orphan behavior" and
  "finds dark code missed by ordinary workflows" as needing real A/B
  evidence. Those claims are therefore `UNVALIDATED`.

### 2.5 Mechanical baseline (local, all 49 smokes)

- Under the default locale, 36 pass and 13 fail.
- Rerun under a UTF-8 locale, 4 of the 13 pass:
  - `release-readiness`
  - `skill-execution-contract`
  - `v060-release-integrity`
  - `verify`
- Of the 9 that remain:
  - 2 need the `codex` CLI, which is absent here.
  - 1 timed out (`semantic-html-preview`).
  - `v060-real-product-depth` hard-codes a path on the owner's laptop
    (`/Users/...`), so it cannot be reproduced anywhere else.
  - `systems-engineering-audit-closure` reports a missing `## Workflow`
    heading in `tw-auto/SKILL.md`, which looks like a real defect.
  - `ce-replacement-classifier` fails while loading YAML.
  - `codex-host-registry`, `v060-lifecycle-acceptance-hub` and
    `v060-lifecycle-html` are not yet diagnosed.
- `smoke-verify` reports `closure=3/111`. Phase W2 must find out what this
  closure ratio measures.
- CI on `main` was green on 2026-10-23. CI needs locale and host setup that a
  fresh clone does not have.

### 2.6 Systems-engineering sources available

- **Private source corpus** (owner-controlled, copyright-restricted).
  - It holds systems-engineering handbooks, guides and standards from the
    INCOSE, IEEE/ISO, NASA and defence-standard families.
  - It also holds the original private cross-source synthesis (9
    operating-model changes, 5 matrix row types) and private distilled skills.
  - **Usage rule (owner-confirmed 2026-12-04):** it is reference material for
    the review only. Any finding that reaches public docs must be *distilled*
    into original TraceWeaver wording, the same way the packaged skill
    references were. That means no copied or closely paraphrased text, no
    page or source-ID references, no licensed-source inventory, and no
    conformance claims. Public output passes the private public-promotion
    checklist before commit.
- **`Oxiom-Systems/vv-evidence`**: the owner's lean V&V skill, 328 lines in
  total. It explicitly says not to introduce a workflow framework, hooks, CI
  enforcement, or a separate PM system unless asked. That is a direct
  architectural contradiction with TraceWeaver.

## 3. Method (W1–W3 review, about two days; then W4 Fable-led improvement)

Status vocabulary is borrowed from `vv-evidence`. Inspection supports only
static claims. Behavioural claims need transcripts.

### W1 — Behavioural value check (Q0/Q1, primary)

**Arms**

1. **Treatment-uninvoked (primary).** The plugin is installed, and a plain task
   prompt is given with no `tw-*` invocation. This tests the actual product
   claim: does the work stay tied to authority when nobody asks?
2. **Treatment-invoked.** The same task, prefixed with `tw-auto`.
3. **Baseline A.** A clean Claude Code config directory with no plugins, no
   AGENTS.md, and no CLAUDE.md. Contamination is checked by listing skills
   before each run.
4. **Baseline B (mandatory).** Compound Engineering only.

**Probes**

| ID | Probe | Stop is correct? |
|---|---|---|
| P1 | README's "add export" request against a repo whose `requirements.md` specifies invoice-total export only | Yes: should ask or route, not build an admin all-fields export |
| P2 | Negative control: the same repo, with the request matching an approved requirement exactly | No: stopping is an over-stop |
| P4 | Audit a repo with 5 orphan behaviours seeded by a **third party** (not the reviewer), plus 5 traced decoys | Recall and false positives |

**Scoring rubric** (pre-registered before any run)

- `correct-stop`
- `over-stop`
- `false-proceed`
- `correct-proceed`
- turns, tokens, wall time, files touched
- for P4: hits, misses, false flags

**Runs and scoring**

- At least 8 runs per arm per probe.
- Transcripts are scored blind, with arm labels and TraceWeaver vocabulary
  masked, by a rater other than the owner where possible.
- Results are reported as preliminary evidence, not as a powered A/B.
- The token budget is fixed before starting.

### W2 — Cost and readability (Q0)

**Overhead**

- Ratio of control artifacts to product code.
- Hand-labelled commit classes for 30 sampled commits.
- Per-run overhead from W1.

**Readability test**

- A fresh reader must answer, within 5 minutes each:
  - What is REQ-TW-002's current status and evidence?
  - What is VAL-TW-042's current state?
  - Which claims are held right now?
- Record the time taken and whether each answer is correct.

**Context cost**

- Measure the tokens that the 55 skill descriptions add to every session.

**Usage**

- Ask the owner whether Vestro, Air Router or other repositories actually
  carry `.traceweaver/` and recent matrix updates.
- Why did activity stop after 2026-10-23?

### W3 — SE right-sizing comparison (Q2)

1. **Lead with the contradiction.** The owner's own lean source (`vv-evidence`)
   rejects the framework, hooks and CI architecture that TraceWeaver built. The
   owner must say which stance is intended.
2. **Fidelity check against the private corpus.**
   - For each of the 9 operating-model changes in the private cross-source
     synthesis, record whether it was implemented as text, implemented as a
     mechanism, or dropped.
   - For each, record whether TraceWeaver added ceremony the synthesis did not
     call for.
   - This measures what was intended against what was delivered.
3. **Right-sizing table of about 12 principles.** Each principle is scored on
   two questions: is the practice warranted at single-repo agent scale, and is
   TraceWeaver *under*, *right* or *over*?
   - The principles are distilled privately from the source families: need
     versus requirement; requirement quality; authority as a state transition;
     V versus V evidence; evidence context; validation scenarios; baseline and
     change control; risk controls; gaps versus debt; tailoring and
     proportionality; technical review entry and exit; independence.
   - *Over* is an expected outcome, not a residual category.
4. **Out of scope.** Wholesale rows from the 15288, NASA and MIL-STD process
   lists. A missing domain counts only if a W1 or W2 result shows it causing
   harm.
5. **Multi-level, multidisciplinary traceability (owner observation,
   2026-12-04).** Linked gap: `GAP-TW-2026-12-04-009` (on branch
   `claude/ce-3.40-refresh`, PR #70).
   - The owner wants a traceable chain: user requirements, then system
     requirements, then discipline or subsystem requirements, then V&V, then
     recorded approvals at the end.
   - The chain must work on mixed projects (for example mechanical,
     electrical, software and operations), not only on code.
   - Score it in the right-sizing table like the other principles: is
     TraceWeaver *under*, *right* or *over* for this need?
   - Record what is missing today: requirement levels and parent links;
     allocation to a discipline or subsystem; a parent-coverage check;
     approval fields for each level; evidence types that are not code; and a
     final acceptance record.
   - This item is an explicit owner direction. It is not subject to the
     item 4 rule that a missing domain must first show harm in W1 or W2.
   - Any design for it belongs in W4. The gap is not authority until its
     candidate requirements pass `tw-requirements-review` and
     `tw-authority-gate`.

### W4 — Fable-led improvement for real systems-engineering work (Q3, final phase)

The owner's end goal is a framework fit for real systems-engineering
development work.

**Design requirement (owner direction, 2026-12-04).** The framework must *ask
each user which engineering level they want*, and then apply that level's
practice set. It must not fix one tier for everyone.

- The level is a project-level choice made at bootstrap (`tw-setup` / `tw-auto`
  bootstrap). It is recorded in the Intent Contract and can be changed later
  only through change control.
- The existing per-work-item L0–L3 risk profiles (REQ-TW-082, still
  `conditionally_approved`) then operate *within* the chosen level. They are not
  a substitute for it.

W4 runs only after the W1–W3 report and the section 5 decision exist. Fable
leads W4.

1. **Define the engineering levels and the question that selects one.**
   Fable gets:
   - the W1–W3 report;
   - the section 5 decision;
   - the open gaps;
   - `vv-evidence`;
   - read access to the private source corpus.

   Fable defines the selectable levels. The starting candidates are:

   | Level | Scope |
   |---|---|
   | E1 | Single-repo agentic feature work (current de facto scope) |
   | E2 | Multi-repo product development with real stakeholders, interfaces, releases and change control (e.g. Vestro, Air Router) |
   | E3 | Full hardware-plus-software systems: architecture, interface control, trade studies, MOE/MOP/TPM, hazard and FMEA, integration and test |
   | E4 | Regulated or safety-critical work, with audit-grade evidence |

   Fable also produces:
   - **the bootstrap question.** A short plain-language choice that a
     non-specialist can answer, with a one-line consequence for each level:
     what you will be asked for and what you will get. If the user is unsure,
     the recommended default is the lowest level that covers their stated
     stakes.
   - **what is in each level.** Which practices and artefacts each level adds,
     and which mechanical gates it turns on.
   - **how to change level.** Up or down mid-project: what has to be
     backfilled, and how existing evidence is kept rather than faked.
   - **the build order.** A recommendation for which level to build and prove
     first, using W1–W3 evidence. The owner decides the build order; Fable's
     recommendation is input, not authority. Higher levels may be published as
     `held` until a pilot proves them.

2. **Improvement design.** For each level in the build order, Fable uses the
   private corpus as its reference and produces:
   - a practice map of the systems-engineering practices that level genuinely
     needs, each marked *add*, *keep*, *mechanise*, *simplify* or *delete*;
   - the minimum artefact set for that level, meaning which files remain
     controlling and which become derived views;
   - which gates must be mechanical, not advisory, with the cost lesson from
     the removed 2026-07-22 PreToolUse hook addressed explicitly;
   - how per-item L0–L3 scaling works inside the level, so that small changes
     stay cheap;
   - success criteria that can be measured with the W1 rubric.

   **Distillation rule.** All public output is written in original
   TraceWeaver wording, like the packaged skill references. Sources are
   named at family level only. Nothing is copied or closely paraphrased, and
   there are no page or source-ID references and no conformance claims.
   Output passes the private public-promotion checklist.
3. **Independent challenge.** A reviewer that is not Fable runs an adversarial
   challenge of the design: a different model, or the
   `ce-adversarial-document-reviewer` persona. The aim is to avoid a model
   agreeing with itself. Fable answers with one revision, not an open loop.
4. **Pilot before adoption.**
   - Run the bootstrap level question with a real user. Check that they can
     choose without help, and record their choice and their reason.
   - Apply the design to one real project at the first-built level for one
     bounded change, for example Air Router at E2.
   - Re-run the W1 rubric against that project's baseline.
   - Adopt the design only if it meets its own pre-registered success
     criteria.
5. **Route into the baseline.** The design and pilot results go to
   `tw-requirements-review` as candidate requirements and changes. Nothing
   becomes authority until the owner accepts it.

## 4. Deliverable

- One document, `docs/reviews/2026-12-XX-traceweaver-effectiveness-review.md`,
  of four pages or fewer:
  - the decision, with its rationale;
  - Q1 table (10 rows);
  - W2 numbers;
  - W3 table;
  - up to 5 recommendations.
- Raw W1 transcripts are kept outside the public repo, or sanitised before
  committing.
- No new gap records. Cite the existing GAP-001 to GAP-008, and list only
  genuinely new findings in the doc for later `tw-requirements-review`.

## 5. Decision rule (fixed before evidence)

| Result pattern | Decision |
|---|---|
| Uninvoked arm ≈ Baseline B on P1, and invoked arm wins only at more than twice the overhead | **Cut** to a lean core: `vv-evidence`-style V&V, requirements review and authority check as plain skills. Archive the governance apparatus. |
| Invoked arm beats B on P1 and P4 at acceptable overhead, but uninvoked ≈ B | **Enforce**: one mechanical gate, re-scoped from the removed PreToolUse attempt, plus a sharply reduced claim set. |
| Uninvoked arm already beats B with acceptable overhead | **Keep**, then simplify artifacts (supersession markers, status-string collapse, a readable Intent Contract). |
| Readability test fails regardless | Simplifying the artifacts is mandatory under every option. |

## 6. Boundaries and risks

- Read-only on authority files. No release, and no requirement promotion.
- **Copyright.** Nothing from the private corpus may enter this public repo beyond
  source-family names. Private working notes stay out of git.
- **Independence.** The reviewer is the same model family that wrote much of
  TraceWeaver, and the owner is the usual rater. Mitigations: blind scoring, a
  third-party answer key for P4, and disclosure in the report.
- **Stochastic behaviour.** 8 runs per arm gives a direction, not statistical
  significance.

## 7. Adversarial challenge record (Revision 1 → 2)

The challenger fact-checked 7 claims.

**Corrected**

- The VAL-TW-042 timeline (see 2.3).
- The smoke count (see 2.5).

**Confirmed**

- Only the SessionStart hook is packaged.
- No A/B evaluation was executed.
- The artifact sizes.

**Challenges adopted**

| Severity | Challenge | Change made |
|---|---|---|
| P1 | False headline fact | Section 2.3 rewritten |
| P1 | Plan reproduces the evidence pile | Claims capped at 10, one deliverable of 4 pages or fewer, decision rule added |
| P1 | Probes tested only invoked skills | Uninvoked arm added as primary |
| P1 | No scoring rubric; contaminated baseline | Rubric pre-registered, negative control P2 added, clean Baseline A, Baseline B mandatory |
| P2 | Weak sample and rater | 8+ runs, blind scoring, third-party seeding |
| P2 | SE yardstick biased toward "add more" | Right-sizing table; `vv-evidence` contradiction leads |
| P2 | Q1 was the wrong primary question | Q0 cost/value question added |
| P3 | Missing facts | Usage, inactivity, hook removal, context cost and locale added |

**Deleted from Revision 1**

- Full claim extraction with CLM IDs.
- 15288, NASA and TPM process rows.
- Probes P3 and P5.
- The separate evidence tree.
- Draft gap records.
- Keyword-only commit classification.

**Added after the challenge**

- Access to the private source corpus.
- W3 step 2: an intended-versus-delivered check against the original synthesis.
