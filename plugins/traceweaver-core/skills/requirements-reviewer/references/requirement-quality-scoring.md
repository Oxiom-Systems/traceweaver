# Requirement Quality Scoring

This reference defines how a requirements review scores quality. It is original
TraceWeaver guidance, distilled from established systems-engineering practice
for writing needs and requirements. It claims no conformance with any external
standard or guide.

The score is a review aid. It informs the approval decision; it never grants or
denies approval by itself. A requirement with a perfect mechanical profile can
still be wrong, unnecessary, or infeasible, and only a reviewer can judge that.

## Two Levels

Score two things separately:

1. **Each requirement** against the individual characteristics `RQC-I1` to
   `RQC-I10`.
2. **The requirement set** (one document, section, or baseline) against the set
   characteristics `RQC-S1` to `RQC-S6`.

A good set can hold weak requirements, and a set of individually good
requirements can still conflict or leave a need uncovered. Report both levels.

## Score Scale

Each characteristic gets one value:

| Value | Meaning |
|---|---|
| `2` | Meets the characteristic. No finding. |
| `1` | Partly meets it. Revise before approval, or record why the weakness is accepted. |
| `0` | Fails it. The requirement must not become approved authority as written. |
| `-` | Not assessed. A reviewer must judge it (see "Basis"). |

Never present an unassessed characteristic as passing. The mechanical profile
counts only the characteristics that were mechanically assessed.

## Basis: Mechanical Versus Judgment

Every finding states its basis:

- `mechanical`: a deterministic text or field check found it. The same input
  always gives the same result. Run `scripts/requirement-quality-lint.py` to
  produce these findings.
- `judgment`: a reviewer decided it from context the text alone cannot show,
  such as the stakeholder need, physics, cost, schedule, or peer requirements.

