---
name: mariadb-schema-management-create
description: "Scaffold a MariaDB Schema Management (MSM) project and author the initial schema in the development folder — create the project with msm.create_project, import it from a schema on a live server (msm.import_live_schema), or migrate a MySQL Workbench model (.mwb) with its EER diagrams (msm.import_workbench_model), write the first version's tables, objects and grants into the MSM sections of <schema>_next.sql with msm.set_schema_statements and by section, add a laid-out schema diagram of all objects, and end with a link that opens the project and its diagram in the MariaDB extension. Use when starting a new versioned/maintainable MariaDB schema, creating an MSM schema project, bringing an existing schema under MSM, migrating from MySQL Workbench, or authoring the initial development script. Read mariadb-schema-management first for the section model."
---

# MSM — Creating the Initial Schema

This is step 1 of the MSM lifecycle (see `mariadb-schema-management` for the
overview and the full section model). Here you scaffold the project and author
the **first** version of the schema in the development folder. Driven by the
`msm.*` tools of the `mariadb-shell` MCP server. Assume MariaDB 11.8.

## 1. Scaffold the project

Pick the starting point by what the user has:

- a MySQL Workbench model (a `.mwb` file, "migrate from MySQL Workbench") →
  `msm.import_workbench_model` (see "From a MySQL Workbench model" below);
- a schema on a live server → `msm.import_live_schema`;
- nothing yet, starting from scratch → `msm.create_project`.

```text
msm.create_project(
    schema_name="notes-app",
    target_path="<parent dir>",
    copyright_holder="...",   # optional, written into notices as given
    license="MIT",            # optional: GPL-2.0 | MIT | BSD | None
    year_of_creation="2024",  # optional; defaults to the current year
)
```

This creates `<schema>.msm.project/` with `msm.project.json`, the
`development/<schema>_next.sql` working script (initial development version
`0.0.1`), and the empty `releases/{versions,updates,deployment}/` folders, and
adds the project to the project list (`msm.list_projects`). Several holders go
in `copyrights=[{holder, yearOfCreation, yearOfLastUpdate, tracksUpdates}]`
instead of `copyright_holder`. `msm.get_project_information` returns the schema
name, versions, paths and settings. Settings (a `CUSTOM` license,
`maxInlineSectionSize`, ...) are changed later in the MariaDB extension, never
by editing `msm.project.json`.

### Or import an existing schema

Both imports create a **new** project (like `msm.create_project`, same
`target_path`, copyright and license arguments), write the CREATE statements
into their sections (breakout files where a section is large) and make the
schema snapshot, so they need `mariadb-lsp`: without it the import is refused
before any folder is created. There is no import into an existing project.

#### From a schema on a server

Needs a `db.connect` connection.

1. `msm.list_live_schema_objects(connection_id, schema)` lists the tables
   (with their triggers), views (with `reads`: what each view reads),
   procedures, functions, triggers, events and sequences, plus
   `schema_version` (the version msm deployed there, or null).
2. `msm.import_live_schema(connection_id, schema, target_path,
   objects=None)` imports all, or only the names in `objects` (`{tables,
   views, procedures, functions, triggers, events, sequences: [names]}`; a
   kind left out imports none; without `triggers` the selected tables bring
   theirs). It starts a task: follow it with `task.get`; a `task.cancel`
   leaves no project behind. Anything that would refuse the import (target
   path, selection, license, missing `mariadb-lsp`) refuses the call itself.

