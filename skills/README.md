# Native skills

Skills an agent can use **before any Charter is configured**. Each directory here is a native skill
(`SKILL.md`, with `references/` beside it) that you copy as it is into the place your harness reads skills from.
For example:

```bash
cp -r skills/administer-charter ~/.claude/skills/    # Claude Code
cp -r skills/administer-charter ~/.agents/skills/    # harnesses that read ~/.agents/skills
```

| Skill | Use it when |
| --- | --- |
| [`administer-charter`](administer-charter/SKILL.md) | You are to set up, connect to or change a Charter served by the `spec-kitty-charter` service, or you were given a Charter endpoint and token. |

Every file below this README is **generated** from a pack skill by `scripts/docs/render_native_skills.py`, and
`tests/docs/test_native_skills.py` fails when it is stale. Do not edit it here. Edit the pack skill it names, then
re-run the script. Once a Charter serves the pack, the same skill is also served as a pack skill.
