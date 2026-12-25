# MariaDB plugin for Pi

Version **26.12.2**

This plugin gives the [Pi coding agent](https://pi.dev) first-class MariaDB
support as a **pi extension**, through two parts:

1. **Skills** — MariaDB agent skills (SQL statements, functions, client tools,
   connectors, and topical deep-dives) vendored from
   [`mariadb-corporation/mariadb-docs/agent-skills`](https://github.com/mariadb-corporation/mariadb-docs/tree/main/agent-skills),
   baseline **MariaDB 11.8 LTS**. They are declared in the package's `pi.skills`
   field, so pi loads them contextually.
2. **A native MCP server** — the [`mariadb-shell`](https://github.com/mariadb-corporation/mariadb-shell)
   binary, started by [scripts/mariadb-mcp-launcher.sh](scripts/mariadb-mcp-launcher.sh)
   (or [the `.cmd` launcher](scripts/mariadb-mcp-launcher.cmd) on native Windows).
   The extension registers it with Pi's built-in MCP support as the `mariadb`
   server, so there is nothing to configure.

Requires **Pi 1.0 or later**, the first release with MCP support built in.

## How it is structured (a pi extension)

The **pi manifest lives at the repository root** (`../../package.json`), so the
whole repo is one installable pi package — `pi install git:…/ai-plugins` works
directly. Its paths point into this directory:

```text
ai-plugins/
├── package.json     # pi manifest: pi.extensions + pi.skills (→ pi/dev-plugin/…)
└── pi/dev-plugin/
    ├── src/index.ts     # the extension (default-export factory): registers the mariadb MCP server
    ├── scripts/
    │   ├── mariadb-mcp-launcher.sh  # installs (if needed) + launches mariadb-shell as the MCP server
    │   └── mariadb-mcp-launcher.cmd # native-Windows launcher
    ├── skills/          # vendored MariaDB skills (flat: skills/<skill>/SKILL.md)
    └── skills-source.json
```

The root `package.json` `pi` field is what makes pi treat the repo as a package:

```json
{
  "pi": {
    "extensions": ["./pi/dev-plugin/src/index.ts"],
    "skills": ["./pi/dev-plugin/skills"]
  }
}
```

`pi.skills` points at the skills **root** (not `skills/*`): pi discovers every
directory that contains a `SKILL.md` recursively, so only real skills load.

## Installation

Install this plugin straight from GitHub:

```sh
pi install git:github.com/mariadb/ai-plugins
# …or from a local checkout of this repo (run at the repo root):
pi install .
```

Pi discovers the skills and the extension from the root `pi` manifest field;
restart pi (or `/reload`) to load them. The extension registers the `mariadb`
MCP server as it loads, and Pi connects it when the session starts. Run `/mcp`
in pi to check it: the server is listed with the extension as its source.

On the first connection, the launcher looks for a `mariadb-shell` it can run —
`$MARIADB_SHELL_BIN`, one on `PATH`, or an existing install in `~/.local/bin`
(`%LOCALAPPDATA%\Programs\mariadb-shell\bin` on Windows) — and otherwise installs
the newest release there with the shell's own installer. Then it starts that
binary as the MCP server. Later runs reuse the install.

### How the model reaches the tools

Pi exposes MCP tools through **codemode** by default: the model writes a short
script that calls `tools.mcp__mariadb__db_execute_sql(…)` and the other tools,
and only the script's output enters the context. Pi turns codemode on by itself
once the server connects. To change that, open the server in `/mcp` and pick
another exposure (`direct` declares every tool to the model; `deferred` loads
them through `tool_search`). Pi saves that choice for the current session only,
because the server comes from an extension. To keep it, define the server in
`mcp.json` (next section).

### Overriding the server entry

The registration lives only in the extension. It is not written to any file, so
`pi mcp list` (which loads no extensions) does not show it. A `mariadb` entry in
`~/.pi/agent/mcp.json` or the project's `.pi/mcp.json` takes precedence over the
extension's. Use one to keep an exposure or to give the launcher environment
variables (`--env MARIADB_SHELL_BIN=…`, for example):

```sh
pi mcp add mariadb --exposure direct -- <plugin>/scripts/mariadb-mcp-launcher.sh
```

### Moving from `pi-mcp-adapter`

Earlier versions of this plugin needed the community `pi-mcp-adapter` and a
`/mariadb-mcp-setup` step. Both are gone. The adapter now gets in the way: an
extension that registers `/mcp` replaces Pi's built-in MCP support, so the
`mariadb` server would never connect. To switch over:

```sh
pi remove npm:pi-mcp-adapter
```

Pi 1.0 turns its built-in MCP off when it finds the adapter (it adds
`"-builtin:mcp"` to `extensions` in `~/.pi/agent/settings.json`). Turn it back on
in `pi config` → Built-in → `mcp`, or delete that entry. The old `mariadb` entry
in `~/.config/mcp/mcp.json` (or a project's `.mcp.json`) belonged to the adapter.
Pi does not read it, so you can delete it.

### Configure what the server may access

The skills work on their own. The MCP server, however, starts out allowed to reach
nothing — installing this plugin wires it up, but does not tell it what it may
touch. Run this once per machine:

```sh
mariadb-shell -- mcp setup     # or mcp.setup() from an interactive shell
```

If `mariadb-shell` isn't on your `PATH`, use the copy the launcher installed —
`~/.local/bin/mariadb-shell`, or
`%LOCALAPPDATA%\Programs\mariadb-shell\bin\mariadb-shell.cmd` on Windows. The
installer only prints a `PATH` hint; it never edits your shell profile. That copy
appears the first time this plugin starts the MCP server, so either let the agent
run once first, or install the shell yourself before configuring it.

### Database access goes through the MCP server

The agent uses the MCP server's tools, not a command-line client, for anything
those tools do. A client run from the agent's shell needs the password on its
command line (`-p<password>`) or in its environment. From there it reaches the
process list, logs, and the conversation the model provider sees. A connection
opened through the MCP server reads its password from the secret store, so the
agent never sees one. To give the agent a server, configure it yourself with
`mariadb-shell -- mcp setup` (see above) or its
[command-line options](https://mariadb.com/docs/tools/community/mariadb-shell/mcp-server/automated-setup).
For a local test server the agent deploys a sandbox, with a random root
password it generates; the password is stored with the sandbox's connection.
An agent can also create a free MariaDB Cloud serverless service with
`dba.create_vendor_object` and use the connection stored for it; it creates a
billed one only after you run
`mariadb-shell -- mcp setup --allowDbaBilledObjects=true`.

This extension enforces that: it blocks such a bash or powershell tool call,
and adds the rule to the system prompt ([src/cli-guard.ts](src/cli-guard.ts)).

It looks at only five clients, and each only where an MCP tool does the job:

| Client | Blocked when | Use instead |
| --- | --- | --- |
| `mariadb`, `mysql` | it runs SQL | `db.execute_sql`, `db.execute_sql_script` |
| `mariadb-shell`, `mysqlsh` | it runs SQL (SQL mode) | `db.execute_sql`, `db.execute_sql_script` |
| `mariadb-shell`, `mysqlsh` | it calls `-- <object> <method>` that a tool wraps, such as `-- util dump-schemas` | the matching tool, here `util.dump_schemas` |
| `mariadb-shell`, `mysqlsh` | it calls a dba function that a tool wraps, such as `-- dba create vendor object` or `-- dba list vendors` | the matching tool, here `dba.create_vendor_object` or `dba.list_vendors` |
| `mariadb-shell`, `mysqlsh` | it calls an msm or dba function whose tool only the MariaDB VS Code extension gets, such as `-- msm rename-schema` or `-- dba update vendor object` | none: the model is told to ask the user to do it in the extension |
| `mariadb-dump` | its output is piped into another client | `util.copy_instance`, `util.copy_schemas`, `util.copy_tables` |

Everything else runs: `--version` and `--help`, Python or JavaScript mode, a dump
written to a file, `mariadb-shell -- mcp setup`, an API call no tool wraps, and
every other client. A client is caught behind a path, `env`, a pipe, `&&`,
`sh -c "..."` or `$(...)`. The model is told which tool to use instead. To let
the agent run the clients regardless, start it with `MARIADB_PLUGIN_ALLOW_CLI=1`
in its environment; the model cannot set that itself.

## Skills

Skills are **vendored** — never hand-edited here. They are copied in flat by
[scripts/sync-skills.sh](../../scripts/sync-skills.sh) at the repo root, which is
the single source of truth; see [skills-source.json](skills-source.json) for the
upstream commit that was synced and the skill count.

## License

Plugin code is **GPL-2.0** — see [LICENSE](LICENSE). The bundled skills are
vendored from several source repositories and retain their original licenses;
see [additional-skills/README.md](../../additional-skills/README.md) for the full list of sources and their
licensing.
