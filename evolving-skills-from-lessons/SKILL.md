---
name: evolving-skills-from-lessons
description: >-
  Turn accumulated lessons into durable capability — upgrade an existing skill,
  create a new one, or codify a rule — instead of letting lessons rot in a file.
  This is the "forge" at the end of the learning loop. YOU decide when to run it:
  when the lessons ledger has grown, when the same lesson keeps recurring, when
  [[capturing-working-lessons]] keeps producing variants of one theme, or when
  the user asks to "improve / level up / evolve my skills", "learn from what
  we've done", or "make a skill for this". Always route the change through
  [[evidence-gated-changes]] (prove it's warranted before editing) and validate
  the new version before it goes live. Never apply an unproven change to a live
  skill, and never act on a single weak signal — wait for corroboration.
---

# Evolving Skills From Lessons

## Why this matters

A lesson sitting in a ledger changes nothing. The value is realized only when a
recurring lesson becomes a *capability* — a sharper skill, a new skill, or a
rule the agent follows every time. This skill closes the loop:
[[harvesting-learning-signals]] senses, [[capturing-working-lessons]] writes, and
this forge **acts**.

Acting is also where the danger lives. A system that edits its own skills can
fill itself with half-baked changes, overfit to a few recent sessions, or churn
endlessly. So the forge is deliberately conservative: it acts only on
corroborated lessons, proves the change first, validates it against the current
version, and keeps a human in the loop before anything goes live.

## Inputs

- The **lessons ledger** (`.lessons/ledger.jsonl`) — `open` entries are the
  candidate work; see [[harvesting-learning-signals]] for the schema.
- The **existing skills inventory** — what skills already exist and what they
  cover, so you upgrade rather than duplicate.

## The forge sequence

### 1. Cluster and threshold

Group `open` ledger entries by theme, then **act only on clusters that cross the
bar — and scale the bar to the cost and reversibility of the change you're
considering.** A change that is cheap to make and easy to undo needs less proof
than one that is expensive or hard to reverse:

| Intervention | Corroboration needed |
|---|---|
| Codify a cheap, reversible **rule** | 2 independent signals, **or** 1 explicit user convention |
| **Upgrade** an existing skill | ≥3 independent signals, **or** 1 high-severity signal |
| **Create** a new skill | ≥3 independent signals across *different* sessions, **and** a clear recurring task with no existing home |

The principle: a faint, first-time signal never justifies anything; an explicit,
low-risk convention can become a one-line rule without waiting for a third
occurrence; and the heaviest change — a new skill — demands the most evidence,
spread across sessions so it isn't an artifact of one busy day. This mirrors the
promote-on-durable-signal discipline in [[capturing-working-lessons]] — the
forge is the same judgment, scaled by what's at stake.

### 2. Choose the intervention

Match the cluster to the lightest intervention that fixes it (full decision
table in `references/evolution-playbook.md`):

| The cluster says… | Do this |
|---|---|
| An existing skill keeps falling short in the same way | **Upgrade** that skill |
| A whole class of task recurs with no skill covering it | **Create** a new skill |
| A simple always/never with no real procedure | **Codify a rule** via [[capturing-working-lessons]] — no new skill |
| Already covered, or still too weak | **Archive** the lesson; do nothing |

Prefer the smallest change. A new skill is the heaviest option — only when no
existing skill is the right home.

**When more clusters qualify than the per-cycle cap allows,** act on the
lightest high-value changes first (a rule, then a targeted upgrade) and give
new-skill creation **its own focused cycle** — building a skill from scratch
deserves full attention, not a leftover cap slot alongside an upgrade. Defer the
rest; they stay `open` and will still be there next pass. The goal is steady,
provable gains, not clearing the ledger in one sweep.

### 3. Gate the change through evidence-gated-changes

Before editing anything, run the change through [[evidence-gated-changes]]. Fill
its five lines: what failure recurs (cite the ledger entries as evidence), what
exactly you'll change, the expected improvement, and the fallback. If you can't
ground the change in concrete recurring evidence, it isn't ready — keep
investigating, don't edit.

### 4. Build on a copy and validate

Never edit a live skill in place. Work on a copy, then prove the new version is
actually better — don't ship on faith:

- **Delegate the validation to the skill-creator workflow.** It already has the
  test/benchmark/iterate machinery (run prompts with-skill vs. baseline, grade,
  compare). The forge orchestrates; it does **not** reinvent grading.
- **Require the new version to beat the current one** on the evals before
  promoting — independent evaluation, not your own say-so. Several independent
  judgments agreeing is the bar (the "triple-strike" idea: consensus, not a
  single opinion).
- **Keep the previous version** for rollback.

### 5. Human approval, then update status

Present the proposed change and its validation result to the user. **Get
approval before it goes live** — this is non-negotiable for any self-modifying
step. On approval, activate the change, then advance the ledger entries to
`actioned` (or `archived` if the cluster is fully resolved).

## Caps and anti-degeneracy

The guardrails that keep a self-improving loop from eating itself:

- **Cap changes per cycle** (e.g. at most 1–2 skill changes per run) so a noisy
  ledger can't trigger a cascade.
- **Detect saturation.** If a skill is already well-calibrated, leave it alone —
  re-tuning an optimal skill trades one property for another with no net gain.
  (Don't assume there's headroom; verify there is before editing.)
- **Never let the forge edit itself mid-run**, and never act on ledger entries
  that describe the loop's own machinery — those should never have been logged
  (see [[harvesting-learning-signals]]), and if they appear, archive them.
- **Bound iterations.** If a change can't be made to beat the baseline after a
  few attempts, stop and archive the lesson as "not yet actionable" rather than
  forcing a change through.

## Reuse, don't reinvent

The hard parts — testing a skill, grading outputs, comparing versions, tuning a
description — already exist in the skill-creator workflow. The forge's job is
**orchestration**: decide *what* to evolve and *whether the result is worthy*,
and hand the *how* to that machinery. Keep this skill about judgment, not
plumbing.

## Check before finishing

- Did the cluster genuinely cross the corroboration bar, or am I acting on noise?
- Is this the lightest intervention that fixes it?
- Did I prove the new version beats the current one with independent evaluation?
- Is the previous version recoverable?
- Did the user approve before it went live, and is the ledger updated?
