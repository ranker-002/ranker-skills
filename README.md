<div align="center">

# ranker-skills

*Two skills for AI agents — improve with proof, audit with no blind spots.*

</div>

---

## Skills

| Skill | In one sentence | Typical trigger |
|---|---|---|
| [**council**](council/README.md) | Improve a feature through rounds scored /10 by an independent LLM council, until the target. | "improve X until 9/10" |
| [**deep-audit**](deep-audit/README.md) | Find every bottleneck in a system, with proof, then deliver the resolution plan. | "audit the chat's capabilities, leave nothing to chance" |

## Installation

Copy the skill folder into your agent's skills directory — as-is, nothing to build.

```bash
git clone https://github.com/ranker-002/ranker-skills.git /tmp/ranker-skills

# Claude Code
mkdir -p ~/.claude/skills
cp -R /tmp/ranker-skills/council /tmp/ranker-skills/deep-audit ~/.claude/skills/

# OpenCode / Codex (or any agent reading .agents/skills)
mkdir -p ~/.agents/skills
cp -R /tmp/ranker-skills/council /tmp/ranker-skills/deep-audit ~/.agents/skills/
```

Then invoke the skill by name — `$council`, `$deep-audit` — or just describe the task: both skills also trigger on free-form requests.

## License

[MIT](LICENSE) — do whatever you want with it.
