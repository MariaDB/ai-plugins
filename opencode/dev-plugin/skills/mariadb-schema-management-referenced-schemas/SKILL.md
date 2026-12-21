---
name: mariadb-schema-management-referenced-schemas
description: "Work with another schema's objects in a MariaDB Schema Management (MSM) project through referenced schemas (schemaDependencies): import a stored reference from a server with msm.import_schema_reference, change it with schema-qualified statements sent to msm.set_schema_statements or with msm.edit_schema(schema=), check it against a server with msm.compare_schema(reference=), handle the schema of a linked MSM project, and add foreign keys into another schema. Use when a table needs a foreign key to another schema's table (REFERENCES sakila.film), when a call is refused for a schema the project does not refer to, when the user wants another schema's tables on a diagram, or when asked to import, refresh, change or check a referenced schema or a linked project. Read mariadb-schema-management first for the section model."
---

# MSM — Referenced Schemas

This skill covers the objects of **other** schemas that an MSM project needs:
tables its foreign keys point at, and tables its diagrams show. Creating and changing the project's own objects is in
`mariadb-schema-management-develop`, showing a referenced schema's tables on a
diagram in `mariadb-schema-management-diagrams`, and checking them before a
deployment in `mariadb-schema-management-deploy`. See
`mariadb-schema-management` for the section model. Assume MariaDB 11.8.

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

## Importing a stored reference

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

## Changing a stored reference

Without a server, or to change what was imported, write the reference's
objects with the tools that change the project's own (both are described in
full in `mariadb-schema-management-develop`):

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

## Does a reference still match the server?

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

## A linked project's schema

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

Renaming the schema of a project that other projects link to changes those
projects too (see "What an agent can't do in a project" in
`mariadb-schema-management-develop`).

## Foreign keys into a referenced schema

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

## Showing them on a diagram

A referenced schema's tables, views and sequences are on a diagram only when
named in `referenced={"sakila": ["film"]}` of
`msm.edit_schema_diagram(action="create")` or `action="layout"`. After adding
a foreign key into a referenced schema, add its target table this way, so the
diagram shows the key. See "Objects of referenced schemas" in
`mariadb-schema-management-diagrams`, and end with the review link (see
"Handing the project back" in `mariadb-schema-management`).

## See Also

- `mariadb-schema-management` — the section model, `schemaDependencies`, and the review link.
- `mariadb-schema-management-develop` — `msm.set_schema_statements` and `msm.edit_schema` in full, for the project's own objects.
- `mariadb-schema-management-diagrams` — showing a referenced schema's tables on a diagram.
- `mariadb-schema-management-deploy` — `check_references`, the check for referenced tables before a deployment.
