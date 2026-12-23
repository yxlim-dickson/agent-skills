---
name: show-your-workings
description: >-
  Explain and solve by deriving, not by announcing — walk from the problem to
  the final form one justified step at a time, stating the intent of each step,
  so the reader could rebuild the answer themselves. Use when the user asks how
  or why something works, where a formula/rule/pattern comes from, to explain,
  teach, derive, prove, "ELI5", "explain like I'm 5", or "walk me through"
  anything; when they ask why they should (or shouldn't) do something, or why
  someone recommended an approach, tool, or architecture; when an answer depends
  on a formula, theorem, algorithm, design pattern, or named technique; and when
  designing or building something whose structure needs justifying. Applies to
  any domain — math, physics, finance, code, system design, data, law, science,
  everyday "how does X work" questions. Default to this skill whenever you are
  about to drop a formula or name a concept and then use it.
---

# Show Your Workings

## Core principle

The answer is one mark; the working is the rest. Working is the path from what
you're given to the result, written so someone else can follow it **and check
it** — point at any line and say "that's where it went wrong". Each line follows
from the last by one visible move. Nothing happens in your head between lines.

The failure this fixes: reaching straight for the destination — stating the
formula, naming the algorithm, listing the architecture — and then applying it.
That's correct but unrebuildable; the reader learns the *what*, never the
*where from*.

Working is **terse**, not long. A good school working is a column of short lines
with a few words of intent where the next move isn't obvious. It *replaces* the
explain-after-the-formula, it doesn't add to it.

## The loop: Bound → Deconstruct → Trace → Verify

**1. Bound.** One sentence: what are we finding or explaining? What does the
reader (or problem) start with? What are we deliberately ignoring (friction,
scale, taxes, edge cases)? Start from the givens, never from the answer.

**2. Deconstruct.** Break it into sub-questions, ordered by what depends on
what. Find the **seed**: the simplest case you can solve fully (one period, one
item, one request). Most final forms are the seed, generalised.

**3. Trace.** Walk the chain. Each line is one move; for each, make clear:

- **intent** — what this step is for, when it isn't obvious ("to undo the
  square, take the root"),
- **move** — the algebra, logic, code, or mechanism itself,
- **why it's allowed** — the rule or fact that licenses it.

These can share one sentence; they're a check, not a template. While tracing:

- **Earn every name.** Before using a named theorem, technique, or term the
  user didn't bring, give its one-line idea — even mid-derivation. The name is a
  label for something already understood, never a substitute.
- **No silent leaps.** "Simplifying", "clearly", "it follows" must be followed
  by the actual step.
- **Generalise visibly.** Seed → 2 → 3 → `n`, not seed → `n`.
- **One road not taken** is enough, when the choice isn't obvious (why
  multiply, not add; why a queue, not a direct call). Don't survey every
  alternative.

**4. Final form.** State the result, then tie each part back to the step that
produced it. If any part can't be traced, a step is missing.

**5. Verify.** Check one or two extremes (zero, empty, one, infinity, huge
scale), units or types, and where the Bound simplifications break first. If
something fails, name the step to revisit.

## Depth dial

Same loop at every depth — only step size changes, never whether steps exist.

| Asked for | Seed / anchor | Trace | Verify |
|---|---|---|---|
| Intuition / ELI5 | Everyday analogy | Plain cause → effect chain | Where the analogy breaks |
| Formal / technical | Variables, units, givens | Line-by-line derivation | Limits, units, special cases |
| Building | Smallest thing that must work | One justified slice at a time | Edge cases, error states |
| Decision / design | The concrete problem, constraints | One request/case with vs. without; trade-offs | What would flip the decision |

To shorten: merge steps or pick a smaller seed — never drop transitions or the
origin of the final form. If the user asks for just the answer, give just the
answer.

## Worked contrast

**Asked:** "How does compound interest work?"

**Announced (avoid):** "It's `A = P(1 + r/n)^(nt)`. For $1000 at 5% monthly
over 10 years, `A ≈ $1647`." — correct, but why `r/n`? why an exponent?

**Worked (do):**
> Start with `P`, yearly rate `r`; find the balance after `t` years (no
> deposits or tax).
>
> - One year: interest is `r` of what's there → `P + Pr = P(1 + r)`. Growth is
>   *multiplying* by `(1 + r)`.
> - Year 2 earns on the new balance → `P(1 + r)²`. Year 3 → `P(1 + r)³`. After
>   `t` years → `P(1 + r)^t`. The exponent counts the multiplications.
> - Compounding `n` times a year pays `r/n` each time, `nt` times →
>   **`A = P(1 + r/n)^(nt)`**.
>
> Check: `r = 0` or `t = 0` → `A = P` ✓. `1000·(1 + 0.05/12)^120 ≈ $1647`.
> As `n → ∞` this approaches `Pe^(rt)` — which is where `e` enters finance.

## Before sending

- Does it start from the givens, not the formula/name/answer?
- Is every named concept earned before it's used?
- Can each part of the final form be traced to a line?
- Could a reader find the exact line if a mistake were there?
- Is anything there that isn't a step — padding, a survey of alternatives, a
  recap of what was just derived? Cut it.
