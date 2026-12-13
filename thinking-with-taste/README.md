# thinking-with-taste

Makes your installed design skills (taste, craft, critique) the default lens on
every UI/UX request, instead of whatever fix the agent reaches for by habit.

## Install

1. Copy this folder into `.claude/skills/` (project) or `~/.claude/skills/` (user).
2. Recommended: add this line to your `CLAUDE.md` / `AGENTS.md`:

   ```
   Before acting on any UI/UX request, including vague feedback about how something looks or is laid out, invoke the thinking-with-taste skill.
   ```

The skill works on its own: it fires alongside any design skill, then stays in
force for the rest of the conversation. But model-invoked skills compete for the
trigger, and in the hardest eval (a large design skill loaded for an unrelated
task) the skill alone fired in 8 of 10 runs across Sonnet and Opus, versus 2 of
2 with the line.

## Evals

The evals live outside this folder so they aren't installed with the skill:
`evals/thinking-with-taste/run_ab.py` at the repo root runs multi-turn A/B
tests (see its docstring). Results go to `evals/thinking-with-taste/results/`
(git-ignored).
