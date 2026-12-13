# thinking-with-taste

Makes your installed design skills (taste, craft, critique) the default lens on
every UI/UX request, instead of whatever fix the agent reaches for by habit.

## Install

1. Copy this folder into `.claude/skills/` (project) or `~/.claude/skills/` (user).
2. Add this line to your `CLAUDE.md` / `AGENTS.md`:

   ```
   Before acting on any UI/UX request, including vague feedback about how something looks or is laid out, invoke the thinking-with-taste skill.
   ```

Step 2 matters. Model-invoked skills go quiet after the task that loaded them,
and in evals this skill did too: with a large design skill already in context,
it fired on 0 of 3 later layout requests. The always-loaded line keeps the
trigger in context on every turn.

## Evals

`evals/run_ab.py` runs multi-turn A/B tests (see its docstring). Results go to
`evals/results/` (git-ignored).
