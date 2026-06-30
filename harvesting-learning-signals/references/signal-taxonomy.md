# Signal taxonomy, strength scale, and ledger schema

Reference for [[harvesting-learning-signals]]. Read when you need to classify a
signal precisely or write a ledger entry.

## Signal categories

| Category | What it looks like | Typically routes to |
|---|---|---|
| **correction** | User overrides or fixes your action/output ("no, use the staging bucket") | Usually capture now — explicit corrections are strong |
| **friction** | An obstacle or error recurs; effort spent re-solving a solved problem | Log; capture once it recurs |
| **positive** | A technique worked clearly better than the default approach | Log; capture if it generalizes |
| **preference** | User states how they like work done, in general ("always run the linter before pushing") | Capture if durable; it's a convention |
| **gotcha** | A non-obvious constraint, footgun, or fix not written down anywhere | Capture if it cost real time; else log |
| **decision** | A choice the team should keep applying ("we standardized on pnpm") | Capture as a convention |

## Strength scale

Strength drives the triage call (ignore / log / capture now). Score on two axes
and take the higher-bar interpretation:

| Strength | Recurrence | Source confidence | Action |
|---|---|---|---|
| **low** | First time seen | Inferred by you, not stated | Ignore, or log if plausibly recurring |
| **medium** | Seen before, or clearly likely to recur | Strongly implied | Log; capture if it already cost real time |
| **high** | Recurred, or user stated it explicitly | Explicit user statement / measured fact | Capture now via [[capturing-working-lessons]] |

Two independent rules of thumb:
- **An explicit user statement is at least medium**, usually high — the user
  told you directly.
- **A single inferred, first-time observation is at most low** — log it so a
  second occurrence can promote it; don't mint a lesson from one faint signal.

## Ledger schema

Append-only, one JSON object per line (`.lessons/ledger.jsonl`):

| Field | Values | Notes |
|---|---|---|
| `ts` | `YYYY-MM-DD` | Date observed |
| `type` | one of the six categories | |
| `strength` | `low` / `medium` / `high` | From the scale above |
| `signal` | one sentence | The transferable lesson, stated generally — no secrets |
| `source` | short label | e.g. `"staging-deploy session"`; enough to trace, not the full transcript |
| `status` | `open` / `captured` / `actioned` / `archived` | Lifecycle below |
| `refs` | optional | Pointer to the captured lesson or skill it relates to |

### Status lifecycle

```
open       → harvested, awaiting corroboration or action
captured   → written as a durable lesson via capturing-working-lessons
actioned   → a skill/rule was changed for it via evolving-skills-from-lessons
archived   → resolved or superseded; kept for history, ignored going forward
```

The harvester sets `open` or `captured`. [[evolving-skills-from-lessons]] is the
only thing that advances entries to `actioned` / `archived`.

## Corroboration

Before logging, scan the ledger for a matching `open` entry. If found, raise its
`strength` and/or note the recurrence rather than adding a duplicate.

**The recurrence is itself a promotion trigger.** When a `friction` or `gotcha`
signal you'd otherwise just log shows up for a *second* genuine time, that is the
moment it has proven it recurs — bump it (`low → medium`, or `→ high` if it has
now cost real time) and hand it to [[capturing-working-lessons]] now, instead of
silently waiting for a third. Don't confuse this with duplicates: a real second
occurrence is in a new session/context; the same moment logged twice is not.

Three genuine, *independent* `open` entries on the same theme is the canonical
trigger for the forge to consider a skill change — duplicate lines would fake
that signal, so keep the ledger honest.
