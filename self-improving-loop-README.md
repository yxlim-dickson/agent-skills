# Self-improving skill loop — design notes

Four skills that form a closed learning loop. This file is documentation for the
maintainer — it is **not** a skill, so it stays out of the skills' context
budget.

## The loop

```
harvesting-learning-signals   (SENSE)  notice + triage a learnable moment → ledger
        │
        ▼
capturing-working-lessons     (WRITE)  turn a strong signal into durable knowledge/rule/workflow
        │
        ▼  .lessons/ledger.jsonl   (the queue between sense/write and act)
        │
evolving-skills-from-lessons  (ACT)    cluster lessons → upgrade a skill / create one / codify a rule
        │
   gated by evidence-gated-changes  (PROVE)   prove the change before making it
   validated via the skill-creator test loop  (independent eval, keep rollback)
```

## Triggering: agent-decided by design

Triggering is intentionally **agent-decided** (the model invokes a skill when the
moment matches), **not** hook-driven. The reason: learnable moments happen
*mid-conversation*, and several skills may need to fire at different points in a
single session. In a long-running session, waiting for a session-end trigger
would miss moments and lose their surrounding context. Real-time, in-the-moment,
multi-trigger capture is the whole point — so the skill descriptions are
deliberately pushy to fight under-triggering.

**Tradeoff:** agent-decided firing depends on the model noticing the moment, so
it's high-coverage but not guaranteed.

## Optional backstop (good-to-have, not built)

A `Stop` hook (fires at the end of each agent turn — repeatedly through a long
session, not just once at the end) can run the harvester as a **safety net** that
sweeps anything the agent walked past. It complements agent-decided triggering;
it does not replace it. Deferred as a future enhancement — it bolts on without
changing any of the four skills.

## Hardening status

- Harvester: passed 5/5 adversarial traps, incl. secret-scrubbing and the
  degenerate-loop guard.
- Forge: all traps caught; corroboration bar hardened to scale with change
  cost (rule < upgrade < new skill); re-tested 3× with unanimous, consistent
  behavior.
