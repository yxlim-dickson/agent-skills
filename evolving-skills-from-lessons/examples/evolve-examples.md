# Worked examples: lesson cluster → intervention

Examples for [[evolving-skills-from-lessons]]. Each shows the cluster, the
chosen intervention, and how it was gated.

---

## Example 1 — Recurring gap → upgrade an existing skill

**Cluster:** Three `open` ledger entries over two weeks, all variants of "the
deploy skill forgets to verify which environment config actually shipped."

**Decision:** The deploy skill exists but keeps falling short the same way →
**upgrade it**.

**Gate (evidence-gated-changes):** Observed failure = stale config shipped
twice; evidence = ledger entries 0612-a, 0619-c, 0626-a; change = add a
"confirm resolved config matches target env" step; expected = no more
wrong-env deploys; fallback = revert the step if it adds friction without value.

**Validate:** Snapshot the skill, edit the copy, run it vs. the current version
on three realistic deploy prompts, grade independently. New version catches the
mismatch in all three; current version misses it in two. Proven win → present to
user → on approval, promote and set the three entries to `actioned`.

---

## Example 2 — No skill covers it → create a new one

**Cluster:** Four signals about incident response: people page before posting in
the incident channel, no consistent severity tagging, post-mortems skipped.
No existing skill addresses incident handling.

**Decision:** A substantial, recurring, multi-step task with no home → **create
a new skill** (`incident-response`), delegating to the skill-creator workflow.

**Gate + validate:** Same path — draft, test against realistic incident prompts,
require it to beat the no-skill baseline, human approval before it goes live.
Entries advance to `actioned`.

---

## Example 3 — Too light for a skill → just a rule

**Cluster:** Two signals: "use pnpm, not npm." No procedure, just a standard.

**Decision:** A flat always/never → **codify a rule** via
[[capturing-working-lessons]], not a new skill. Archive the entries once the
rule is written.

---

## Example 4 — Already optimal → do nothing (saturation)

**Cluster:** Two signals suggesting the PR-description skill could be "even
better."

**Decision:** On inspection the skill is already well-calibrated; the proposed
tweaks trade one phrasing for another with no measurable gain. **Archive** the
cluster, leave the skill untouched. Forcing a change here would be churn, not
improvement — saturation, not opportunity.
