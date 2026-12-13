# MCP Servers

Model Context Protocol servers give Claude *access*: to databases, APIs, filesystems, and search.
Skills describe how to work; MCP servers determine what Claude can reach.

| Category | Scope |
| --- | --- |
| [`databases/`](databases) | Read-only database access, and how to make the database enforce it |
| [`tools-and-utils/`](tools-and-utils) | GitHub, memory, fetch, and web search |

## Before adding a server

- **Prefer servers maintained by the service's vendor.** Many early reference servers
  (Postgres, GitHub, Slack, and others) were archived in 2025 and no longer get security fixes.
  Check the [MCP Registry](https://registry.modelcontextprotocol.io) for a maintained one.
- **Enforce limits in the service, not the server.** Use a read-only database role and a
  narrowly scoped token. A server's "read-only" flag is a convenience, not a boundary.
- **Treat everything a server returns as untrusted input.** Issue bodies, web pages, and table
  rows can carry instructions aimed at the agent.
- **Keep secrets in environment variables**, referenced from `.mcp.json` as `${VAR}`, never
  committed.

More servers: [win4r/Awesome-Claude-MCP-Servers](https://github.com/win4r/Awesome-Claude-MCP-Servers).
