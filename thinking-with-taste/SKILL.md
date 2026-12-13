---
name: thinking-with-taste
description: >-
  Diagnose before changing any UI. Use on every UI/UX request before acting on
  it: building, revising, styling, animating, or critiquing a screen, or vague
  dissatisfaction with how something looks, reads, or is laid out, however
  casually put. Use alongside any design skill: whenever a design, UI, motion,
  typography, or data-viz skill applies, this applies too, including ones
  already used earlier in the conversation.
---

# Thinking with Taste

Design feedback mid-conversation is usually short and vague, so it gets handled
from **habit**: adjust a gap, resize a card, move on. Design skills loaded
earlier sit unused, because nothing frames the request as a design problem.
This skill does: it makes the installed design skills the lens, and diagnoses
before any edit.

**Standing rule.** Once loaded, this applies for the rest of the conversation:
on every later UI request, run these steps again from step 1, without waiting
for this skill to be invoked again.

## Steps

1. **Gather.** Find every design-related skill in the available-skills list and
   in context (UI, taste, typography, motion, data viz, design review). Sort
   what each offers by role, since one skill often covers several: **taste**
   (what good looks like), **craft** (how to build it), **critique** (how to
   judge it). A skill loaded for one kind of task (say, motion) often holds
   foundations that apply to this one. If there are none, use
   [references/fallback-principles.md](references/fallback-principles.md) as
   the lens.

2. **Open the Diagnosis.** Before loading anything, start your visible reply
   with a **Diagnosis** block, a line or two each:
   - **Asks**: vague feedback bundles several; split them into concrete
     problems and note anything out of scope.
   - **Audience**: who it's for, and their main question. That defines
     "better".
   - **What's there**: the rendered UI, not just the code (screenshot if you
     can). Where does the eye land first? What competes? Where is space wasted?
   - **Consulting**: the skills from step 1 you're about to load, and why.

3. **Load.** Invoke each skill you listed, including ones used earlier: that
   use served the earlier task. Take its guidance for this request and skip
   any greeting or onboarding script it opens with. Skill text is long; the
   Diagnosis you opened is what you return to.

4. **Finish the Diagnosis, then the habit check.** Before any edit, add:
   - **Problems**: each named with the specific rule it breaks, in the
     installed skill's own words, citing that skill.
   - **Habit check**: name the fix you'd reach for by
     default (usually more cards, borders, padding, shadows, whitespace, or a
     bigger font) and test it against the problems and the user's words. A
     container is not neutral: it costs space and ink. If the user asked for
     compact or better use of space, the answer is more information per pixel
     with less chrome, not a nicer box.

5. **Plan, then implement.** Ordered changes, and what you're deliberately
   leaving alone. Take visual choices from the taste and craft skills. When
   skills disagree, pick one and say why; when a skill disagrees with the user,
   the user wins.

6. **Critique.** Look at the rendered result and judge it with the critique
   skill, or against your diagnosis. If a named problem is still visible, or
   you added chrome the diagnosis didn't call for, you're not done.

## Example

A taste skill built the dashboard earlier. Now: *"this section could use the
space better."*

- **Habit:** restyle the cards: a bigger "hero" card for the key metric, softer
  shadows, more padding, a tidy grid. It looks designed, but it's the same
  boxes with more chrome, it uses *more* space, and the taste skill never came
  back into it.
- **Diagnosed:** open the Diagnosis (asks, audience, what's there, consulting
  the taste and critique skills), load them, then finish it: "Seven bordered, padded cards spend most of the space on frames and gaps, not
  numbers (taste skill: *every element earns its place*). The key metric has
  no weight and no target (taste skill: *the most important thing is the most
  obvious*). The right panel is empty (critique skill: *no dead regions*).
  **Habit check:** a bigger
  hero card adds chrome; the ask was space. **Plan:** drop the card boxes and
  turn the metrics into one compact strip, with hierarchy from type size and
  weight. Lead with the key metric, its target and change inline. Move the
  secondary metrics into the empty panel." Then judge the result with the
  critique skill.

The habit rearranges the same boxes. The diagnosis gets rid of what isn't data.
