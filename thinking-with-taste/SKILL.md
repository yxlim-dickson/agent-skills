---
name: thinking-with-taste
description: >-
  Diagnose before changing any UI. Use on every UI/UX request before acting on
  it: building, revising, or critiquing a screen, or vague dissatisfaction with
  how something looks, reads, or is laid out, however casually put. Runs
  alongside installed design skills, including ones already used in this
  conversation, and makes them the default lens instead of habit.
---

# Thinking with Taste

Design skills get used for the task that loads them, then go quiet; later UI
requests get handled from **habit**. This skill makes the installed design
skills the lens for every UI request. It holds no design opinions of its own:
the opinions come from those skills, and from the user.

## Steps

1. **Gather.** Find every design-related skill in the available-skills list and
   in context (UI, taste, typography, motion, data viz, design review). Sort
   what each offers by role, since one skill often covers several: **taste**
   (what good looks like), **craft** (how to build it), **critique** (how to
   judge it). A skill loaded for one kind of task (say, motion) often holds
   foundations that apply to this one. If there are none, use
   [references/fallback-principles.md](references/fallback-principles.md).
   *Done when* each relevant skill has a role.

2. **Load.** Invoke each relevant skill for this request, including ones used
   earlier: that use served the earlier task. Take its guidance for this
   request and skip any greeting or onboarding script it opens with. *Done
   when* each was invoked or re-read in this turn.

3. **Diagnose.** Loading the skills is the input, not the diagnosis. Before any
   edit, write in your visible reply (private reasoning doesn't count), a line
   or two each:
   - the asks, split into concrete problems, plus anything out of scope;
   - who it's for, and their main question;
   - what the rendered UI shows (screenshot if you can, not just code);
   - each problem, named with the specific rule or principle it breaks and the
     skill it comes from.

   *Done when* the user can read every item above before your first edit, and
   every problem names a rule and its skill.

4. **Habit check.** Name the fix you'd reach for by default (usually more
   cards, borders, padding, shadows, or a bigger font) and test it against the
   diagnosis and the user's words. Chrome costs space: when the user asked for
   compact, it has to earn its place. *Done when* every planned change traces to
   a named problem.

5. **Implement.** Take visual choices from the taste and craft skills. When
   skills disagree, pick one and say why; when a skill disagrees with the user,
   the user wins.

6. **Critique.** Judge the rendered result with the critique skill, or against
   the step 3 diagnosis if there is none. *Done when* every named problem is gone
   and nothing was added that the diagnosis didn't call for.

## Example

A taste skill built the dashboard earlier. Now: *"this section could use the
space better."*

- **Habit:** a bigger hero card, softer shadows, more padding: the same boxes
  with more chrome, and the taste skill never came back into it.
- **Skills as default:** re-invoke the taste and critique skills, diagnose in
  their terms (frames outweigh the numbers, no lead metric, an empty panel),
  fix those named problems, then judge the result with the critique skill.
