# Workflow

> Retired 25 December 2026. Its useful parts moved to the [orchestrator playbook](../Studio/orchestrator.md).

One developer, two $20 AI plans, eleven roles and an orchestrator. The developer decides what is fun and what ships.

The [orchestrator](../Studio/orchestrator.md) is the main session. It plans, hands out jobs, checks them and reports. This page covers the roles and the plans.

## The loop

1. **Pick** one unchecked item from the current [milestone](../Roadmap.md).
2. **Design** it if the rules are unclear.
3. **Build** the smallest playable version.
4. **Check** with `python Tools/run_checks.py`.
5. **Play** it yourself for five minutes.
6. **Review** gameplay code with the code-reviewer.
7. **Fix, update the doc,** then the orchestrator offers to commit. One change per commit, only with your yes.

Skip steps for small things. A typo doesn't need a designer or a reviewer.

## Roles

Each role has one playbook in [Docs/Studio](../Studio), used by both tools. The files in `.claude/agents/` and `.codex/agents/` only point to it and choose a model. Playbooks grow through their **Lessons** section.

| Role | Ask it to | Start with |
| --- | --- | --- |
| [game-designer](../Studio/game-designer.md) | Turn an idea into testable rules; zone concepts | Claude |
| [gameplay-programmer](../Studio/gameplay-programmer.md) | Build and tune mechanics | Claude |
| [level-designer](../Studio/level-designer.md) | Greybox courses and star routes | Claude |
| [modeler](../Studio/modeler.md) | Character models, textures, clothing, jaw | Claude |
| [art-director](../Studio/art-director.md) | Find and test the overall look | Claude |
| [artist](../Studio/artist.md) | Concepts, scenery, shaders, effects | Claude; Codex for concept images |
| [animator](../Studio/animator.md) | Character clips, blends and timing | Claude |
| [sound-designer](../Studio/sound-designer.md) | Sound list, buses, integration | Claude; music later |
| [debugger](../Studio/debugger.md) | Find a root cause | Claude; Codex for a second opinion |
| [code-reviewer](../Studio/code-reviewer.md) | Review a diff | Claude; Codex for a second opinion |
| [docs-keeper](../Studio/docs-keeper.md) | Update docs, tidy lessons | Claude |

To use one, name it: "Use the debugger agent on the playground failures." For small jobs, skip the agent and say "follow `Docs/Studio/debugger.md`", which avoids starting a second context.

## Claude and Codex

Claude Code does most of the work. The developer opens Codex now and then, mainly to paint concept images. One tool edits the project at a time.

To switch, use the [handoff steps](../Studio/orchestrator.md#switching-between-claude-and-codex). The Codex versions of every role are kept working, so it can take a larger job if needed.

### Claude models

| Agent | Model, effort | Why |
| --- | --- | --- |
| modeler | Opus, high | Topology and weights are slow to redo |
| animator, artist, art-director | Opus, medium | Visual judgment plus code or Blender work |
| gameplay-programmer | Opus, medium | Movement code is linked and easy to break |
| game-designer | Opus, medium | Rules affect everything built afterward |
| level-designer | Opus, medium; Sonnet for research | Building needs careful spatial reasoning; research is mostly looking and notes |
| debugger, code-reviewer | Opus, high | A missed cause or bug costs more than extra thinking |
| docs-keeper | Sonnet, low | Routine edits |
| sound-designer | Sonnet, medium | Lists and setup; effects are built |

Run two agents at once only when they touch different files.

### Codex, if it takes on more

- It makes images at 3–5 times normal usage, so work in small batches. Luna suits routine edits; Astra suits reviews and hard bugs. ([pricing](https://learn.chatgpt.com/docs/pricing), read 21 December 2026)
- A different model is less likely to repeat the author's mistake, so it is a good second opinion on a hard bug. That is our reasoning, not a measurement.

## Make the limits last

- One task per session. Start fresh when the topic changes.
- Name the files or the failing check in the request.
- Use the cheaper model for lookups, docs and mechanical edits, and the strongest for design, hard bugs and reviews.
- Run agents one at a time unless the work is clearly separate. Each spends the same allowance.
- Keep `AGENTS.md` short, and turn off MCP servers you aren't using.
- Let `run_checks.py` test things instead of asking an AI to reason about them.
- Avoid fast mode in Codex: it uses at least twice the allowance.

## When a limit runs out

Ask for a handoff before the limit is reached if you can. The next session reads [Handoff](../Handoff.md) and carries on, in either tool.
