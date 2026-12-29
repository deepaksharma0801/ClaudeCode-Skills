# Tools & Utilities MCP Servers

| Server | Description |
| --- | --- |
| [GitHub MCP Server](https://github.com/github/github-mcp-server) | GitHub's official server for repositories, issues, PRs, and Actions. Supersedes the old `@modelcontextprotocol/server-github` package |
| [`@modelcontextprotocol/server-memory`](https://github.com/modelcontextprotocol/servers/tree/main/src/memory) | Knowledge-graph memory that persists across sessions (a reference server) |
| [`mcp-server-fetch`](https://github.com/modelcontextprotocol/servers/tree/main/src/fetch) | Fetches a URL and converts it to Markdown (a reference server; a Python package, run with `uvx`) |
| [exa-labs/exa-mcp-server](https://github.com/exa-labs/exa-mcp-server) | Web search through the Exa API |

## Adding them to Claude Code

```bash
# GitHub: hosted endpoint, authenticated with a fine-grained token scoped to the repos you need
claude mcp add --transport http github https://api.githubcopilot.com/mcp/ \
  --header "Authorization: Bearer $GITHUB_PAT"

claude mcp add memory -- npx -y @modelcontextprotocol/server-memory
claude mcp add fetch -- uvx mcp-server-fetch
claude mcp add exa --env EXA_API_KEY="$EXA_API_KEY" -- npx -y exa-mcp-server
```

Or in a project's `.mcp.json`, referencing environment variables instead of values:

```json
{
  "mcpServers": {
    "memory": { "command": "npx", "args": ["-y", "@modelcontextprotocol/server-memory"] },
    "exa": {
      "command": "npx",
      "args": ["-y", "exa-mcp-server"],
      "env": { "EXA_API_KEY": "${EXA_API_KEY}" }
    }
  }
}
```

Give each token the least scope that works. A GitHub token with write access to every repo turns
any prompt injection in an issue or PR comment into a write to your code.
