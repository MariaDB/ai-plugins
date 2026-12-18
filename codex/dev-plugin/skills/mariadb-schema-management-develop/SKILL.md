---
name: mariadb-schema-management-develop
description: "Develop the next version of a MariaDB Schema Management (MSM) schema in development/<schema>_next.sql: add, change and drop tables, views, routines, triggers, events, sequences and REST endpoints with CREATE and DROP statements sent to msm.set_schema_statements (a changed CREATE TABLE becomes the next update script's ALTER TABLE), change one column, key or name with msm.edit_schema, reference another schema's tables (msm.import_schema_reference), create, lay out and edit schema diagrams with msm.edit_schema_diagram, edit data and grants by section, and keep large sections in SOURCE-included files under development/sections/. Use when evolving an existing MSM schema, editing the _next.sql script, adding, renaming, changing or dropping tables, columns, keys or other schema objects, adding a foreign key into another schema, working on an MSM schema diagram (\"move orders to the left\", \"put these on a layer\"), or splitting a growing script. Read mariadb-schema-management first for the section model."
---

# MSM — Developing the Next Version

After a release, `prepare_release` has already bumped the development version and
you continue editing `development/<schema>_next.sql` toward the next release.
This skill covers changing the schema and its REST endpoints with
`msm.set_schema_statements`, schema diagrams, editing the other
sections, and the **SOURCE breakout** files that keep the script maintainable. See
`mariadb-schema-management` for the section model. Assume MariaDB 11.8.

## Requests from the MariaDB extension

The MariaDB VS Code extension follows the project's files and redraws a
diagram when they change, so the `msm.*` tools are all a request about an open
diagram needs. A request may begin with a line like this, which the extension's
agent integration adds:

```text
[MSM diagram "Orders" of /path/shop.msm.project; selected: orders, customers]
```

It names the project folder (pass it as `schema_project_path`), the diagram
(`diagram=`), and the figures the user has selected, which are what "this",
"these" or "them" mean in the request. The selected names are figure names as
`msm.edit_schema_diagram(action="edit")` takes them: tables, views and
sequences by their object's name (`schema.name` for an object of a referenced
schema). Without such a line, find the project with
`msm.list_projects` and the diagram with `msm.get_schema_diagrams()`, and ask
when more than one fits.

## Iterating on `_next.sql`

Change schema objects and REST endpoints with `msm.set_schema_statements`,
which places the statements itself: send a `CREATE` to add, replace or change
a table, sequence, view, routine, trigger, event or REST item, and a `DROP` to
remove one. Edit the rest by section, with `msm.get_section_sql_content` /
`msm.set_section_sql_content`:

- **Tables and sequences** → `msm.set_schema_statements` (it writes section
  140). Base data (`INSERT`s) → section 140 by hand.
