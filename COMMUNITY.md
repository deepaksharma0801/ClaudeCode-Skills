# Community picks

Skills, collections, and MCP servers maintained elsewhere, each under its own license.
This repo's own skills are listed in the [README](README.md#skills) and each category's catalog.

<details>
<summary><b>Skills</b></summary>
<br>

| Skill | Source | What it does |
|:--|:--|:--|
| [web-artifacts-builder](https://github.com/anthropics/skills/tree/main/skills/web-artifacts-builder) | anthropics/skills | Multi-component claude.ai artifacts with React, Tailwind, and shadcn/ui |
| [mcp-builder](https://github.com/anthropics/skills/tree/main/skills/mcp-builder) | anthropics/skills | Guided workflow for building MCP servers around external APIs |
| [brand-guidelines](https://github.com/anthropics/skills/tree/main/skills/brand-guidelines) | anthropics/skills | Applies brand colors, fonts, and typography to artifacts |
| [internal-comms](https://github.com/anthropics/skills/tree/main/skills/internal-comms) | anthropics/skills | Newsletters, status reports, and FAQs in a house format |
| [systematic-debugging](https://github.com/obra/superpowers/tree/main/skills/systematic-debugging) | obra/superpowers | Four-phase debugging, including backward root-cause tracing |
| [test-fixing](https://github.com/mhattingpete/claude-skills-marketplace/tree/main/engineering-workflow-plugin/skills/test-fixing) | mhattingpete | Finds failing tests and proposes fixes |
| [ios-simulator-skill](https://github.com/conorluddy/ios-simulator-skill) | conorluddy | Drives the iOS Simulator through accessibility APIs |

</details>

<details>
<summary><b>Collections</b></summary>
<br>

| Repository | Worth a look for |
|:--|:--|
| [anthropics/skills](https://github.com/anthropics/skills) | The official spec, document skills (`docx`, `pdf`, `pptx`, `xlsx`), and reference examples |
| [ComposioHQ/awesome-claude-skills](https://github.com/ComposioHQ/awesome-claude-skills) | A large directory of practical skills and app integrations |
| [travisvn/awesome-claude-skills](https://github.com/travisvn/awesome-claude-skills) | Clear notes on progressive disclosure and vetting skills before use |
| [GetBindu/awesome-claude-code-and-skills](https://github.com/GetBindu/awesome-claude-code-and-skills) | Hundreds of skills, persona skills, and expert agents |
| [ai-for-developers/awesome-claude](https://github.com/ai-for-developers/awesome-claude) | SDKs, agent frameworks, and prompt architecture beyond skills |

</details>

<details>
<summary><b>MCP servers</b></summary>
<br>

| Server | Capability | Notes |
|:--|:--|:--|
| [GitHub MCP Server](https://github.com/github/github-mcp-server) | Repos, issues, pull requests, Actions | GitHub's official server; replaces the archived `server-github` |
| [`server-memory`](https://github.com/modelcontextprotocol/servers/tree/main/src/memory) | Knowledge-graph memory | State that survives across sessions |
| [`mcp-server-fetch`](https://github.com/modelcontextprotocol/servers/tree/main/src/fetch) | URL to Markdown | Reference server; Python, run with `uvx` |
| [`exa-mcp-server`](https://github.com/exa-labs/exa-mcp-server) | Web search | Needs `EXA_API_KEY` |
| Databases | Read-only SQL | Use your vendor's maintained server with a database role that can't write. The old `server-postgres` is archived and its read-only mode can be bypassed. See [`mcp-servers/databases`](mcp-servers/databases) |

An MCP server runs with whatever credentials you give it: scope database users, prefer read-only,
and keep keys in environment variables, never in a committed config. More in
[`mcp-servers/`](mcp-servers) and [win4r/Awesome-Claude-MCP-Servers](https://github.com/win4r/Awesome-Claude-MCP-Servers).

</details>
