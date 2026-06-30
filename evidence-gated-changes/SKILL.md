---
name: evidence-gated-changes
description: >-
  Prove what actually controls a behavior before editing it — gate every
  speculative fix behind concrete evidence so you stop changing the wrong layer
  and calling it a fix. Use when a change has already needed two or more
  follow-ups, when output (visual, data, API response, or runtime behavior)
  doesn't improve after a tweak, when you're unsure which file, config, rule, or
  runtime layer is actually responsible, or when the user asks "why would that
  help?", "are you just guessing?", or "is this the real cause?". Applies to all
  debugging — frontend and CSS and charts, backend and APIs, data pipelines,
  configuration, and infrastructure — not just UI. When confidence is low or a
  fix has stalled, default to this skill before touching code.
---

# Evidence-Gated Changes

## Core principle

Do not edit until the target is proven. A confident-looking tweak with no
evidence is worse than no change at all: it consumes a turn, it can mask the
real defect, and when it "works" by luck it teaches the wrong lesson and breaks
again later.

## Why guessing fails

The trap is that *plausible* and *correct* feel identical from the inside. When
a behavior is wrong, dozens of changes look like they might help — adjust this
property, bump that value, add a guard here. Pattern-matching surfaces a
plausible edit instantly, and it's tempting to ship it. But a system has many
layers (source, framework defaults, computed/runtime state, config, environment,
caches), and the symptom you see is usually produced by a *different* layer than
the one your instinct reaches for. Without evidence pinning down the active
layer, you're editing the layer that's easiest to think about, not the one in
control. Evidence converts "this might help" into "this is what's responsible" —
and only the second one earns an edit.

## When to use

- A fix has already needed two or more follow-ups.
- Output doesn't improve after a property/value tweak (a chart looks the same, a
  query returns the same rows, an endpoint still 500s).
- You're unsure which file, option, rule, config key, or runtime layer controls
  the behavior.
- The user asks why a change should help, or says you're guessing.
- Confidence is low and the cost of a wrong edit (regressions, churn, lost
  trust) is real.

## The gate: five lines before any edit

Write these five lines before changing code. If any line is weak or you'd have
to make it up, that's the signal to investigate instead of edit:

1. **Observed failure** — what is visibly or technically wrong, stated
   concretely (not "it's broken").
2. **Evidence** — the proof of which layer is active: a file/line, runtime
   output, a logged value, a measured DOM box, `getOption()`, a query result, a
   failing test, a config dump. Something you *observed*, not inferred.
3. **Target** — the exact file / line / API / key that controls it, identified
   from the evidence.
4. **Expected change** — what should look or behave differently after the edit,
   specifically enough to confirm or refute.
5. **Fallback** — what you'll inspect or revert if the expected change doesn't
   happen.

### Worked example

> 1. **Observed failure:** the revenue bar chart renders with no left-axis
>    labels.
> 2. **Evidence:** `chart.getOption().yAxis[0].axisLabel.show` is `false` —
>    confirmed it's the runtime option, not the source default I assumed.
> 3. **Target:** the `yAxis.axisLabel` block in `chartConfig.ts:142`, which is
>    spread last and overrides the base.
> 4. **Expected change:** set `show: true` → numeric labels appear on the left
>    axis.
> 5. **Fallback:** if labels still don't show, inspect whether a theme or a
>    later merge re-disables them via `getOption()` again.

Every line is grounded in something observed. Contrast with the failure mode:
"the labels are probably off, let me set `show: true` and see" — no evidence, no
proof of the active layer, just a plausible guess.

## How to get evidence, by domain

The evidence-gate is universal; *what counts as evidence* depends on the layer.
Prove the active layer before editing it:

| Domain | Prove it with |
|---|---|
| **Frontend / CSS** | DevTools **computed** style for the actual node (not the rule you think applies); measured box via `getBoundingClientRect()` |
| **Charts (ECharts etc.)** | The effective option from `chart.getOption()` — grid/axis/series/emphasis as the runtime sees them, not the config you wrote |
| **Backend / API** | The actual request/response payload, status code, and a log line or breakpoint at the handler that ran |
| **Data / pipelines** | The real row counts, a sample of the offending rows, the query plan, and which transform stage changed the value |
| **Config / environment** | The *resolved* value at runtime (env dump, effective config), not the file you assume is loaded — precedence and overrides bite here |
| **State / timing** | A logged snapshot of state at the moment of failure, or a trace showing order of operations |

### UI / chart debugging checklist

| Symptom | Prove before editing |
|---|---|
| CSS visual unchanged | DevTools computed style for the actual node |
| ECharts grid/axis unchanged | `chart.getOption().xAxis / yAxis / grid` |
| Bad fill / height | `getBoundingClientRect()` for parent → frame → canvas |
| Hover changes the plot | effective `series[].emphasis / blur / select` from `getOption()` |
| Tooltip wrong | the formatter's input payload and the tooltip DOM / computed style |

## Red flags

These phrases and habits mean you've skipped the gate:

- "Try changing opacity / color / spacing / this value and see."
- Editing a token, variable, or config key without proving it's the one
  actually consumed at runtime.
- Changing layout, size, or position without measuring the parent/child boxes.
- Adding abstraction or refactoring before the first version even behaves
  correctly.
- Tests pass but the observed output (screenshot, response, row set) still
  fails — your test is checking a different layer than the bug lives in.

## Recovery rule

After two failed tweaks, stop tweaking. The pattern-matching well is dry —
further guesses just add churn. Backtrace the behavior from real runtime
evidence (browser, logs, query output, resolved config) until you can fill all
five gate lines with observed facts, then make **one** targeted change. One
evidence-backed edit beats five hopeful ones.