- **One column, key, index or name** ("make `customers.email`
  `VARCHAR(320)`", "rename `orders.date` to `ordered_at`") →
  `msm.edit_schema`, which changes just that, without the whole `CREATE
  TABLE` (see "Small changes: `msm.edit_schema`").
- **Views, routines, triggers, events** → `msm.set_schema_statements` (it
  writes section 150 in the form that runs again). The target's section 150
  runs in full on every deployment, so upgraded schemas get them too.
- **Grants/roles** → section 170 (`CREATE ROLE IF NOT EXISTS`, then `GRANT`);
  it also runs on every deployment. Revoking a privilege additionally needs a
  `REVOKE` in the update script's section 270.
- **REST endpoints** → `msm.set_schema_statements` too, which writes section
  180 (see "REST endpoints in an MSM project").
- **Diagrams** → section 160 is written by msm only, through the diagram tools
  (see "Schema diagrams"); never edit it.
- **Tables of another schema** the project's foreign keys point at, or its
  diagrams show → a referenced schema (see "Other schemas' objects"); never
  create them in sections 140 or 150.

The development file always describes the **full, current** schema (not a diff) —
it is the source for the next version snapshot. The *migration* from the
previous version is kept separately: what `msm.set_schema_statements` changes
after the first release is kept for the next
update script, and the rest is written when you prepare the release (see
`mariadb-schema-management-release`).

Keep the development version in section 910 current with
`msm.set_development_version` as the target version firms up.

## Changing the schema: `msm.set_schema_statements`

Send plain SQL, one statement per list item: the `CREATE` of each object as it
should be, and a `DROP` for each object to remove. msm decides where each goes,
in what form, and what an upgrade needs:

```text
msm.set_schema_statements(
    statements=[
        "CREATE TABLE note (id UUID NOT NULL DEFAULT UUID_v7() PRIMARY KEY, headline VARCHAR(255) NOT NULL, body MEDIUMTEXT, author_id INT UNSIGNED NULL, CONSTRAINT fk_note_author FOREIGN KEY (author_id) REFERENCES author (id)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4",
        "CREATE TABLE author (id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100) NOT NULL) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4",
        "CREATE VIEW note_titles AS SELECT id, headline FROM note",
        "DROP VIEW old_note_list",
    ],
    renames={"note": {"title": "headline"}},     # note.title is now headline
    expect=[{"kind": "table", "name": "note"},   # optional guard
            {"kind": "table", "name": "author"},
            {"kind": "view", "name": "note_titles"},
            None],                               # None for a DROP
)
```

- One statement per list item, plain SQL, without `DELIMITER` lines: `CREATE`
  or `DROP` of a table, sequence, view, procedure, function, trigger or event,
  **named without its schema**, and `CREATE` or `DROP` of a REST service,
  schema, view, procedure or function (see "REST endpoints in an MSM
  project"). Schema objects and REST items can be mixed in one call. A table,
  sequence or view named **with** the schema of a stored reference (`CREATE
  TABLE sakila.film ...`) goes into that reference's file instead (see "Other
  schemas' objects").
- **Never `ALTER` or `RENAME`**: both are refused. To change a table, send its
  whole new `CREATE TABLE`.
- **A new object is added**: a table or sequence to section 140, the others to
  150 in the form that runs again.
- **A view, routine, trigger or event the project has is replaced** where it
  stands (no update-script statement: 150 runs in full on every deployment).
  An unchanged definition is left alone (`changed: false`).
- **A table the project has is changed to the definition given.** Its columns,
  keys, checks and options change where the script defines them, and once the
  project has a release, the `ALTER TABLE` a deployed server needs is kept for
  the next update script. This is the way to change a table: a hand edit of
  section 140 after a release changes the script but keeps no `ALTER`, so
  upgraded servers would never get the change.
  - **Send the complete definition**, every column, key, check and option, as
    a `CREATE TABLE`: what it leaves out is dropped. Read the table first with
    `msm.get_section_sql_content(file_path, "140")` (or its breakout file).
  - **Table options** (`ENGINE`, `DEFAULT CHARSET`, `COLLATE`, `COMMENT`, ...)
    must be given as the project has them: an option left out is removed.
    `AUTO_INCREMENT=n` is the exception; it is kept.
  - **Renaming a column**: name it in `renames={table: {old: new}}`, which
    keeps its data. Without it, the old column is dropped with its data and a
    new, empty one is added.
  - **A possible rename is refused.** When a dropped column and an added column
    are alike apart from the name, the call is refused and nothing is written.
    Send it again with `renames` when it is a rename, or with
    `dropped_columns={table: [column]}` when dropping the column and its data
    is meant. Ask the user when you can't tell.
- **A sequence the project has is refused.** Either send `DROP SEQUENCE s`
  in one call and its new `CREATE SEQUENCE` in the next (after a release
  the update script then drops and re-creates it, so deployed servers restart
  it from its `START`; the drop is refused while a table uses it), or, to keep
  its current value, change it by hand in section 140 and write an `ALTER
  SEQUENCE` into the update script at release time (see
  `mariadb-schema-management-release`).
- `expect` (`{kind, name, table?, schema?}` per statement, `table` for a
  trigger, `schema` for an object of a stored reference)
  refuses a statement that creates another object, before anything is written.
- All statements are one edit: everything is written, or nothing. A refusal
  names the statement ("Statement 2 ..."): fix that one and send them all
  again. The answer has `statements`, one entry per statement in order, each
  with its `action`: `added`, `replaced`, `unchanged`, `dropped`, or `skipped`
  (a `DROP ... IF EXISTS` of something the project lacks). It also has `files`
  (written), `migration` (the statements kept for the next update script),
  `migration_file` and `notes`. Check every note (`still-referenced`,
  `no-migration`, ...).
- `base_hash` is optional: leave it out. msm works on the project as it is, and
  makes the schema snapshot again first when the script was edited by hand.
- It needs a current `mariadb-lsp` (it refuses an older one, saying to update
  it or the MariaDB Shell).

### Dropping an object

Send its `DROP` to `msm.set_schema_statements`: `DROP TABLE t`, `DROP VIEW v`,
`DROP PROCEDURE p`, `DROP FUNCTION f`, `DROP TRIGGER tr`, `DROP EVENT e`,
`DROP SEQUENCE s`. `DROP TABLE t, u` drops both, and `IF EXISTS` skips one the
project lacks (its action is `skipped`) instead of refusing the call. msm
removes the object's statements from `_next.sql` and the breakout files; after
the first release its `DROP` is kept for the next update script automatically.
A `DROP` is refused for an object another one needs (a table a foreign key
references, a sequence a table uses, a trigger another one `FOLLOWS` or
`PRECEDES`): drop or change that one first.

### What the kept migration covers

After the first release, the migration statements of each call are kept in
the pending update script `development/<schema>_update_next.sql`, each under a
`-- msm.editSchema: ...` comment: table changes and the `DROP`s of tables,
sequences, views, triggers and events for section 240, routine `DROP`s for
260. A new or replaced view, routine, trigger or event needs none, since 150
creates it. The next `prepare_release` moves them into the new update script
(see `mariadb-schema-management-release`).

They take the schema along, not its data: a `NOT NULL` column added to a table
with rows gets the type's default (`0` for a number), not a valid reference,
so a backfill has to run before a foreign key on it. Changes you make by hand
(base data, a changed sequence, an edit of section 140) are not kept: their
migration is still yours to write at release time.

## Small changes: `msm.edit_schema`

`msm.edit_schema` changes objects by structured edits instead of SQL: one
column's type, a rename, a key or index, a table option. It is the shorter way
for a change to part of a table, since `msm.set_schema_statements` needs the
table's whole `CREATE TABLE`. It writes the same places and, after a release,
keeps the same migration statements for the next update script. Renames keep
the data, and diagrams follow renamed objects.

1. Read `msm.get_schema_diagrams()` (the summary). Its
   `schema_definition.source_hash` is the `base_hash` the call needs.
2. For a change to an existing column, read the column as the snapshot has it:
   `msm.get_schema_diagrams(diagram=)` returns the snapshot as the
   `schema_definition` row; its `document.tables[].columns[]` are the columns.
3. Send the edits, applied in order (a later edit uses the names an earlier
   one gave), all or nothing:

   ```text
   msm.edit_schema(
       schema_project_path="/path/shop.msm.project",
       base_hash="<schema_definition.source_hash>",
       edits=[
           {"op": "modify_column", "table": "customers", "column": "email",
            "new_column": {"name": "email", "type": "VARCHAR(320)",
                           "nullable": False}},
           {"op": "rename_column", "table": "orders", "column": "date",
            "new_name": "ordered_at"},
       ],
   )
   ```

- `modify_column`'s `new_column` is the **whole** column, as the snapshot
  has it, with the change made: a member left out takes its default, so a
  column sent with only its new type loses its `NOT NULL`, default and
  comment. Copy the snapshot's column and change what the user asked for.
- The ops: `rename_table` (`table`, `new_name`), `rename_view`,
  `rename_column` (`table`, `column`, `new_name`), `rename_routine`
  (`routine`, `new_name`, `kind`), `add_table` (`table`), `drop_table`,
  `add_column` (`table`, `column`, `after` or `first`), `modify_column`
  (`table`, `column`, `new_column`), `drop_column` (`table`, `column`),
  `set_table_options` (`table`, `options`; `null` removes one), `add_index`
  (`table`, `index`), `drop_index` (`table`, and `name`, or `kind`
  `"primary"`, or `columns`), `set_primary_key` (`table`, `columns`),
  `add_foreign_key` (`table`, `foreign_key`), `drop_foreign_key` (`table`,
  and `name` or `columns`), and add, replace, rename and drop ops for views,
  routines, triggers, events and sequences. `kind` (`"procedure"` or
  `"function"`) is needed only when both kinds have the name. Objects are
  given in the snapshot's shape.
- msm picks where the statements go; an edit gives no position or form.
- A stale `base_hash` is refused because the script changed since the
  snapshot was made: read the summary again, redo the edits against the new
  snapshot and send them again.
- The answer has `rows` (the snapshot and diagrams afterwards, with the new
  `source_hash` for a next call), `files`, `migration`, `migration_file` and
  `notes` to check (`still-referenced`, `no-migration`, `name-in-string`, ...).
- To add a new object, or to change many parts of a table at once, plain SQL
  through `msm.set_schema_statements` is usually simpler.

## Other schemas' objects: referenced schemas

A project manages one schema. When its tables need foreign keys to tables of
another schema (`REFERENCES sakila.film (film_id)`), or its diagrams should
show them, the project **refers** to that schema: `schemaDependencies` in
`msm.project.json` lists it (read the setting with
`msm.get_project_information`). msm reads a referenced schema's objects and
never creates them: its statements are in no release, update script or
deployment. Never write another schema's `CREATE TABLE` into section 140.
This needs a MariaDB Shell newer than 26.12.1.

An entry of `schemaDependencies` has one of two forms, and which one decides
where a change is made:

| Entry | Kind | The objects are | Change them |
| --- | --- | --- | --- |
| `"sakila"` | stored reference | plain `CREATE` statements in `development/references/sakila.sql` | in this project, with the tools below |
| `{"schema": "sakila", "project": "../sakila.msm.project"}` | linked project | that MSM project's development state, read from its folder | in the linked project; msm never writes into it from here |

### Importing a stored reference

With a `db.connect` connection to a server that has the schema:

```text
msm.import_schema_reference(
    connection_id=conn,
    schema="sakila",
    objects={"tables": ["film", "language"]},   # optional
    schema_project_path="/path/shop.msm.project",
)
```

- It stores the schema's tables, sequences and views as `CREATE` statements
  in `development/references/<schema>.sql`. `DEFINER` clauses, the schema's
  own name and `AUTO_INCREMENT` counters are left out, and so are foreign
  keys to tables the reference does not hold.
- `objects` is `{tables, sequences, views: [names]}`; a kind left out stores
  none of it. Without `objects`, a new reference gets every table and
  sequence, and an existing one the objects it holds already.
- **The whole file is written again**, so a second call refreshes the
  reference from the server, and changes made to the file since are gone.
  To add one table to a reference, name the ones it has too.
- The schema is added to `schemaDependencies` when it is not there yet, so
  no settings change is needed first.
- Refused: the project's own schema, and a schema the project links to
  another project.
- The answer has `schema`, `file`, `dependency_added`, the numbers of
  `tables`, `sequences` and `views` stored, `files` and `warnings`. Tell the
  user about the warnings.

### Changing a stored reference

Without a server, or to change what was imported, write the reference's
objects with the tools that change the project's own:

- **`msm.set_schema_statements`**: a `CREATE` or `DROP` of a table, sequence
  or view **qualified with the reference's schema** goes into its file. One
  call may mix them with the project's own statements:

  ```text
  msm.set_schema_statements(
      statements=[
          "CREATE TABLE sakila.language (language_id TINYINT UNSIGNED NOT NULL PRIMARY KEY, name CHAR(20) NOT NULL) ENGINE=InnoDB",
          "DROP TABLE sakila.film_text",
      ],
  )
  ```

  The schema has to be in `schemaDependencies` already: a statement
  qualified with a schema the project does not refer to is refused.
- **`msm.edit_schema(..., schema="sakila")`**: structured edits of the
  reference's tables, sequences and views. Its `base_hash` is the
  `source_hash` of that schema's entry in the snapshot's
  `referenced_schemas` (read the `schema_definition` row with
  `msm.get_schema_diagrams(diagram=)` or `all_rows=True`), not the
  snapshot's own.

For both:

- **No migration is written.** Nothing is kept for an update script, as the
  project never deploys these objects.
- **Tables, sequences and views only.** Routines, triggers and events are
  refused in a reference.
- **A reference keeps foreign keys between its own tables only**: a key from
  a reference's table into a third schema is refused.
- A table or column that one of the project's own foreign keys points at is
  not renamed or dropped: change or drop that key first.
- In the answer, the `statements` entries of a reference's objects carry
  their `schema`.

### Does a reference still match the server?

`msm.compare_schema` with `reference=` compares a referenced schema's
development state with the schema of that name on a server, and writes
nothing:

```text
msm.compare_schema(
    connection_id=conn,
    reference="sakila",
    schema_project_path="/path/shop.msm.project",
)
```

- `reference` is a name of `schemaDependencies`. `expected` is then
  `development` and `actual` `live` (the defaults; nothing else is taken),
  `schema` defaults to the reference's name, and `substitutions` is refused.
- **A stored reference is compared on the objects it holds only**, so a
  table the server has and the reference never stored is no difference.
  Where it differs, a warning says to import it again
  (`msm.import_schema_reference`, which overwrites the file: ask first when
  the user changed it by hand).
- **A linked project is compared with all its objects.** A difference there
  is that project's drift: don't change it from here.
- The answer has `equal`, `diff` (per kind `added`, `dropped`, `changed`),
  `uncertain`, `warnings`, `reference` (`name`, `origin`, `project`) and
  `source_hash` (the reference file's hash, or the linked project's
  development hash).

### A linked project's schema

A change to a linked schema is refused, with `msm.import_schema_reference`,
`msm.edit_schema(schema=)` and qualified statements alike:

```text
The schema `sakila` is kept in the linked project `/path/sakila.msm.project`; change it there.
```

Make the change in that project instead: call the same tool with the linked
project's path as `schema_project_path` and the statement unqualified, as a
change to that project's own schema (it has its own releases and update
scripts). Tell the user that the change went into the other project. An agent
has no tool that links a project or removes a referenced schema: when the
user asks for that, say that it is done in the MariaDB extension, in Edit MSM
Project on the Referenced Schemas tab (Link Project..., Add Stored Reference,
Remove; an older extension lacks the tab), and give the review link.

### Foreign keys into a referenced schema

A table of the project may have a foreign key into a schema the project
refers to, stored or linked. Write the target with its schema, through
`msm.set_schema_statements` (in the table's `CREATE TABLE`) or
`msm.edit_schema` (`add_foreign_key`, `add_table`):

```text
msm.set_schema_statements(
    statements=[
        "CREATE TABLE rental_note (id UUID NOT NULL DEFAULT UUID_v7() PRIMARY KEY, film_id SMALLINT UNSIGNED NOT NULL, note TEXT, CONSTRAINT fk_rental_note_film FOREIGN KEY (film_id) REFERENCES sakila.film (film_id)) ENGINE=InnoDB",
    ],
)
```

msm checks the target's table and columns against the referenced schema's
objects. The refusals, and what to do:

| Refusal | Do this |
| --- | --- |
| "... a schema the project does not refer to: add `sakila` to the project's schemaDependencies setting ..." | Import the schema with `msm.import_schema_reference` (it adds the setting), then send the change again. Without a server that has it, ask the user to add the schema in the MariaDB extension (Edit MSM Project, Referenced Schemas, Add Stored Reference), then write the tables the key needs with qualified `CREATE TABLE sakila.film ...` statements |
| "... cannot look up the tables of another schema ... Update mariadb-lsp, or the MariaDB Shell ..." | The `mariadb-lsp` found is too old for keys into other schemas. Tell the user to update the MariaDB Shell, which comes with it; don't work around it by hand-editing section 140 |
| `unknown-object` (there is no table, or no column, to reference) | The referenced schema's objects lack the target. For a stored reference, import the table (`msm.import_schema_reference`, naming it and the tables the reference has) or add it with a qualified `CREATE TABLE`; for a linked project, add it in that project. One `msm.set_schema_statements` call may create the reference's table and the key into it |

The key's column types have to match the target's, as for any foreign key:
read the referenced table's columns from the snapshot's `referenced_schemas`
entry first.

The deployment never creates the referenced schema: it has to be deployed
there by whatever owns it. The scripts turn foreign key checks off while they
run, so a deployment succeeds on a server without the referenced tables
unless it is run with `check_references` (see
`mariadb-schema-management-deploy`). Say so when you add such a key.

## REST endpoints in an MSM project

An MSM project's REST endpoints live in its section 180, which every
deployment runs in full. When the user wants endpoints in the project, put
them there with `msm.set_schema_statements`, not by running them on a server
(the project would not know them, and the next deployment would not create
them) and not with `msm.set_section_sql_content`. Running REST statements on
a server directly, when the user asks for that, is still fine; it only leaves
the project out. For the REST DDL itself (the
`CREATE REST VIEW` field mapping, options, `@` flags) read
`mariadb-rest-service-create`.

### Adding endpoints, step by step

1. **Make sure the objects exist in the project.** A `CREATE REST VIEW`,
   `PROCEDURE` or `FUNCTION` exposes a table, view or routine of this schema,
   so add those first (`msm.set_schema_statements`).
2. **Write the service, its schema and its objects** in one call, parents
   first. Every statement names its place, as a statement of its own (one
   relying on `USE REST ...` is refused): a schema `ON SERVICE /svc`, an
   object `ON SERVICE /svc SCHEMA /p` (one combined clause). Write the
   database schema's name as the project's schema. Give options such as
   `PUBLISHED` or `ADD AUTH APP "name"` in the `CREATE` itself, as an `ALTER`
   is refused:

   ```text
   msm.set_schema_statements(
       statements=[
           'CREATE REST SERVICE /shop PUBLISHED COMMENT "Shop API"',
           'CREATE REST SCHEMA /v1 ON SERVICE /shop FROM `shop` COMMENT "Version 1"',
           'CREATE REST VIEW /products ON SERVICE /shop SCHEMA /v1 AS `shop`.`product` { id: id @KEY @SORTABLE, name: name, price: price } AUTHENTICATION NOT REQUIRED COMMENT "Product catalog"',
       ],
   )
   ```

   msm writes each as `CREATE OR REPLACE` (`IF NOT EXISTS` is refused) and
   places it: an item section 180 already creates is replaced where it stands
   (its other statements go, except `ALTER`s that only link or unlink auth
   apps; an `ALTER` that links an app and changes more is refused); a new
   item goes after its service's or schema's statements. Backtick a name that
   is a keyword, such as a `CLASS` name. The answer has `statements: [{kind,
   service, schema, object, file, line, replaced}]` and `notes` to check.
3. **Change or rename** an endpoint by sending its new `CREATE` the same way;
   `replaces={"kind": "object", "service": ..., "schema": ..., "object":
   ...}` renames a REST object (not a service or schema).
4. **Remove** one by sending its `DROP`, naming its place the same way:

   ```text
   msm.set_schema_statements(
       statements=[
           'DROP REST VIEW /products FROM SERVICE /shop SCHEMA /v1',
           'DROP REST SCHEMA /v0 FROM SERVICE /shop',
       ],
   )
   ```

   (`DROP REST SERVICE /shop` drops a whole service.) The item's statements
   and everything on it go from section 180, so dropping the outermost item
   is enough.
   No `DROP` is written into the project: the next `msm.prepare_release`
   writes it into the update script's section 280.
5. **Show the endpoints on the diagram** (unless the user doesn't want a
   diagram): read the diagram with `msm.get_schema_diagrams(diagram=)`, add
   one `RestObjectFigure` per REST object (`restService`, `restSchema`,
   `restObject` exactly as section 180 writes them, and a `left`/`top` clear of
   the other figures, as the layout never places or moves them) and send the
   whole document back with `msm.edit_schema_diagram(action="set",
   document=..., base_hash=<the hash the read returned with the diagram's
   row>)`. This is the one thing `set` is still for; move or restyle these
   figures later with `action="edit"`. Then end with the review
   link (see "Handing the project back" in `mariadb-schema-management`).

msm checks that nothing but the given items changed, writes everything or
nothing, and makes the snapshot again. `base_hash` is optional; leave
it out. Paths are compared as the server does:
case and quotes ignored, `anna, mike@/svc` the same as `mike,anna@/svc`.

### What stays outside section 180

For REST, `msm.set_schema_statements` takes only services, schemas and their
views, procedures and functions, and section 280 can only remove those and
auth app links. Keep the rest on the server, not in the project:

- `CONFIGURE REST METADATA`: once per server, before the first deployment
  that has REST endpoints. The deployment account needs its REST role active.
- Auth apps, REST users and REST roles (`mariadb-rest-service-authorization`):
  create them on each server. The project only links an app by name (`ADD AUTH
  APP` in `CREATE REST SERVICE`), so the app must exist on the server before
  the deployment.
- Content sets.

## What an agent can't do in a project

The MCP server serves some msm tools to the MariaDB VS Code extension only, so
an agent doesn't have them: the project settings (`msm.project.json`), renaming
the schema, splitting sections, object templates, online `ALTER TABLE`, and
diagram pictures. When the user asks to change a project
setting or rename the schema, say that it is done in the MariaDB extension and
give the review link (see "Handing the project back" in
`mariadb-schema-management`). The exception is a stored reference in
`schemaDependencies`, which `msm.import_schema_reference` adds (see "Other
schemas' objects"); linking another project there is done in the
extension (Edit MSM Project, Referenced Schemas).

Renaming the schema of a project that other projects link to also changes
those projects, in development only. Each link gets the new name and folder,
and so do the `schema.` qualifiers of their foreign keys and views, and their
diagram figures. A stored reference of the old name is not changed. A linking
project that has releases has to move its keys in its next release. Tell the
user this when they ask to rename such a schema, and to check the linking
projects afterwards. This needs a MariaDB Shell newer than 26.12.1.

Never edit `msm.project.json` or section 160 by
hand, and don't run `mariadb-shell -- msm ...` from a shell instead: the
command line skips the check on which projects the user lets LLMs work on.

## Schema diagrams

Make and change the diagrams of section 160 through two tools, never in the
SQL. Read with `msm.get_schema_diagrams`: start with the summary (no
arguments: each diagram's name, its counts of figures and connections, and its
`hash`, and whether the snapshot is current, with its `source_hash`; for a
project with `schemaDependencies` also `referenced_schemas`, each with its
`name`, `origin` (`file` or `project`), table count, `current` and, when it
could not be read, `error`), then read
one diagram by name. Change with `msm.edit_schema_diagram(action=...)`; each
action takes only its own arguments, and a refusal says which ones those are.
Every answer has `files` (the files written) and, but for `remove`, the
diagram's `hash` afterwards.

| Task | Call |
| --- | --- |
| List | `msm.get_schema_diagrams()`: the summary |
| Read one | `msm.get_schema_diagrams(diagram=)`: the schema snapshot row and that diagram's row, with its `hash` (an image figure's picture is left out); `all_rows=True` reads every row |
| New diagram | `msm.edit_schema_diagram(action="create", diagram=, tables=, views=, sequences=, routines=, events=, referenced=, setup=)`: all tables by default, laid out; the other objects, and those of referenced schemas, only when named. `setup` takes what `set_diagram` takes (see "Pages and diagram options"); 1 × 1 A4 portrait pages by default, more where the figures need them |
| Add objects, tidy up | `msm.edit_schema_diagram(action="layout", diagram=, tables=, views=, sequences=, routines=, events=, referenced=, keep_placed=True)`: places the figures without a position; `keep_placed=False` lays all out again |
| Show another schema's objects | `referenced={"sakila": ["film", "language"]}` with `create` or `layout`: see "Objects of referenced schemas" |
| Move, resize, restyle, notes, layers, connections | `msm.edit_schema_diagram(action="edit", diagram=, edits=[...], base_hash=)`: see "Editing a diagram" |
| Replace the whole document | `msm.edit_schema_diagram(action="set", document=, base_hash=)`, no `diagram` (the document carries its name). Only for what `edit` and `layout` can't do, adding REST object figures; see the document format below |
| Rename | `msm.edit_schema_diagram(action="rename", diagram=, new_name=)`: refused for a name another diagram has, compared case-insensitively |
| Remove | `msm.edit_schema_diagram(action="remove", diagram=)` |

### Editing a diagram

Change a diagram with `action="edit"`, never by reading the document,
changing it and sending it back with `set`: `edit` changes only what the
edits name, so it can't undo what the user just did in the extension.

```text
msm.edit_schema_diagram(
    action="edit",
    schema_project_path="/path/shop.msm.project",
    diagram="Orders",
    base_hash="<the diagram's hash>",
    edits=[
        {"op": "move_figures", "figures": ["orders"], "dx": -300, "dy": 0},
        {"op": "add_layer", "name": "Sales", "figures": ["orders", "customers"]},
    ],
)
```

- **Edits apply in order, all or nothing**: one refused edit writes nothing.
- **Name figures by their object**: a table, view or sequence figure by the
  table's, view's or sequence's name (`schema.name`, such as `sakila.film`,
  for an object of a referenced schema), a REST object figure by its
  `restObject` path, a note, image or group figure by its `name`. Any figure
  can also be named by its `id`. A name more than one figure has is refused,
  naming their ids: send the id then. **Layers** go by name or id.
- **Coordinates are page coordinates**: `left` grows to the right, `top`
  downwards, for every figure, also one on a layer (msm converts). In the
  document `msm.get_schema_diagrams` returns, a figure on a layer has
  `left`/`top` relative to its layer: its page position is its own plus its
  layer's.
- **The page grows** to fit what moved or was added, a whole page at a time:
  a diagram's `width` and `height` are always whole pages. A layer that
  figures are put on or moved within grows to cover them; neither ever
  shrinks.
- **`base_hash`**: pass the diagram's `hash` from the summary, the read, or
  the last answer. When the user changed the diagram since (it is open in the
  extension), the call is refused with "The diagram `X` changed since the
  version the change was made against": read it again and redo the change
  against what is there now. Each answer's `hash` is the `base_hash` of the
  next call.
- **The answer** has `changed`: one `{type, id, action}` per figure, layer or
  connection, with `type` `figure`, `layer` or `connection` and `action`
  `added`, `changed` or `removed`. A new note or layer's `id` is there.
  `set_diagram` adds `{type: "diagram", id: <the diagram's name>, action:
  "changed"}`.

The ops:

| Op | Members |
| --- | --- |
| `move_figures` | `figures`, and `dx` and `dy` (move by), or `left` and `top` (the figures keep their arrangement, and its top left corner goes there) |
| `resize_figure` | `figure`, `width` and/or `height` (the figure then keeps that size: it gets `manualSizing`) |
| `set_figure` | `figure` and any of `color`, `upright`, `depth`, `expanded`, `columnsExpanded`, `indicesExpanded`, `foreignKeysExpanded`, `triggersExpanded`; `name` for a note, image or group figure; `text` for a note. A changed `expanded` or `*Expanded` flag sizes the figure's height again, unless it has `manualSizing` |
| `remove_figures` | `figures`; their connections go too. The objects stay in the schema |
| `add_note` | `text`, `left`, `top`, and optionally `width`, `height`, `color` |
| `add_layer` | `name`, optionally `color`, and `figures` or the rectangle `left`, `top`, `width`, `height` (all four). With `figures` and no rectangle the layer is their bounding box plus a margin; with neither, refused |
| `set_layer` | `layer` and any of `name`, `color`, `left`, `top`, `width`, `height`; its figures stay where they are on the page |
| `move_layer` | `layer`, `dx`, `dy`; its figures move with it |
| `remove_layer` | `layer`; its figures stay where they are on the page |
| `put_on_layer` | `figures`, `layer` (`null` takes them off any layer); they stay where they are on the page, and the layer grows to cover them |
| `set_connection` | `table` (the table owning the foreign key; `schema.table` for a referenced schema's), `foreignKey`, and any of `visible`, `caption`, `middleSegmentOffset`, `drawSplit`. Only for a connection the diagram has; `action="layout"` adds the missing ones |
| `set_diagram` | any of `showIndexes`, `showForeignKeys`, `showSectionNames`, `description`, `pageSettings`, `pages`: see "Pages and diagram options" |

**Relative requests** ("move orders to the left", "put customers below
orders", "make room between these"): read the diagram with
`msm.get_schema_diagrams(diagram=)`, work out the figures' page positions and
sizes, and move by a delta (`dx`, `dy`) far enough to clear the figures in
the way, keeping the others where they are. "To the left" means a negative
`dx`, "up" a negative `dy`. For "next to X" or "below X", compute `left` and
`top` from X's position and size, with a gap of about 40.

**Showing more objects** is not an edit: add tables, views, sequences,
routines and events with `action="layout"`, which places them and adds their
connections.

### Pages and diagram options

`set_diagram` (an `edit` op) and `create`'s `setup` take the same members:

- **`showIndexes`, `showForeignKeys`**: whether table cards have that section
  at all; `false` by default.
- **`showSectionNames`**: whether table and view cards head their sections;
  `true` by default. Without headings, a closed section is left out.
- A changed option sizes every figure's height again, except figures with
  `manualSizing`.
- **`description`**: the diagram's description; `""` removes it.
- **`pageSettings`**: `paper` (`A3`, `A4`, `A5`, `Letter`, `Legal` or
  `Tabloid`), `orientation` (`portrait` or `landscape`), `marginLeft`,
  `marginTop`, `marginRight`, `marginBottom` (in mm) and `scale` (diagram
  units per mm). Members left out take Workbench's defaults: A4 portrait,
  margins 6.35/6.35/6.35/14.46, scale 5. Changing the settings keeps the
  number of pages.
- **`pages`**: `{horizontal, vertical}`, the number of pages, whole numbers of
  at least 1. Refused where the figures would not fit; the error names the
  smallest count that fits.

To make a diagram for printing on several pages, pass
`setup={"pageSettings": {"paper": "A3", "orientation": "landscape"}, "pages":
{"horizontal": 2, "vertical": 1}}` on `create`, or send the same as a
`set_diagram` edit later:

```text
edits=[{"op": "set_diagram", "showIndexes": true,
        "pageSettings": {"paper": "A3", "orientation": "landscape"},
        "pages": {"horizontal": 2, "vertical": 1}}]
```

### Objects of referenced schemas

msm puts the tables, views and sequences of a referenced schema (see "Other
schemas' objects") on a diagram **only when they are named** in `referenced`,
with `action="create"` or `action="layout"`; `tables=` and the default of all
tables are the project's own:

```text
msm.edit_schema_diagram(
    action="layout",
    diagram="Main Diagram",
    referenced={"sakila": ["film", "language"]},
)
```

- The names of one schema are tables, views and sequences alike.
- Their figures are grey and labelled `schema.table` (`sakila.film`), which
  is also the name an `edit` finds them by.
- A foreign key from a table of the project into a referenced table on the
  diagram gets a connection, and so do the keys between two referenced
  tables shown.
- Refused, before anything is written: a schema that is not in
  `schemaDependencies`, and a name the referenced schema lacks.
- After adding a foreign key into a referenced schema, add its target table
  this way, so the diagram shows the key.

### The `msm-diagram/1` document

What `msm.get_schema_diagrams(diagram=)` returns and `set` takes: `name`,
`width`, `height`, `layers`, `figures` and `connections`, and optionally
`pageSettings`, `description`, `showIndexes`, `showForeignKeys` and
`showSectionNames` (as `set_diagram` takes them; `set` stores them as given,
refusing wrong `pageSettings`). Figure types:
`TableFigure` (`table`; its card lists the table's triggers unless
`triggersExpanded` is false), `ViewFigure` (`view`), `SequenceFigure`
(`sequence`; these three have `schema` for an object of a referenced schema,
and none for the project's own), `RoutineGroupFigure` (`routines`), `EventGroupFigure`
(`events`), `RestObjectFigure` (`restService`, `restSchema`, `restObject`:
the paths as section 180 writes them), `NoteFigure` (`text`), `ImageFigure`.
A figure without `left`/`top` is placed by the layout; an `ImageFigure` sent
without its picture keeps the stored one.

- **REST object figures** are added only with the `set` action (see "REST
  endpoints in an MSM project", step 5). The layout never places or moves
  them, and they are dropped once section 180 no longer creates their object.
- **`upright`:** any card figure may have `upright`. When `true`, the card
  stands on the page and covers `width` × `depth` (`depth` 20 by default);
  `height` is how high it stands. When `false`, it lies flat and covers
  `width` × `height`. Without the key, a REST object figure stands and every
  other figure lies flat.
- **Connections** follow the foreign keys' definitions, not just their names. A
  key that is dropped and added again under a new name keeps its line and that
  line's settings. A line is dropped only when no key between its two tables
  is left. Lines go from the child table (the start figure) to the parent.

**Keep the diagrams current.** When you add tables, views, sequences, routines
or events, add them to the project's diagram with
`msm.edit_schema_diagram(action="layout", diagram=, tables=, views=, ...)`,
which places them and runs the automatic layout on them. A project without a diagram gets one as in
`mariadb-schema-management-create`, step 4, unless the user doesn't want one.

**End with the review link**, also after an `edit`, even when the diagram is
already open in the extension, which redraws it by itself. End the answer with
a review link to each diagram you created or changed,
or, when no diagram was created or changed, one link to the project alone
(see "Handing the project back" in `mariadb-schema-management`).

## SOURCE breakout files (keeping the script maintainable)

When a section grows large, move its body into one or more files under
`development/sections/` and reference them from `_next.sql` with a `SOURCE`
statement. MSM inlines this content when it snapshots the version during
`prepare_release`, so SOURCE is purely a **development-time** organizing tool —
released version and deployment scripts are always fully inlined.

### Syntax

```sql
SOURCE '<relative-or-absolute-path>'[<start>:<end>]; -- optional comment
```

- The `[start:end]` slice is optional and selects the part of the referenced
  file to inline; without it (or with `[:]`) the whole file is inlined. Each
  bound is empty, a **line number** `lnN`, or a **character offset**, and the two
  kinds mix freely:
  - `[ln4:]` — from line 4 on (drop a three-line copyright header).
  - `[ln4:ln-4]` — lines 4 through the 4th-last (drop the last three too).
    Lines count from 1, the end line is included, `ln-1` is the last line.
  - `[53:]` — drop the first 53 characters (Python slice; negative counts from
    the end, so `[663:-115]` also drops a 115-character footer).
- Line numbers and the optional slice need a MariaDB Shell newer than 26.10.2
  (its `msm_plugin` with mariadb-shell-plugins PR #60). With 26.10.2 or older,
  always give a slice of character offsets: there a `SOURCE` line without a
  slice is copied into the release verbatim and fails the deployment, and `[:]`
  makes `prepare_release` fail.
- Relative paths resolve against the **development/** folder (where `_next.sql`
  lives), so use `'./sections/...'`.
- The leading indentation of the `SOURCE` line is applied to every inlined line.

### Why the slice

Each breakout file is a **standalone, valid SQL file** with its own copyright
header (and optionally a footer). The slice strips that header/footer so only the
object definitions are inlined into `_next.sql`. Prefer line numbers: `[ln4:]`
stays right when the header's text changes but not its line count, while a
character offset must be recounted whenever the header is edited.

### Example

`development/<schema>_next.sql`, section 140 body:

```sql
SOURCE './sections/140-10_tables.sql'[663:-115]; -- Ignore header and footer
SOURCE './sections/140-30_inserts.sql'[53:];     -- Remove copyright header
```

section 150 body:

```sql
SOURCE './sections/150-10_procedures_functions.sql'[ln4:];
SOURCE './sections/150-20_views.sql'[ln4:];
SOURCE './sections/150-30_triggers.sql'[ln4:];
```

### When to break out

Keep a section inline while its body is small; once it grows past the project's
`maxInlineSectionSize` (default 16 KB, optional key in `msm.project.json`) move
it into breakout files. msm does this itself for section 160 (the diagrams VIEW
nearly always exceeds it), and the live-schema import for every large section.

To break a section out, write each breakout file (copyright header, then the
statements in the section's form), then replace the section body with its
`SOURCE ...[lnN:]` lines through `msm.set_section_sql_content`. Move each
statement with the comments above it, and keep the order the statements had.
`msm.set_schema_statements` edits the breakout files as well, so a broken-out
section stays editable through it.

### File naming convention

Name breakout files `<section-id>-<NN>_<topic>.sql` so they sort in load order
and map back to their section, e.g. `140-10_tables.sql`,
`140-30_inserts.sql`, `150-10_procedures_functions.sql`, `170_roles.sql`.
Split by object kind (the names msm's own splitting and the live-schema import
use) — **routines before views**, since a view on a function that does not
exist yet fails:

| File | Holds |
| --- | --- |
| `140-10_tables.sql` | `CREATE TABLE`, `CREATE SEQUENCE` |
| `140-20_table_additions.sql` | `CREATE INDEX`, and `ALTER TABLE` that only adds keys, indexes or constraints (e.g. FKs between the tables) |
| `140-30_inserts.sql` | base-data `INSERT`s |
| `150-10_procedures_functions.sql` | routines |
| `150-20_views.sql` | `CREATE OR REPLACE VIEW` |
| `150-30_triggers.sql` | triggers |
| `150-40_events.sql` | events |
| `160_schema_diagrams.sql` | the diagrams VIEW — written by msm |
| `170_roles.sql` | roles and grants |

### Rules

- Respect the section's placement/delimiter rule even in breakout files: content
  destined for 140/170 must be plain `;`-terminated (it lands in a
  stored-procedure body); content for 150 uses `DELIMITER %%` for routine bodies.
- **Routines before views** in section 150 (see `mariadb-schema-management-create`),
  hence `150-10_procedures_functions` before `150-20_views`.
- Keep the `SOURCE` lines inside the correct MSM section of `_next.sql`; edit that
  section body via `msm.set_section_sql_content` so the banners stay intact.
- After editing breakout files, a `prepare_release` will inline them; verify the
  generated version snapshot looks complete.

## Next

When the development version is feature-complete, prepare a release:
`mariadb-schema-management-release`.

## See Also

- `mariadb-schema-management` — lifecycle overview and full section model.
- `mariadb-schema-management-create` — the initial project + first authoring.
- `mariadb-schema-management-release` — snapshot the version and write the migration (including what `msm.set_schema_statements` kept).
- `mariadb-alter-table`, `mariadb-create-view`, `mariadb-create-procedure` — the DDL you edit here.
