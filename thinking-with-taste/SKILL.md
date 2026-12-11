---
name: thinking-with-taste
description: >-
  Diagnose a UI before changing it. Use whenever the user is unhappy with how
  something already built looks, reads, or is laid out, and asks for it to be
  improved — however casually or vaguely they put it. Covers layout, spacing,
  hierarchy, density, and how data or metrics are presented, for any audience.
  Use it even when design or taste skills are already loaded: this is the step
  that makes you reason with them instead of tweaking from habit.
---

# Thinking with Taste

## Why this exists

Design feedback mid-conversation is usually short and vague, so it gets handled
like a code tweak: adjust a gap, resize a card, move on. The result looks barely
different because nobody decided *what was wrong*. Design skills loaded earlier
sit unused for the same reason — they only help once the problem is framed as a
design problem.

So diagnose first. The fix should follow from a named problem, not from the
nearest familiar pattern.

## The diagnosis (write it out before any edit)

Keep it brief — a line or two each. Share it with the user, then implement.

1. **What's being asked.** Vague feedback often bundles several asks. Separate
   them, and turn each into a concrete problem. Note anything the user said is
   out of scope.
2. **Who it's for.** The audience defines "better". Infer it from the
   conversation and the product; if the user named one, design for that reader's
   main question.
3. **What's there now.** Look at the rendered UI (screenshot if you can), not
   just the code. Where does the eye land first? What competes for attention?
   Where is space wasted or cramped?
4. **What's wrong, and why.** Tie each problem to a principle below.
5. **Habit check.** Name the fix you'd reach for by default — usually more
   cards, borders, padding, shadows, whitespace, or a bigger font — and test it
   against the diagnosis and the user's own words. A container is not neutral:
   it costs space and ink. If the user asked for compact or better use of space,
   the answer is more information per pixel with less chrome, not a nicer box.
6. **The plan.** Ordered changes, and what you're deliberately leaving alone.
   Take visual choices (type, colour, spacing) from whichever design/taste skill
   is loaded, but where it conflicts with what the user just asked, the user
   wins.

After implementing, look at the result and check it against step 4. If a problem
you named is still visible, or you added chrome the diagnosis didn't call for,
you're not done.

## Principles to diagnose with

Lenses, not quotas — use the ones that fit.

| Principle | What to look for | Typical fix |
|---|---|---|
| **Hierarchy / F- & Z-scan** | The most important thing isn't first or visually dominant | Promote it: larger, top-left, more space; detail lower down |
| **Data needs context** | A bare number with no target, comparison, or period | Add target, delta, period, or status; pick a visual that shows it |
| **Miller (≈7 items)** | Too many equal-weight elements competing | Group, demote, or summarise |
| **Hick (choice overload)** | Many visible options or controls | Keep a few visible; disclose the rest progressively |
| **Gestalt proximity & similarity** | Related things apart; like things styled differently | Group related items; style like with like |
| **Data-ink ratio** | Ink and space that carry no data: card boxes, borders, shadows, backgrounds, generous padding, redundant labels | Remove them; separate with alignment and type weight, or a hairline if truly needed |
| **Aesthetic-usability** | Uneven gaps, misalignment, dead regions | One spacing scale and one grid. Consistent, not bigger. |
| **Fitts** | Key actions small or far from what they act on | Bigger targets, closer placement |
| **Jakob** | Novel patterns where a familiar one would do | Use the familiar pattern |
| **Doherty (<400ms)** | Slow updates with no feedback | Loading, empty, and error states |

## What the difference looks like

Feedback: *"this section could use the space better."*

- **Habit:** restyle the cards: a bigger "hero" card for the key metric, softer
  shadows, more padding, a tidy grid. It looks designed, but it's the same boxes
  with more chrome, and it uses *more* space.
- **Diagnosed:** "Seven bordered, padded cards use most of the space for frames
  and gaps, not numbers (data-ink). The key metric has no weight and no target
  (hierarchy, context). The right panel is empty (dead region). Plan: drop the
  card boxes and turn the metrics into one compact strip, with hierarchy from
  type size and weight. Show the key metric first, with its target and change
  inline. Move the secondary metrics into the empty panel."

The habit rearranges the same boxes. The diagnosis gets rid of what isn't data.
