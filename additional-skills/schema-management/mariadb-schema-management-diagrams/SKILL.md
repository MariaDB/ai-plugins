---
name: mariadb-schema-management-diagrams
description: "Create, lay out and edit the schema diagrams of a MariaDB Schema Management (MSM) project with msm.get_schema_diagrams and msm.edit_schema_diagram: new diagrams with automatic layout, adding objects, moving, resizing and restyling figures, notes, layers and connections, page settings and multi-page printing, tables of referenced schemas, REST object figures, and the msm-diagram/1 document. Use when working on an MSM schema diagram (\"move orders to the left\", \"put these on a layer Sales\", \"make room between these\", \"print it on A3\"), when a request starts with an [MSM diagram ...] line from the MariaDB VS Code extension, or after adding objects the project's diagram should show. Read mariadb-schema-management first for the section model; changing the schema itself is in mariadb-schema-management-develop."
---

# MSM — Schema Diagrams

The diagrams of an MSM project live in its section 160, which msm writes and
nobody else: make and change them with `msm.get_schema_diagrams` and
`msm.edit_schema_diagram`, never in the SQL. This skill covers both tools. A
change to the schema itself, also one asked for from a diagram ("make
`customers.email` `VARCHAR(320)`"), is made with `msm.set_schema_statements`
or `msm.edit_schema` (see `mariadb-schema-management-develop`); the diagrams
follow it. See `mariadb-schema-management` for the section model and the
review link. Assume MariaDB 11.8.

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

A project's first diagram, with every object of the schema on it, is made as
in `mariadb-schema-management-create`, step 4.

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

msm puts the tables, views and sequences of a referenced schema (see
`mariadb-schema-management-referenced-schemas`) on a diagram **only when they
are named** in `referenced`, with `action="create"` or `action="layout"`;
`tables=` and the default of all tables are the project's own:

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
  `schemaDependencies`, and a name the referenced schema lacks. Importing or
  adding the schema and its tables is in
  `mariadb-schema-management-referenced-schemas`.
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
  endpoints in an MSM project", step 5, in
  `mariadb-schema-management-develop`). The layout never places or moves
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

## After a change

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

An agent can't make diagram pictures: the MCP server serves that tool to the
MariaDB extension only (see "What an agent can't do in a project" in
`mariadb-schema-management-develop`).

## See Also

- `mariadb-schema-management` — the section model (section 160) and the review link ("Handing the project back").
- `mariadb-schema-management-develop` — changing the schema the diagrams show, and adding REST endpoints with their figures.
- `mariadb-schema-management-referenced-schemas` — importing and changing the other schemas whose tables a diagram can show.
- `mariadb-schema-management-create` — the first diagram of a new or imported project (step 4).
- `mariadb-schema-management-extension` — extensions that work on the figures selected on a diagram.
