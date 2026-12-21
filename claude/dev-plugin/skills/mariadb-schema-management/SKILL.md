---
name: mariadb-schema-management
description: "Overview of managing a MariaDB database schema across its whole lifecycle with the MariaDB Schema Management (MSM) plugin via the mariadb-shell MCP server — the versioned schema project, the MSM section model, and the create → develop → release → deploy workflow. Use when asked to create a maintainable/versioned MariaDB schema, put an existing schema or a MySQL Workbench model (.mwb) under version control, manage schema migrations/upgrades/releases, or deploy/update a schema on a server, or when a request starts with an [MSM diagram ...] line from the MariaDB VS Code extension; then read the focused sub-skill for the specific step."
---

# MariaDB Schema Management (MSM) — Overview

The MariaDB Schema Management (MSM) plugin manages a database schema across its
**whole lifecycle** — first creation, every versioned release, and in-place
upgrades — as a **schema project** on disk, driven by the `msm.*` tools of the
**`mariadb-shell` MCP server**. Prefer MSM over a one-off create script whenever
a schema will evolve and be deployed to servers that may hold an older version.
(For a single, non-versioned create script, use `mariadb-schema-create-script`
instead.)

Assume MariaDB 11.8 if not told otherwise. This skill is the map; read the
focused sub-skill for the step you are on.

## The lifecycle

```text
create project + author initial schema   →  mariadb-schema-management-create
  (or import a schema from a server or a MySQL Workbench model)
        │
        ▼
develop the next version in _next.sql     →  mariadb-schema-management-develop
  ├─ schema diagrams                       →  mariadb-schema-management-diagrams
  └─ other schemas' tables, FKs into them  →  mariadb-schema-management-referenced-schemas
        │
        ▼
prepare release vX  +  FILL update script  →  mariadb-schema-management-release
   +  generate deployment script
        │
        ▼
deploy vX (create fresh OR upgrade)        →  mariadb-schema-management-deploy
        │
        └──────────────► back to develop (dev version already bumped)
```

> **The one rule everyone gets wrong:** `prepare_release` creates the update
> script (`releases/updates/<schema>_<prev>_to_<vX>.sql`) holding only what
> `msm.set_schema_statements` kept (the `ALTER`s and `DROP`s of the changes
> made through it). You MUST complete it — data
> backfills, every change made by hand, 260 for removed procedures/functions,
> 270 for revoked privileges — **before** generating the deployment script:
> the deployment script embeds it to upgrade existing installs. See
> `mariadb-schema-management-release`.

## Project layout

`msm.create_project` scaffolds:

```text
<schema>.msm.project/
├── msm.project.json     # settings (below)
├── development/
│   ├── <schema>_next.sql            # the working script; version lives in section 910
│   ├── <schema>_update_next.sql     # pending update script: the migration msm keeps
│   ├── sections/                    # optional SOURCE breakout files (see -develop)
│   └── references/  <schema>.sql    # another schema's objects, a stored reference (below)
└── releases/
    ├── versions/    <schema>_<x.y.z>.sql              # full CREATE snapshot per release
    ├── updates/     <schema>_<x.y.z>_to_<a.b.c>.sql   # per-release migration (fill by hand)
    └── deployment/  <schema>_deployment_<x.y.z>.sql   # generated; create-or-upgrade; never edit
```

`msm.project.json` holds `schemaName` (fixed), `copyrights` (holder,
`yearOfCreation`, `yearOfLastUpdate`, `tracksUpdates`), `license` (`BSD`,
`GPL-2.0`, `MIT`, `None` or `CUSTOM` with a `customLicense` text),
`onlineAlter` (see `-deploy`), `maxInlineSectionSize`, `substitutions`,
`schemaDependencies` (see "Referenced schemas" below), `checkReferences`
and `checkDrift` (see `-deploy`). Read them with
`msm.get_project_information`. They are
changed in the MariaDB extension (its `msm.set_project_settings` tool is not
served to agents), which also updates the notices and license blocks of the
development files; never edit `msm.project.json` by hand. The one setting an
agent's tool writes is a stored reference in `schemaDependencies`, which
`msm.import_schema_reference` adds.

### Referenced schemas