A mechanical hit is evidence of a likely defect, not proof. A reviewer may
dismiss a mechanical hit, but must say why (for example, "`all` here means the
closed list in REQ-X-012"). A reviewer may never raise a characteristic to `2`
only because no mechanical rule fired.

## Individual Characteristics

| ID | Characteristic | Question the reviewer answers | Basis |
|---|---|---|---|
| `RQC-I1` | Needed | Would removing it leave a stakeholder need, source obligation, or approved decision unmet? | judgment, helped by `RQL-21` |
| `RQC-I2` | Right level | Does it state what the obligated entity must achieve, at that entity's level, without fixing an unapproved design? | judgment, helped by `RQL-09` |
| `RQC-I3` | One reading | Would two competent readers understand the same obligation, actor, and condition? | mechanical and judgment |
| `RQC-I4` | Self-sufficient | Can it be understood and implemented without guessing missing conditions, values, or closing a list? | mechanical and judgment |
| `RQC-I5` | One obligation | Does it state exactly one obligation that can pass or fail on its own? | mechanical and judgment |
| `RQC-I6` | Achievable | Can it be met within known technical, cost, schedule, and policy constraints? | judgment, helped by `RQL-10` |
| `RQC-I7` | Provable | Is there an objective way to show it was met, with a stated method and pass condition? | mechanical and judgment |
| `RQC-I8` | Accurate | Does it faithfully express the need or source it traces to, without adding or dropping scope? | judgment |
| `RQC-I9` | House style | Does it follow the project's agreed statement pattern, binding vocabulary, and terms? | mechanical |
| `RQC-I10` | Anchored | Does it carry its parent intent, source, verification method, and validation question? | mechanical |

## Set Characteristics

| ID | Characteristic | Question the reviewer answers | Basis |
|---|---|---|---|
| `RQC-S1` | Covers the need | Taken together, do the requirements cover every stakeholder need in scope, with nothing left implicit? | judgment |
| `RQC-S2` | Free of conflict | Are there no duplicates, contradictions, or overlapping obligations with different values? | mechanical and judgment |
| `RQC-S3` | Achievable together | Can all requirements be met at once within the same constraints? | judgment |
| `RQC-S4` | Readable as a whole | Is the set grouped, consistently worded, and navigable by its intended readers? | mechanical and judgment |
| `RQC-S5` | Validatable as a whole | Does every requirement carry a validation question, so the set can be checked against stakeholder intent? | mechanical |
| `RQC-S6` | Faithful to intent | Does the set as a whole express what stakeholders actually want, not what was easy to write? | judgment |

## Mechanical Rules

Each rule has a TraceWeaver ID, the characteristics it affects, and a default
severity. Severity caps the affected characteristic: `block` caps it at `0`;
`major` and `minor` cap it at `1`; `note` is reported but does not cap.

Text inside backticks, link targets, and file paths is ignored by the text
rules, because code identifiers are not prose.

### Statement Rules

| ID | Rule | Affects | Severity |
|---|---|---|---|
| `RQL-01` | The statement has no binding term (`shall`, `must`, `is required to`, or a `may not` / `no ... may` prohibition). | I9 | major |
| `RQL-02` | The statement uses a non-binding modal (`should`, `could`, `might`, an unqualified `may`, `optionally`). | I3, I9 | major |
| `RQL-03` | The statement uses a vague quality word (for example `fast`, `robust`, `adequate`, `appropriate`, `user-friendly`) with no measurable criterion. | I3, I7 | major |
| `RQL-04` | The statement contains an escape clause (for example `where possible`, `as needed`, `if practical`, `as applicable`, `normally`). | I3, I7 | major |
| `RQL-05` | The statement leaves a list open (`etc.`, `such as`, `for example`, `including but not limited to`, `and so on`). | I3, I4 | major |
| `RQL-06` | The statement joins words with a slash, which hides whether it means and, or, or both. | I3 | minor |
| `RQL-07` | The statement has more than one sentence. | I5 | minor |
| `RQL-08` | The statement contains more than one binding term, which usually means more than one obligation. | I5 | major |
| `RQL-09` | The statement embeds its own justification (`so that`, `in order to`, `to ensure`, `because`). Rationale belongs in its own field. | I2, I5 | minor |
| `RQL-10` | The statement uses an absolute (`always`, `never`, `100%`, `completely`, `zero`) that may be unachievable or unprovable. | I6, I7 | minor |
| `RQL-11` | The statement uses `all` or `any` where `each` would make the quantifier exact. | I3 | note |
| `RQL-12` | The statement uses a pronoun (`it`, `they`, `them`, `its`, `their`) or opens with `this`/`these`, whose referent the reader must guess. | I3 | minor |
| `RQL-13` | The statement contains a parenthetical aside. Either the content is part of the obligation or it belongs elsewhere. | I3 | note |
| `RQL-14` | The statement uses a passive construction with no named actor. | I9 | note |
| `RQL-15` | The statement pads the verb (`be able to`, `be capable of`, `have the ability to`). State the behavior directly. | I9 | minor |
| `RQL-16` | The statement uses a Latin abbreviation (`e.g.`, `i.e.`, `vs.`, `cf.`). | I3 | minor |
| `RQL-17` | The statement is longer than 60 words. | I5 | minor |
| `RQL-18` | The statement is a prohibition. Check that the verification method can show absence, not only presence. | I7 | note |
| `RQL-24` | The statement uses vague timing (`soon`, `promptly`, `immediately`, `periodically`, `in a timely manner`). | I3, I7 | major |

### Field Rules

These apply when the source table has the column. A missing column is reported
once per table as a note, not once per row.

| ID | Rule | Affects | Severity |
|---|---|---|---|
| `RQL-19` | The verification method is empty. | I7, I10 | block |
| `RQL-20` | The validation question is empty. | I10 | major |
| `RQL-21` | The parent intent or need is empty. | I1, I10 | block |
| `RQL-22` | The source is empty. | I10 | minor |
| `RQL-23` | The status is empty. | I10 | minor |

### Set Rules

| ID | Rule | Affects | Severity |
|---|---|---|---|
| `RQS-01` | Two rows share a requirement ID. | S2 | block |
| `RQS-02` | Two statements are near-duplicates (normalized word overlap of 85% or more). | S2 | major |
| `RQS-03` | The set mixes binding vocabularies (both `shall` and `must`). | S4 | note |
| `RQS-04` | Some requirements lack a validation question. `2` when none lack one, `1` when 90% or more have one, `0` otherwise. | S5 | computed |

## Gating Characteristics

These characteristics gate approval readiness. If any of them scores `0`, the
reviewer must not recommend `Can approve`, whatever the other scores say:

- `RQC-I3` One reading
- `RQC-I5` One obligation
- `RQC-I7` Provable
- `RQC-I8` Accurate
- `RQC-I10` Anchored

A `0` on any other characteristic must still be explained in a finding.

## Reporting

For each requirement, report:

- the characteristic profile, for example
  `I1:- I2:- I3:1 I4:2 I5:2 I6:- I7:1 I8:- I9:2 I10:2`;
- each finding with its rule ID or `judgment`, its basis, the failing
  characteristic, and the evidence text;
- the reviewer's decision (`Can approve`, `Revise`, `Block`, `Human decision`,
  or `Reclassify`) and why, citing the characteristics that drove it.

For the set, report the set profile and the mechanical counts: requirements
scanned, requirements with at least one `block` or `major` finding, and the
most frequent rules.

Report the mechanical profile as a count (for example "7 of 8 mechanically
assessed characteristics at `2`"), not as a percentage that hides the
unassessed ones.

## Using The Score Well

- Fix `block` and `major` findings before spending time on `minor` and `note`.
- A rule that fires on most of a baseline is a house-style question for the
  owner, not hundreds of separate defects. Raise it once as a set finding.
- Do not rewrite a requirement only to silence a rule. Rewrite it when the
  rewrite makes the obligation clearer or easier to prove.
- Re-run the lint after each rewrite and record the before and after profiles
  as review evidence.
