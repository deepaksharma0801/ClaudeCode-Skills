# Database MCP Servers

> **Archived:** `@modelcontextprotocol/server-postgres` is archived and unmaintained, and has a
> reported SQL injection that escapes its read-only transaction. Don't use it, and don't rely on
> any MCP server's own "read-only mode" as the safety boundary.

## Make the database enforce read-only

Whatever server you use, connect it as a role that *cannot* write, so a bug in the server or a
prompt-injected query can't change data:

```sql
CREATE ROLE agent_ro LOGIN PASSWORD :'pw';               -- psql variable, not a literal
ALTER ROLE agent_ro SET default_transaction_read_only = on;
ALTER ROLE agent_ro SET statement_timeout = '15s';      -- no runaway scans
GRANT CONNECT ON DATABASE app TO agent_ro;
GRANT USAGE ON SCHEMA public TO agent_ro;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO agent_ro;  -- or only the tables it needs
```

`default_transaction_read_only` alone can be switched off by the session, so the missing
`INSERT`/`UPDATE`/`DELETE` grants are the real boundary. Point agents at a replica, not the
primary, and leave out tables with personal data unless the task needs them.

## Servers

| Server | Notes |
| --- | --- |
| [Supabase MCP](https://github.com/supabase-community/supabase-mcp) | Maintained by Supabase; has a read-only flag and project scoping |
| [Neon MCP](https://github.com/neondatabase/mcp-server-neon) | Maintained by Neon; branch-per-change workflow for schema edits |
| Your vendor's own server | Check the [MCP Registry](https://registry.modelcontextprotocol.io) for a maintained one before choosing a community server |

## Adding one to Claude Code

```bash
# Keep the connection string in your shell environment, never in a committed file
claude mcp add --scope user my-db -- <server command> "$DATABASE_URL_READONLY"
```