A project manages one schema, but its foreign keys may point into another one
(`REFERENCES sakila.film (film_id)`). `schemaDependencies` lists the schemas
the project refers to. msm reads their objects to check such foreign keys and
to show them on diagrams, and never creates them: something else deploys
those schemas. An entry has one of two forms:

- **A name** (`"sakila"`) is a **stored reference**. The project keeps the
  `CREATE` statements of that schema's tables, views and sequences in
  `development/references/<schema>.sql`: plain `CREATE` statements, never
  part of a release, an update script or a deployment. Write the file from a
  server with `msm.import_schema_reference`, and change it with
  `msm.set_schema_statements` or `msm.edit_schema`.
- **`{"schema": "sakila", "project": "../sakila.msm.project"}`** is a
  **linked project**: the schema is another MSM project, read from its folder
  as it is in development. msm never writes into that project from this one:
  a change to its objects is made in the linked project. An agent has no
  tool that links a project: the user does it in the MariaDB extension (Edit
  MSM Project, the Referenced Schemas tab, which an older extension lacks).

msm reads a referenced schema again by itself when its file or its linked
project changed. Referenced schemas need a MariaDB Shell newer than 26.12.1.
How to import a reference, change it, check it against the server and add
foreign keys into it is in `mariadb-schema-management-referenced-schemas`;
showing its tables on a diagram in `mariadb-schema-management-diagrams`; the
check for them before a deployment in `mariadb-schema-management-deploy`.

Versions use **semantic versioning** (`major.minor.patch`). The development file
carries the `_next` suffix (no version in the name); the version is stored in the
`msm_schema_version` view defined in section 910.

## The MSM section model (shared reference)

MSM scripts are plain SQL split into numbered sections, each starting with a
banner. **The section a statement lives in determines how the deployment script
treats it.** Always edit sections with
`msm.get_section_sql_content` / `msm.set_section_sql_content` (by
`file_path` + `section_id`) so the banners are never corrupted.

A banner has an exact shape, every line at column 0:

```sql
-- ##########################################################################
-- MSM Section 140: Non-idempotent Schema Objects
-- optional description lines, each "--" plus a blank (or "--" alone)
-- ##########################################################################
```

The first and last lines are `--`, a blank, and `#` only. The id is exactly three digits,
followed by `:`, a blank and the title. Anything else is no banner, and its lines
become part of the section above: an indented banner, a two- or four-digit id,
`140:Title` without the blank, or a stray line inside the banner (a blank line,
`--x`). msm reads CRLF scripts and writes LF. The full grammar is in msm's
`docs/script-format.md`, "Section banners".

When a script is edited by hand (a banner copied in, sections moved), msm
refuses it for two errors:

- **"MSM Section 140 appears twice, at lines X and Y."** Remove one of the two
  sections, or merge their bodies into one.
- **"MSM Section 150 comes before 140"**: ids must ascend in development
  scripts, version files and update scripts. Move the section into id order.
  Deployment scripts keep the template's order and are never edited by hand.

**Create / version script** (author with `-create`, evolve with `-develop`):

