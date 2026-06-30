---
name: harvesting-learning-signals
description: >-
  Notice and triage learnable moments the instant they happen in a session, so
  the raw material for improvement is caught before it scrolls away. YOU decide
  when to run this — treat it as an always-watching sensor, not a command. Use
  it proactively whenever the user corrects you, the same problem recurs, a
  workaround finally works, the user states a preference about how they want
  things done, a task surfaces a non-obvious gotcha, or you hear cues like
  "actually…", "that's not right", "next time", "why did you…", or "we
  always/never…". Also do a quick scan for signals at the end of any non-trivial
  task. This is the front-end sensor that feeds [[capturing-working-lessons]]
  (which writes the durable lesson) and the lessons ledger (which feeds
  [[evolving-skills-from-lessons]]). When in doubt whether a moment is
  learnable, run it — under-noticing is the default failure, so lean toward
  harvesting.
---

# Harvesting Learning Signals

## Why this matters

Most learning is lost not because the lesson was hard to write, but because
**no one noticed the moment**. A correction, a workaround that finally clicked,
a "that's not how we do it" — these flash by in the middle of doing the actual
work and are gone by the next turn. This skill's whole job is to *notice and
triage* those moments. It does not write the final lesson (that's
[[capturing-working-lessons]]) and it does not change any skill (that's
[[evolving-skills-from-lessons]]). It is the sensor that keeps the improvement
loop fed.

Because you decide when to run it, the risk is under-triggering: staying heads-
down in the task and walking past a signal. So bias toward catching it. A
two-second triage that ends in "not worth keeping" is cheap; a missed lesson is
paid for again later.

## What counts as a signal

Six categories, in plain terms (full rubric and the strength scale are in
`references/signal-taxonomy.md`):

| Category | The tell |
|---|---|
| **Correction** | The user fixes or overrides what you did ("actually, use X") |
| **Repeat friction** | The same error/obstacle shows up a second time |
| **Positive pattern** | An approach worked noticeably better than the usual one |
| **Stated preference** | The user says how they want things done, generally |
| **Gotcha / discovery** | A non-obvious constraint or fix that wasn't documented |
| **Decision / convention** | A choice the team should keep applying |

## The triage decision

For each signal, make one of three calls — this is the core of the skill:

1. **Ignore** — one-off, trivial, or specific-to-this-moment with no future
   bearing. Most things are this. Don't harvest noise; it poisons the loop.
2. **Log to the ledger** — worth tracking but not yet strong enough to act on.
   A single weak-but-real signal goes here so it can *corroborate* later. When
   the same thing shows up three times, the ledger is what proves it's a pattern
   rather than a fluke.
3. **Capture now** — strong and clearly durable (an explicit user correction, a
   gotcha that already cost real time, a stated convention). Hand it straight to
   [[capturing-working-lessons]] to write the durable knowledge/rule/workflow,
   *and* drop a ledger line so the forge sees it too.

The bar matters: promoting every faint signal to a captured lesson is how the
system fills with noise. Mirror the discipline in [[capturing-working-lessons]]
— weak signals start as ledger entries, not rules.

## The lessons ledger

The ledger is the queue that connects this skill to
[[evolving-skills-from-lessons]]. Append one compact entry per harvested signal
— don't rewrite or reorganize it here; the forge consumes it later. Default
location: `.lessons/ledger.jsonl` at the project root (or wherever your team
already keeps captured lessons — keep it in one place so it stays findable).

One line per signal:

```json
{"ts":"2026-06-29","type":"gotcha","strength":"medium","signal":"deploy script reuses cached .env unless --no-cache is passed","source":"staging-deploy session","status":"open"}
```

`status` moves `open → captured → actioned → archived` as the lesson flows
through the loop. Schema and the strength scale live in
`references/signal-taxonomy.md`.

## Handoff

- **Strong signal** → invoke [[capturing-working-lessons]] now; it owns
  classification and placement. Then log a ledger line with `status:"captured"`.
- **Weak-but-real signal** → ledger only, `status:"open"`. It waits there to
  corroborate; [[evolving-skills-from-lessons]] decides if the cluster ever
  earns action.

## Anti-patterns (these break the loop)

- **Harvesting trivia.** A typo you fixed, a value that changes next week — skip.
- **Re-harvesting the same thing.** Check the ledger first; bump or annotate an
  existing entry instead of duplicating it. Duplicates fake a pattern that isn't
  there.
- **Harvesting the loop's own machinery.** Do NOT log "I captured a lesson" or
  "the forge edited a skill" as learning signals. Learning *about learning* is a
  degenerate loop — ignore the loop's internal actions entirely.
- **Storing sensitive raw content.** Record the *lesson*, not secrets, tokens,
  personal data, or full payloads. Abstract the signal; drop the sensitive
  specifics.

## Privacy

You are persisting observations about how the user works. Keep entries to the
transferable lesson and a short source label. If a signal can't be stated
without sensitive detail, generalize it or don't harvest it.

## Check before finishing

- Is this signal likely to affect future work, or just this moment?
- Right call — ignore, log, or capture now?
- If logging: did I check the ledger for an existing entry to corroborate
  instead of duplicating?
- Did I keep the entry free of sensitive specifics?
