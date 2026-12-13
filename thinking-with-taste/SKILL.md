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
from **habit**: adjust a gap, resize a card, move on. The design skills loaded
earlier are still in context, but nothing frames the request as a design
problem, so they sit unused. This skill does: it makes those skills the lens,
and diagnoses before any edit.

**Standing rule.** Once loaded, this applies for the rest of the conversation:
on every later UI request, run these steps again, without waiting for this
skill to be invoked again.

## Steps

1. **Gather.** List the design skills already in your context (UI, taste,
   typography, motion, data viz, design review), and what each offers this
   request: **taste** (what good looks like), **craft** (how to build it),
   **critique** (how to judge it). One skill often covers several roles, and a
   skill loaded for one kind of task (say, motion) often holds foundations that
   apply to this one. Work from the text already in context. Invoke a skill only
   when it is relevant and not yet loaded. If there are no design skills at all,
   use [references/fallback-principles.md](references/fallback-principles.md).

2. **Diagnose.** Before any edit, open your visible reply with a **Diagnosis**
   block, a line or two each:
   - **Asks**: vague feedback bundles several; split them into concrete
     problems and note anything out of scope.
   - **Audience**: who it's for, and their main question. That defines
     "better".
   - **What's there**: the rendered UI, not just the code (screenshot if you
     can). Where does the eye land first? What competes? Where is space wasted?
   - **Problems**: each named with the specific rule it breaks, in the design
     skill's own words, citing that skill.
   - **Habit check**: name the fix you'd reach for by default (usually more
     cards, borders, padding, shadows, whitespace, or a bigger font) and test it
     against the problems and the user's words. A container is not neutral: it
     costs space and ink. If the user asked for compact or better use of space,
     the answer is more information per pixel with less chrome, not a nicer
     box.

3. **Plan, then implement.** Ordered changes, and what you're deliberately
   leaving alone. Take visual choices from the taste and craft skills. When
   skills disagree, pick one and say why; when a skill disagrees with the user,
   the user wins.

4. **Critique.** Look at the rendered result and judge it with the critique
   skill, or against your diagnosis. If a named problem is still visible, or
   you added chrome the diagnosis didn't call for, you're not done.

## Example

A taste skill built the dashboard earlier and is still in context. Now: *"this
section could use the space better."*

- **Habit:** restyle the cards: a bigger "hero" card for the key metric, softer
  shadows, more padding, a tidy grid. It looks designed, but it's the same
  boxes with more chrome, it uses *more* space, and the taste skill never came
  back into it.
- **Diagnosed:** "**Diagnosis.** Seven bordered, padded cards spend most of the
  space on frames and gaps, not numbers (taste skill: *every element earns its
  place*). The key metric has no weight and no target (taste skill: *the most
  important thing is the most obvious*). The right panel is empty (critique
  skill: *no dead regions*). **Habit check:** a bigger hero card adds chrome;
  the ask was space. **Plan:** drop the card boxes and turn the metrics into
  one compact strip, with hierarchy from type size and weight. Lead with the
  key metric, its target and change inline. Move the secondary metrics into the
  empty panel." Then judge the result with the critique skill.

The habit rearranges the same boxes. The diagnosis gets rid of what isn't data.