| Section | Contents |
| --- | --- |
| 010 | Server-variable save (provided) |
| 110 | `CREATE SCHEMA IF NOT EXISTS` (provided) |
| 120 | Version-creation indicator: `msm_schema_version` = `0,0,0` (provided) |
| 130 | Helper routines used during creation — names must start `msm_` |
| **140** | **Non-idempotent: `CREATE TABLE`, `CREATE SEQUENCE` + base-data `INSERT`s** |
| **150** | **Idempotent: VIEWs / PROCEDUREs / FUNCTIONs / TRIGGERs / EVENTs** — run in full on every deployment |
| 160 | Schema diagrams and metadata: the `msm_metadata` VIEW — **written by msm, never by hand** (see below) |
| 170 | Authorization: `CREATE ROLE IF NOT EXISTS` / `GRANT` — run in full on every deployment |
| 180 | Optional MariaDB REST Service endpoints (`CREATE OR REPLACE REST ...`) — run in full on every deployment; updates endpoints in place and keeps their ids, but never removes one (that is the update script's 280). Write it with `CREATE REST ...` and `DROP REST ...` statements sent to `msm.set_schema_statements` (see `-develop`) |
| 190 | Removal of the `msm_` helpers |
| 910 | Final schema version — set via `msm.set_development_version` |
| 920 | Server-variable restore (provided) |

**Update script** (fill during `-release`):

| Section | Contents |
| --- | --- |
| 010 / 220 | Server vars + update indicator `0,0,0` (provided) |
| 230 | Update helper routines (`msm_`) |
| **240** | **Non-idempotent changes + drops: `ALTER TABLE`, new tables/sequences, data backfill, and `DROP ... IF EXISTS` of every table / SEQUENCE / VIEW / TRIGGER / EVENT the new version no longer has** |
| **260** | **Removal of PROCEDUREs and FUNCTIONs: `DROP PROCEDURE/FUNCTION IF EXISTS`** of every routine the new version no longer has (a routine DROP fails inside 240, error 1357) |
| 270 | `REVOKE` / `DROP ROLE` only. New roles and grants go in the dev script's section 170 |
| 280 | Removal of REST Endpoints — **filled by `msm.prepare_release`**: `DROP REST ...` / `DROP REST SERVICE IF EXISTS` / `ALTER REST SERVICE ... REMOVE AUTH APP ... IF EXISTS` for what the previous release's 180 created and this one's does not. Review it; do not normally write it |
| 290 | Removal of the 230 update helpers — **nothing else** |
| 910 / 920 | New version + server-variable restore (provided) |

There is **no section 250**: new and changed VIEWs / routines / triggers /
events go in the dev script's section 150. Update scripts made by an older msm
still have a 250; it is ignored, leave it empty (and see `-release` for the
routine DROPs such scripts keep in 290).

**Idempotent vs. non-idempotent** — the core distinction:
- **Non-idempotent** (140 create / 240 update): `TABLE` structure and data —
  state that cannot be trivially re-run, so it is version-guarded. The
  deployment script runs 140 on a fresh install, or each 240 step in turn on an
  upgrade.
- **Idempotent** (150): everything else — always written with
  `CREATE OR REPLACE` / `DROP ... IF EXISTS` so re-running is safe. The
  deployment script runs the **target version's full section 150 on every
  deployment, after the table changes**, so the objects always end in the target
  state whatever version the server started from. They therefore never need
  per-version update statements — which is why update scripts have no section
  for them. Only a *removed* object needs a `DROP ... IF EXISTS`: in 240, or in
  260 for a procedure or function. Every update script's 260 runs on **every**
  deployment of a later version (fresh installs too), after the table changes
  and before the target's 150 re-creates every routine it has — so a routine
  removed in one release and added again later survives.
- **Authorization and REST work the same way:** the target's sections 170 and
  180 also run on every deployment (170 after the 270 steps), so new roles,
  grants and endpoints reach upgraded schemas through them. Removing an
  endpoint from 180 is enough: `msm.prepare_release` writes its drop into the
  update script's section 280. Section 270 is only
  for what 170 cannot express: `REVOKE` and `DROP ROLE`. Never `GRANT` in 270 —
  on an upgrade it runs before 170 creates a new role, and the deployment fails
  (error 1133, because the scripts set `NO_AUTO_CREATE_USER`).

**Schema diagrams (section 160).** The `msm_metadata` VIEW (`name`,
`format`, `document`) holds one row `schema_definition` (format `msm-schema/1`):
a snapshot of the schema objects the CREATE statements define, as the MariaDB SQL
language server (`mariadb-lsp`) outlines them; and one row per EER diagram
(format `msm-diagram/1`: layers, figures, connections). On a server, a
verified deployment adds a `deployment` row (format `msm-deployment/1`), the
fingerprint the drift check reads (see `-deploy`). **The CREATE statements
are the source of truth** — never edit section 160.
`msm.set_schema_statements` makes the snapshot
again (first, too, when the script was edited by hand), and so does
`msm.prepare_release`, which **fails without `mariadb-lsp`, or when a
statement of the development script cannot be parsed** (the snapshot would
miss its objects). The diagrams are made and changed with the diagram tools
(see `mariadb-schema-management-diagrams`), which make the snapshot again first where the script changed. Once
the VIEW is larger than the project's `maxInlineSectionSize` (default 16 KB, in
`msm.project.json`) msm keeps it in `development/sections/160_schema_diagrams.sql`,
included with SOURCE. (Servers deployed by an older msm have it as
`msm_schema_diagrams`; msm reads both.)

