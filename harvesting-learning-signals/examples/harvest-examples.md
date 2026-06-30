# Worked examples: interaction → harvested signal

Examples for [[harvesting-learning-signals]]. Each shows the moment, the triage
call, and the resulting ledger line (and handoff, if any).

---

## Example 1 — Explicit correction → capture now

**Moment:** You opened a PR against `main`. User: "we never push straight to
main, always branch off `develop` first."

**Triage:** `correction`, `high` (explicit + a stated convention). Capture now.

**Action:** Invoke [[capturing-working-lessons]] → it writes a short rule. Then:

```json
{"ts":"2026-06-29","type":"decision","strength":"high","signal":"branch off develop, never push directly to main","source":"PR review","status":"captured"}
```

---

## Example 2 — First-time inferred friction → log only

**Moment:** A test run failed because the local DB wasn't seeded. You fixed it
and moved on. The user didn't comment.

**Triage:** `friction`, `low` (first time, you inferred it). Don't capture — log
so a second occurrence can promote it.

**Action:** Ledger only.

```json
{"ts":"2026-06-29","type":"friction","strength":"low","signal":"integration tests fail unless the local DB is seeded first","source":"test run","status":"open"}
```

If this recurs next week, raise it to `medium` and consider capturing — that's
the corroboration the loop is built on.

---

## Example 3 — Positive pattern, proactively noticed at task end → log

**Moment:** Task done. Nothing went wrong, but you notice that reproducing the
bug *before* touching code made the fix fast and clean.

**Triage:** `positive`, `medium` (clearly generalizes, but one data point).
Proactive end-of-task scan caught it. Log; let the forge decide if a "reproduce
first" habit is worth codifying once it recurs.

**Action:** Ledger only.

```json
{"ts":"2026-06-29","type":"positive","strength":"medium","signal":"reproduce a bug before editing — makes the fix faster and lower-risk","source":"auth bug fix","status":"open"}
```

---

## Example 4 — A moment that should NOT be harvested

**Moment:** You just logged a lesson via [[capturing-working-lessons]], and you
notice "writing the lesson down felt useful."

**Triage:** Ignore. This is the loop observing its own machinery — a degenerate
signal. Never log the act of capturing or forging as a learning signal.

**Action:** None.