DEFINER clauses, the schema's own name and `AUTO_INCREMENT=N` are removed,
so the project deploys under any name. **Not imported:** data, users, roles,
grants and msm's own `msm_*` objects; add base data and authorization by
hand. A foreign key to a table left out is dropped with a warning; a view
reading an object left out gets a warning too. Refused: two names that differ
only in case (tables, views and sequences share one namespace), and any
selected view when the `mariadb-lsp` found cannot tell what views read (then
every view's `reads` is null). The
server's schema is not changed, and `msm.deploy_schema` refuses an existing
schema msm does not manage (no `msm_schema_version` view).

#### From a MySQL Workbench model

```text
msm.import_workbench_model(
    model_path="<path>/shop.mwb",
    target_path="<parent dir>",   # the project folder is named after the model's schema
    schema=None,                  # needed when the model has several schemas
    copyright_holder="...",       # and copyrights, license, year_of_creation,
)                                 # overwrite_existing, enforce_target_path as for msm.create_project
```

`model_path` and `target_path` must lie within the allowed paths, or the user
is asked, as for `msm.create_project`. It runs in one call (no task) and
needs no server connection. What lands where:

- **140:** tables, foreign keys and the model's rows as `INSERT`s. A foreign
  key that closes a cycle goes into `140-20` as `ALTER TABLE ... ADD
  CONSTRAINT`.
- **150:** views, routines, triggers and events, made idempotent.
- **170:** roles and their `GRANT`s.
- User-defined types are replaced by their SQL definition.
- The schema snapshot is made from that SQL, then the model's **EER
  diagrams** are added: tables, views, routine groups, notes and images, with
  their connections. Each diagram gets `showIndexes` true and the model's
  page settings; a paper size msm doesn't know gives a warning, and those
  diagrams get A4 portrait pages.
- Scripts attached to the model are **never imported**; they are listed in
  `scripts_not_imported`.

The answer has `project_path`, `schema`, the counts of `tables`, `views`,
`routines`, `triggers`, `events`, `roles` and `inserted_rows`, `diagrams`
(their names), `scripts_not_imported`, `warnings` and `files`. The project is
added to the project list (`msm.list_projects`).

**Review `warnings` and `scripts_not_imported` with the user** before going
on. They name what was left out and may need porting by hand:

- a foreign key to a table of another schema (or one the model lacks), rows
  of no table, partitioning, and objects without SQL or whose SQL is not a
  `CREATE` msm can place;
- diagram figures that show nothing of the imported schema;
- an image larger than 512 KB, or past 4 MB of pictures in one diagram: it is
  left out, as pictures are embedded in the `msm_metadata` VIEW that gets deployed;
- each attached script: read it with the user and port what it does (seed
  data, grants, helper routines) into the right section, or drop it.

Then check the imported SQL is valid MariaDB: Workbench models are written
for MySQL (see `mysql-to-mariadb`), and fix any statement through
`msm.set_schema_statements`.

Do **not** add the standalone "Start Block" from `mariadb-schema-create-script`
here — sections 010/920 already save and restore the server variables.

## 2. Author the schema into the right sections

Edit `development/<schema>_next.sql` by section, using
`msm.set_section_sql_content(file_path, section_id, sql_content)` (and
`msm.get_section_sql_content` to read one) so the section banners stay
intact (it replaces the whole body, so the template's commented-out examples
go with it). Put each kind of object in the section that matches how MSM
deploys it:

- **Section 140 — tables, sequences and base data (non-idempotent).**
  `CREATE TABLE`, `CREATE SEQUENCE` and standard seed `INSERT`s only. This becomes a stored-procedure body in the
  deployment script, so write plain `;`-terminated statements with **no
  `DELIMITER`**.

  Unless told otherwise, use the MariaDB native UUID datatype for primary key columns for tables that will most likely be exposed directly to client applications. This is done in order to prevent enumeration attacks, hide business intelligence and prevent information leakage about record creation order.

  > **Important**: For UUIDs always use the native MariaDB UUID datatype, usage: `UUID NOT NULL DEFAULT UUID_v7()`. Never use `CHAR(36)`.

  ```sql
  CREATE TABLE `notes-app`.`note`(
      `id` UUID NOT NULL DEFAULT UUID_v7() PRIMARY KEY,
      `title` VARCHAR(255) NOT NULL,
      `body` MEDIUMTEXT
  );

  INSERT INTO `notes-app`.`note`(`title`) VALUES ('Welcome');
  ```

- **Section 150 — all other objects (idempotent).** VIEWs, PROCEDUREs,
  FUNCTIONs, TRIGGERs, EVENTs. This is emitted at top level with `DELIMITER %%`;
  every object must be safe to re-run, so use `CREATE OR REPLACE` or an explicit
  `DROP ... IF EXISTS` first. Create routines before views: a `CREATE VIEW`
  that calls a function not created yet fails (error 1305), while routine,
  trigger and event bodies are not checked at `CREATE`. A view on another view
  comes after it.

  ```sql
  DELIMITER %%

  DROP PROCEDURE IF EXISTS `notes-app`.`add_note`%%
  CREATE PROCEDURE `notes-app`.`add_note`(IN t VARCHAR(255))
  BEGIN
      INSERT INTO `notes-app`.`note`(`title`) VALUES (t);
  END%%

  CREATE OR REPLACE SQL SECURITY INVOKER VIEW `notes-app`.`note_titles` AS
      SELECT `id`, `title` FROM `notes-app`.`note`%%

  DELIMITER ;
  ```

- **Section 170 — authorization.** `CREATE ROLE IF NOT EXISTS` and `GRANT`.
  Also a stored-procedure body → plain `;`-terminated statements, no
  `DELIMITER`. It runs in full on every deployment, upgrades included, so it
  must be re-runnable; create every role before granting to it — a `GRANT` to a
  missing role fails the deployment (error 1133).
- **Section 180 — optional REST endpoints** (see `mariadb-rest-service-create`).
  Write them with `msm.set_schema_statements`, not by section: msm places each
  `CREATE REST ...` and writes it as `CREATE OR REPLACE`, which updates an
  endpoint in place and keeps its id on every deployment. To remove one, send
  its `DROP REST ...` the same way: on upgrades msm drops it (`msm.prepare_release`
  writes the drop into the update script's section 280). See
  `mariadb-schema-management-develop`. The server needs the REST metadata
  schema, and only MariaDB Shell (`msm.deploy_schema`) can run these
  statements.
- **Sections 130 / 190 — creation helpers.** Optional routines whose names must
  start `msm_`, defined in 130 and dropped in 190; use them for logic needed only while building the schema.

Instead of writing sections 140 and 150 by hand, prefer
`msm.set_schema_statements`: it takes the CREATE statements of tables,
sequences, views, routines, triggers and events and puts each in the right
section, in the form that section needs. Later changes to a table go through
it too, so that the update script gets its `ALTER TABLE` once the project has
a release. See `mariadb-schema-management-develop`.

## 3. Set the initial version

The version lives in section 910 (the `msm_schema_version` view). Set it with:

```text
msm.set_development_version(version="0.1.0")
```

Use whatever development version you intend to release first; MSM starts a fresh project at `0.0.1`.

## 4. Add a schema diagram

Once the schema is written, give the project a diagram that shows it, unless
the user said they don't want one. Put **every** object of the schema on it:
the tables, and the views, sequences, routines and events by name (the
schema snapshot lists them: read it with
`msm.get_schema_diagrams(all_rows=True)` while the project has no diagram):

```text
msm.edit_schema_diagram(
    action="create",
    diagram="Main Diagram",
    views=["note_titles"],          # all views
    sequences=[...],                # all sequences
    routines=["add_note"],          # all procedures and functions
    events=[...],                   # all events
)                                   # tables: all by default
```

`action="create"` places the figures and runs the automatic layout in the
same call: tables in layers along their foreign keys, with every
foreign key drawn, and the views, sequences and the routine and event groups
below them. If objects were left out or added afterwards, add them with
`msm.edit_schema_diagram(action="layout", diagram=, tables=, views=,
sequences=, routines=, events=)`, which lays out the new figures. Call it with `keep_placed=False` to
lay the whole diagram out again. Moving figures, layers, notes and page
settings later are in `mariadb-schema-management-diagrams`.

- A project imported from a server has no diagram: create one as above.
- Tables of another schema that the project's foreign keys point at are not
  the project's own: they are shown only when named in `referenced=` (see
  `mariadb-schema-management-diagrams`, and for the reference itself
  `mariadb-schema-management-referenced-schemas`).
- A project imported from a Workbench model has the model's diagrams. Read
  them with `msm.get_schema_diagrams()` and don't create another; a model
  without diagrams gets one as above.

## 5. Hand the project back

End the answer, after the summary of what you built, with the review link of
`mariadb-schema-management` ("Handing the project back"):

- with a diagram: one link that opens the project and that diagram;
- without one (the user did not want a diagram): one link without
  `&diagram=...`. Describe it as adding the project to the MSM Projects
  view, and say that it may offer to create a diagram.

## Guidelines

- Follow the table-design defaults in mariadb-schema-management when adding tables.
- Only tables, sequences and data go in 140; **everything else** goes in 150 — mixing them
  breaks the deployment script's create/upgrade split.
- Idempotent objects (150) must use `CREATE OR REPLACE` / `DROP IF EXISTS`.
- Keep object definitions grouped and commented; once the file grows, split
  sections into SOURCE breakout files (see
  `mariadb-schema-management-develop`).
- Don't finish without the diagram (step 4) and the review link (step 5).
- When the first version is ready, prepare a release
  (`mariadb-schema-management-release`).

## See Also

- `mariadb-schema-management` — lifecycle overview and full section model.
- `mariadb-schema-management-develop` — evolving the schema and SOURCE breakout files.
- `mariadb-schema-management-diagrams` — changing the diagram afterwards.
- `mariadb-schema-management-referenced-schemas` — foreign keys into other schemas.
- `mariadb-schema-management-release` — preparing the first release.
- `mariadb-create-table`, `mariadb-create-view`, `mariadb-create-procedure`, `mariadb-create-function`, `mariadb-grant` — the underlying DDL.