**Delimiter/placement rule** (why the split exists): in the generated deployment
script, sections **140, 240, 170, 270** become the *body of a stored procedure*
— write them as plain `;`-terminated statements, **no `DELIMITER`**, no `USE`
(qualify names with the schema), use dynamic SQL for conditional DDL. Sections
**130, 150, 160, 180, 230, 260, 280, 190, 290** are emitted at top level; use
`DELIMITER %%` for routine bodies.

## The `msm.*` MCP tools

An MCP server serves an agent these 18 `msm.*` tools:

- **Project:** `msm.create_project`, `msm.list_projects` (with each project's
  `development_version` and `last_released_version`),
  `msm.get_project_information` (the settings and every version:
  `currentDevelopmentVersion`, `lastReleasedVersion`, `releasedVersions`,
  `deploymentScriptVersions`, and the gaps that keep `msm.deploy_schema` from
  running, `missingDeploymentScripts` and `unreleasedDeploymentScripts`).
  `msm.import_workbench_model` creates a new project from a MySQL Workbench
  model (`.mwb`), with its EER diagrams.
- **Sections:** `msm.get_section_sql_content`, `msm.set_section_sql_content`.
- **Objects and REST (section 180):** `msm.set_schema_statements` takes
  plain SQL, one statement per item: `CREATE` or `DROP` of a table, sequence,
  view, procedure, function, trigger or event, and of a REST service, schema,
  view, procedure or function, mixed in one call and written all or nothing.
  A changed `CREATE TABLE` changes the table and keeps the `ALTER TABLE` for
  the next update script; a released `DROP` is kept for it too. Never use
  `msm.set_section_sql_content` for objects or REST items.
  `msm.edit_schema` changes part of an object by structured edits (one
  column's definition, a rename, a key or index) against the snapshot's
  `source_hash`. Both also change the objects of a stored reference (see
  "Referenced schemas").
- **Diagrams:** `msm.get_schema_diagrams` reads them (no arguments: the
  summary, each diagram's name and counts; `diagram=`: that diagram and the
  schema snapshot; `all_rows=True`: every row), each with its `hash`.
  `msm.edit_schema_diagram` changes them, with `action` `create`, `layout`,
  `edit` (move, resize and restyle figures, notes, layers, connections, by
  ops against the diagram's `hash`), `set`, `rename` or `remove`.
- **Versions:** `msm.set_development_version`; read them with
  `msm.get_project_information`.
- **Release:** `msm.prepare_release`, `msm.generate_deployment_script`.
- **Need an open `db.connect` connection** (served only with the `db` group):
  `msm.deploy_schema`, `msm.list_live_schema_objects`,
  `msm.import_live_schema`, `msm.import_schema_reference`.
  `msm.import_live_schema` starts a task: follow it
  with `task.get`, stop it with `task.cancel`.
  `msm.import_schema_reference` stores another schema's tables, sequences and
  views in the project as a stored reference. `msm.compare_schema` compares
  two versions of a schema and writes nothing: a schema on a server with what
  was deployed or with the project, two versions of the project (this pair
  needs no connection), or, with `reference=`, a referenced schema with the
  server.
- **MSM extensions:** `msm.list_extensions` and `msm.run_extension` run the
  functions installed shell plugins offer on a project (msm ships
  `msmCoreExt.generateAuditLogTriggers`, audit log triggers for the tables,
  `msmCoreExt.exportSchemaOverview`, a Markdown or HTML overview of the
  schema, and `msmCoreExt.colorFigures`, colours for figures on a diagram), only
  those the user allowed with `mcp setup --msmExtensions`; without one allowed
  the two tools are not served. Writing one is
  `mariadb-schema-management-extension`.

The other msm tools (project settings and the project list's management,
schema rename, section splitting, object templates, online
`ALTER TABLE` and its settings, the snapshot refresh
(`msm.update_schema_definition`), diagram pictures, the REST SDK)
serve the MariaDB VS Code extension and are not served to agents. Work on MSM
projects through the `msm.*` tools, never by running `mariadb-shell -- msm ...`
from a shell or by editing `msm.project.json` or section 160 by hand: the
shell commands skip the check on which projects the user lets LLMs work on,
and the tools keep the schema snapshot, the diagrams and the next update
script in step.

Every tool that reads the structure of the SQL — `msm.set_schema_statements`,
`msm.edit_schema`, the diagram tools, the live-schema and Workbench imports
and `msm.prepare_release` — needs the MariaDB SQL language server's binary
`mariadb-lsp`, installed with the MariaDB Shell; without it the call fails.

A request that begins with a line like `[MSM diagram "Orders" of
/path/shop.msm.project; selected: orders, customers]` comes from the MariaDB
VS Code extension: it names the project, the diagram and the figures the user
means by "this". Changing such a diagram ("move orders to the left", "put
these on a layer Sales") is covered in `mariadb-schema-management-diagrams`;
changing the schema that way ("make customers.email VARCHAR(320)") in
`mariadb-schema-management-develop`.

## Handing the project back: the review link

After you have created or changed an MSM project with the `msm.*` tools, end
your answer, after the summary of what you built, with a link the user can
click to review it in the MariaDB extension. The link adds the project to the
extension's MSM Projects view (a listed project keeps its place) and opens the
named schema diagram. It runs nothing else, so offer it every time.

Write it **always as a Markdown link, never a bare URL**, exactly in this form:

```text
[Open <diagram> of <schema> in MariaDB](vscode://mariadb.mariadb-shell/msm/openDiagram?project=<P>&diagram=<D>)
```

- The scheme is always `vscode://`, whatever the editor. The authority is
  exactly `mariadb.mariadb-shell` (lowercase) and the path exactly
  `/msm/openDiagram`.
- `<schema>` in the link text is the project's `schemaName`.
- `P` is the **absolute** path of the `<schema>.msm.project` folder (the one
  holding `msm.project.json`), percent-encoded whole as `encodeURIComponent`
  does: `/` → `%2F`, space → `%20`; on Windows also `:` → `%3A` and `\` → `%5C`.
- `D` is the diagram's name as `msm.get_schema_diagrams` lists it, encoded the
  same way.
- Give one link for each diagram you created or changed. A new project gets
  its diagram before the link (see `mariadb-schema-management-create`, step
  4). Give one link without `&diagram=...` only when no diagram was created or
  changed, for example because the user did not want one. That link adds the
  project to the MSM Projects view. It then opens the project's only diagram,
  lets the user pick one of several, or, when there is none, offers to create
  one. Describe it that way, not as only adding the project.
- Use no parameters other than `project` and `diagram`.

Example, for the diagram `Main Diagram` of the `shop` project in
`/Users/me/work/shop.msm.project`:

```markdown
[Open Main Diagram of shop in MariaDB](vscode://mariadb.mariadb-shell/msm/openDiagram?project=%2FUsers%2Fme%2Fwork%2Fshop.msm.project&diagram=Main%20Diagram)
```

and, for the project alone:

```markdown
[Open the shop MSM project in MariaDB](vscode://mariadb.mariadb-shell/msm/openDiagram?project=%2FUsers%2Fme%2Fwork%2Fshop.msm.project)
```

Describe the link only as a way to review the project in the MariaDB
extension. The first click may show an editor prompt asking to allow the
MariaDB extension to open the URI, and an older extension ignores the link.

## Table design defaults

Unless the user specifies otherwise, use MariaDB's native
`UUID NOT NULL DEFAULT UUID_v7()` for surrogate primary keys on
new tables likely to be exposed to client applications.

Use `UUID` for corresponding foreign-key columns. Preserve appropriate
natural and composite primary keys, especially on junction tables.

Do not change an existing table's primary-key strategy unless requested.

## See Also

- `mariadb-schema-management-create` — scaffold or import the project (from a server or a Workbench model) and author the initial schema.
- `mariadb-schema-management-develop` — evolve `_next.sql` for the next version, incl. REST endpoints and SOURCE breakout files.
- `mariadb-schema-management-diagrams` — create, lay out and edit the schema diagrams; requests from a diagram open in the MariaDB extension.
- `mariadb-schema-management-referenced-schemas` — other schemas' tables the project's foreign keys and diagrams need.
- `mariadb-schema-management-release` — prepare a release, fill the update script, generate the deployment script.
- `mariadb-schema-management-deploy` — create or upgrade a schema on a live server.
- `mariadb-schema-management-extension` — run, write, test and publish MSM extensions (shell plugins that generate SQL into a project).
- `mariadb-schema-create-script` — the standalone (non-MSM) single create script.
