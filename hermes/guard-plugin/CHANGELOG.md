# Changelog

All notable changes to the MariaDB guard plugin for Hermes Agent are documented
here. The format is based on [Keep a Changelog](https://keepachangelog.com/), and
this project adheres to [Semantic Versioning](https://semver.org/).

## [26.12.2] - 2026-12-25

### Changed

- The CLI guard also denies the `mariadb-shell -- msm` calls that the MCP
  tools `msm.import_schema_reference`, `msm.compare_schema`,
  `msm.list_extensions` and `msm.run_extension` wrap, and names the tool.
- Version bumped to 26.12.2 to stay in lockstep with the other plugins. This
  plugin has neither skills nor an MCP server, so the skills re-vendor and the
  `MARIADB_SHELL_VERSION` floor do not apply here.

## [26.12.1] - 2026-12-11

### Changed

- The CLI guard covers the `dba` functions of MariaDB Shell: a
  `mariadb-shell -- dba <group> vendor <method>` call (or `-- dba list vendors`)
  that an MCP tool wraps is denied and names that tool (`dba.list_vendors`,
  `dba.list_vendor_object_support`, `dba.get_vendor_object_info`,
  `dba.get_vendor_object_settings_info`, `dba.validate_vendor_object_settings`,
  `dba.get_vendor_object_status`, `dba.list_vendor_objects`,
  `dba.create_vendor_object`, `dba.delete_vendor_object`), and
  `-- dba update vendor object`, whose tool only the MariaDB VS Code extension
  gets, sends the model to the user. The shell's own calls use the vendor's API
  key with no check on billed cloud services, so an agent refused a billed
  MariaDB Cloud service over MCP could otherwise create it from the shell.
  `mariadb-shell -- mcp setup --allowDbaBilledObjects=true` and
  `--setDbaApiKey` still run. The guard now follows a group inside a group
  (`dba get vendor object-info`), not only one group deep.
- The CLI guard lets a request for one function's help run:
  `mariadb-shell -- dba create vendor object --help` and the like print the
  call's syntax and run nothing, so they are no longer denied.
- The rule the guard adds to the system prompt names `dba.*` for MariaDB Cloud
  services next to `sandbox.*` and `util.*`.
- Version bumped to 26.12.1 to stay in lockstep with the other plugins. This
  plugin has neither skills nor an MCP server, so the skills re-vendor and the
  `MARIADB_SHELL_VERSION` floor do not apply here.

## [26.12.0] - 2026-12-03

### Changed

- The CLI guard's denials for the msm shell functions name this release's
  tools: `msm.set_schema_statements` for the removed drop and REST-statement
  tools, `msm.get_project_information` for the version queries,
  `msm.get_schema_diagrams` or `msm.edit_schema_diagram` for diagrams, and
  `msm.edit_schema` and `msm.import_workbench_model`, which an agent now gets,
  instead of the MariaDB VS Code extension.
- Version bumped to 26.12.0 to stay in lockstep with the other plugins. This
  plugin has neither skills nor an MCP server, so the skills re-vendor and the
  `MARIADB_SHELL_VERSION` floor do not apply here.

## [26.11.1] - 2026-11-28

### Changed

- The CLI guard reads the shell's grouped functions, such as `mariadb-shell --
  msm get sql-content-from-section` or `-- rest dump service`, which it let
  through before, and maps every msm and rest shell function an agent has a
  tool for to that tool, naming the tool in the denial. Calls to the 15 msm
  functions whose tools only the MariaDB VS Code extension gets are denied
  too, with a message to ask the user to do it in the extension rather than a
  tool name. The stale `mrs.*` entries are gone.
- Version bumped to 26.11.1 to stay in lockstep with the other plugins. This
  plugin has neither skills nor an MCP server, so the skills re-vendor and the
  `MARIADB_SHELL_VERSION` floor do not apply here.

## [26.11.0] - 2026-11-14

### Changed

- The `LICENSE` file follows legal's review: MariaDB plc, for its
  modifications and additions, also grants the additional permission to
  link with separately licensed software, and the third-party list adds
  the packages the VS Code extension's notebooks bundle (sucrase and its
  dependencies, acorn).
- Version bumped to 26.11.0 to stay in lockstep with the other plugins. This
  plugin has neither skills nor an MCP server, so the skills re-vendor and the
  `MARIADB_SHELL_VERSION` floor do not apply here.

## [26.10.6] - 2026-10-24

### Changed

- The `LICENSE` file names the bundled-packages section's extension by its
  current name, MariaDB Shell for VS Code.
- Version bumped to 26.10.6 to stay in lockstep with the other plugins. This
  plugin has neither skills nor an MCP server, so the skills re-vendor and the
  `MARIADB_SHELL_VERSION` floor do not apply here.

## [26.10.5] - 2026-10-21

### Changed

- The `LICENSE` file is updated to include the licenses of the latest
  third-party components.
- Version bumped to 26.10.5 to stay in lockstep with the other plugins. This
  plugin has neither skills nor an MCP server, so the skills re-vendor and the
  `MARIADB_SHELL_VERSION` floor do not apply here.

## [26.10.4] - 2026-10-19

### Added

- First release, as `mariadb-guard`: a Python plugin installed next to
  `mariadb-dev` or `mariadb-sql`. Its `pre_tool_call` hook blocks a `terminal`
  call that uses a MariaDB or MySQL command-line client for what the `mariadb`
  MCP server's tools do (`mariadb`/`mysql` running SQL,
  `mariadb-shell`/`mysqlsh` in SQL mode or calling an API a tool wraps,
  `mariadb-dump` piped into another client) and names the tool to use instead;
  everything else still runs. A system-prompt section says the same up front.
  `MARIADB_PLUGIN_ALLOW_CLI=1` turns it off.
