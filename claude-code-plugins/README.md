# Claude Code Plugins

Plugins package skills, commands, hooks, agents, and MCP servers so they install and update as a
unit from a marketplace inside Claude Code.

## This repo is a marketplace

Every skill here is also published as a plugin, one per category, from
[`.claude-plugin/marketplace.json`](../.claude-plugin/marketplace.json):

```text
/plugin marketplace add deepaksharma0801/ClaudeCode-Skills
/plugin install development-skills@claudecode-skills
/plugin install data-and-analysis-skills@claudecode-skills
/plugin install security-and-qa-skills@claudecode-skills
/plugin install business-and-comms-skills@claudecode-skills
```

`/plugin marketplace update claudecode-skills` pulls new and changed skills later. Only each
skill's name and description load into every session (about 2,100-2,500 tokens per category).
The full `SKILL.md` loads when a request matches.

The marketplace file and each category's `plugin.json` are generated: run
`python3 scripts/build_marketplace.py` after adding a skill, and CI checks them with `claude plugin validate --strict`.

## Other plugins

| Plugin | Description |
| --- | --- |
| **backlog** | TypeScript plugin for persistent cross-session task management, with 24 MCP tools for dependencies and docs. |
| [**AgentLint**](https://github.com/0xmariowu/AgentLint) | Runs 51 core checks, plus 7 optional ones, on how well a repository works with AI agents. |

Prefer plugins that state exactly which tools and hooks they register. An opaque plugin is an
opaque expansion of what your agent can do, and hooks run code on your machine.
`claude plugin details <plugin>` shows a plugin's components and token cost before you rely on it.
