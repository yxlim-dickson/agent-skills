---
name: capturing-working-lessons
description: >-
  Capture a reusable lesson, convention, or workflow improvement into durable
  team memory the moment one surfaces — so the same mistake is never
  re-litigated and hard-won discoveries outlive the task that produced them.
  Use whenever a fix exposes a general principle, a review catches a pattern
  likely to recur, an approach clearly beats the old one, or a project-specific
  convention needs preserving for future agents and teammates. Also trigger on
  explicit cues like "remember this", "make this a rule", "we should
  always/never", "next time", "document this for the team", "add this to our
  conventions", or "capture that lesson". When in doubt at the end of a
  non-trivial task, default to using this skill — under-capturing is the common
  failure, and a lesson left uncaptured is paid for again later.
---

# Capturing Working Lessons

## Why this matters

A team's real expertise lives in the lessons it learned the hard way — the fix
that took three tries, the convention that prevents a class of bugs, the
sequence of steps that finally worked. If that knowledge stays in one person's
head or scrolls off the top of a chat, it gets rediscovered from scratch every
time, at full cost. The job of this skill is to convert a *single moment of
learning* into a *durable, findable, reusable* artifact so future work starts
ahead of where this work started.

The discipline is cheap; the alternative is expensive. Capturing a lesson takes
a minute. Re-learning it costs another debugging session, another review cycle,
another round of the same mistake.

## When to use

Reach for this whenever future work would benefit from something you just
learned:

- A fix reveals a general principle, not just a one-off patch.
- A review catches a pattern that is likely to recur.
- A workflow or approach worked noticeably better than the previous one.
- A project convention, gotcha, or non-obvious constraint needs to survive past
  this task.
- The user signals it directly: "remember this", "make this a rule", "we should
  always…", "next time", "document this for the team".

Skip it for one-off facts with no bearing on future work (a typo, a value that
changes next week, a detail specific to a throwaway experiment). When the signal
is genuinely weak, capture it as knowledge rather than promoting it to a rule —
see *Classify it* below.

## Where lessons live

A lesson is only useful if a future reader can find it at the moment they need
it. Route each lesson to the destination your project already uses for that
kind of knowledge. If the project hasn't defined these, the defaults below work,
and you should mention to the user where you put it so the location stays
predictable:

| Type | What it holds | Typical home |
|---|---|---|
| **knowledge** | Explanation, rationale, examples, case studies — the *why* and the context | A knowledge base, a `docs/` or `LESSONS.md` file, project notes |
| **rules** | Short, mandatory behavior to follow every time | The agent/team rules file (e.g. `CLAUDE.md`, `CONVENTIONS.md`, a rules section) |
| **workflow** | A repeatable sequence or checklist for a class of task | A runbook, a workflow doc, or its own skill |

Don't invent a new location when a fitting one already exists — scattering
lessons across ad-hoc files defeats the purpose. When unsure which file the
project uses, ask once rather than guess.

## Capture path

1. **Extract the reusable lesson.** State it independently of the specific
   incident that triggered it. The incident is the *evidence*; the lesson is the
   *transferable principle*. If you can only describe what happened and not what
   it teaches, you haven't captured anything reusable yet.
2. **Classify it.** Decide whether it's `knowledge`, a `rule`, or a `workflow`
   (see the table above). The same insight can produce more than one artifact: a
   short rule plus a knowledge entry that explains it.
3. **Write the smallest durable update.** Rules stay compact and scannable;
   knowledge carries the depth. Don't bloat a rules file with paragraphs of
   backstory — link to the knowledge entry instead.
4. **Preserve specifics as examples, not commands.** A lesson learned in one
   narrow case (a CSS quirk, one flaky test) usually teaches a broader habit.
   Capture the general habit and keep the specific case as the illustrating
   example, so the lesson transfers to situations that don't look identical.
5. **Verify placement and findability.** Rules must be easy to scan in the heat
   of work; knowledge must be easy to locate later by someone who doesn't
   already know it exists. Give it a clear heading and the keywords a future
   reader would search for.

## Promotion criteria

Use the *shape* of the lesson to decide where it belongs:

| If the lesson says… | Put it in… |
|---|---|
| "Understand this context / reference / how X behaves" | Knowledge |
| "Always / never do this" | Rules |
| "Follow these steps when…" | Workflow (or its own skill) |
| "This specific component / API / library behaves this way" | Project knowledge |
| "This command / check is what proves the work is done" | Rules or workflow |

Prefer knowledge first for anything based on a single weak signal. Promote to a
rule only once the behavior is clearly durable and should change *every* time —
a rule born from one shaky data point becomes noise that erodes trust in the
whole rules file.

## Capture template

A lightweight, consistent shape makes lessons fast to write and fast to scan:

```
### <short, searchable title>
**Lesson:** <the transferable principle, stated generally>
**Why:** <the cost of not knowing it / what it prevents>
**Example:** <the specific incident that surfaced it>
**Apply when:** <the trigger that should remind a future reader to use it>
```

## Worked example

A narrow fix → a general rule + a knowledge entry:

**Specific incident**

> Added bottom whitespace to a page just to make the scrollspy highlight the
> last section.

**Generalized rule** (compact, mandatory, goes in the rules file)

> Prefer root-cause fixes over compensating hacks — extra layout, padding,
> timers, retries, or state shims that paper over the real behavior.

**Knowledge entry** (carries the context, goes in the knowledge base)

> In the scrollspy case, short final sections should be handled by near-end /
> target-latch logic rather than artificial layout padding. The padding
> "worked" only because it changed scroll math by coincidence, so it would
> break again the moment the layout changed.

The rule is what an agent follows every time; the knowledge entry is what lets
someone understand *why* and adapt it to a case that looks different.

## Common mistakes

- **Long explanations stuffed into rules.** Rules should be compact and
  mandatory; depth belongs in knowledge.
- **General lessons trapped in knowledge.** If behavior must change every time,
  promote a concise version to a rule so it actually gets followed.
- **Capturing the incident but not the principle.** The story of what happened
  is not reusable; the transferable lesson is.
- **Minting a rule from one weak signal.** Start in knowledge; promote only once
  the pattern proves durable.
- **Forgetting to update the workflow** when the lesson changes the *order* of
  work, not just the content.

## Check before finishing

- Is the lesson reusable beyond this one task?
- Is it written at the right level — knowledge, rule, or workflow?
- Did the rule stay short enough to actually be followed?
- Did the knowledge preserve enough context to explain *why*?
- Does a future reader have a clear trigger for finding and applying it?
