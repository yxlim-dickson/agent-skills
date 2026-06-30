# Evolution playbook

Reference for [[evolving-skills-from-lessons]]. Read when deciding what
intervention a lesson cluster warrants and how to validate it safely.

## Intervention decision table

| Signal of the cluster | Intervention | Why |
|---|---|---|
| Same skill produces the same shortfall repeatedly (3+ signals) | **Upgrade the skill** — tighten instructions, add a case, fix a gap | Cheapest durable fix; the home already exists |
| A recurring task type has no skill, and it's substantial/multi-step | **Create a new skill** (delegate to skill-creator) | Worth the heaviest option only when nothing covers it |
| A flat "always/never" with no procedure behind it | **Codify a rule** via [[capturing-working-lessons]] | A rule is lighter than a skill and gets followed every time |
| Lesson is about a one-off, or already covered by an existing skill/rule | **Archive** — no change | Avoid bloat and duplication |
| Cluster is real but still thin (1–2 weak signals) | **Leave `open`** | Let it corroborate before spending effort |

**Prefer the lightest intervention.** Order of preference: rule < skill upgrade
< new skill. A new skill is the most expensive thing to maintain; reach for it
last.

## The corroboration bar (scaled by intervention cost)

The bar rises with how expensive and irreversible the change is:

| Intervention | Act when the theme has… |
|---|---|
| Cheap, reversible **rule** | 2 independent signals, or 1 explicit user convention |
| Skill **upgrade** | ≥3 independent signals, or 1 high-severity signal |
| **New** skill | ≥3 independent signals across different sessions + no existing home |

Two reasons the scale matters:
- A clear, low-risk convention ("use pnpm, not npm") is nearly free to codify as
  a rule and trivial to revert — making it wait for a third sighting is
  needless rigidity.
- A new skill is costly to build and maintain, so it earns the strictest
  evidence, drawn from *different* sessions so it isn't an artifact of one day.

**Independent** means genuinely separate occurrences — not duplicate ledger
lines for the same moment, and not several signals from a single task or day
(recency is not durability). Keeping the ledger honest is what makes any bar
meaningful.

## Validation gate (step 4 detail)

1. **Snapshot** the current skill (copy it) — this is your rollback.
2. **Edit the copy**, not the live skill.
3. **Run the skill-creator test loop**: realistic prompts, the improved copy vs.
   the current version as baseline, graded by independent evaluators.
4. **Decide by consensus, not by a single read.** Multiple independent
   judgments should agree the new version is better before you promote. A lone
   "looks better to me" is not enough.
5. **Promote only on a proven win.** If the new version doesn't clearly beat the
   current one, discard the copy and keep the original. A change that merely
   trades one strength for another (no net gain) is *saturation* — don't ship it.
6. **Keep the snapshot** after promotion so the change is reversible.

## Rollback

If a promoted change later proves harmful, restore the snapshot. Because every
change is gated on beating the baseline and the prior version is always kept,
rollback is always one step, never a reconstruction.

## Degeneracy guards

- **Self-editing:** the forge must not modify its own SKILL.md during a run.
- **Loop-machinery lessons:** ledger entries about capturing/forging itself are
  invalid signals — archive them, never act on them.
- **Per-cycle cap:** at most 1–2 skill changes per run; a flood of ledger
  entries must not cascade into a flood of edits.
- **Iteration bound:** if a change can't be made to beat baseline in a few
  attempts, stop and archive the lesson as "not yet actionable."
- **Overfit check:** be wary of clusters drawn from a single day or a single
  task — recency is not durability. Prefer signals spread across sessions.
