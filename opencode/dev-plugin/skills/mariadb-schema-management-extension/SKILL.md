---
name: mariadb-schema-management-extension
description: "Write, test and publish an MSM extension: a MariaDB Shell plugin function declared with @plugin_function(..., msm={...}) that works on a MariaDB Schema Management (MSM) schema project, such as one that generates audit log triggers, history tables or naming checks from the project's tables, reads the schema snapshot and writes SQL through msm_plugin.lib.extension_api, and is offered by msm.list_extensions / msm.run_extension and the VS Code extension's MSM Extension wizard. Also covers running an installed extension. Use when asked to automate a repeated change to MSM projects, port a MySQL Workbench plugin (GRT script) to MSM, generate SQL from an MSM project's schema objects, or build, run or publish an MSM extension. Read mariadb-schema-management first for the section model."
---

# MSM — Writing an MSM Extension

An **MSM extension** is a function of a MariaDB Shell plugin that works on an
MSM schema project. It reads the project's schema objects and writes SQL into
the project, and msm offers it everywhere a project is worked on:

- the shell: `msm.listExtensions()`, `msm.runExtension("<id>", ...)`;
- the MCP server: `msm.list_extensions`, `msm.run_extension`;
- the MariaDB VS Code extension: the puzzle-piece button on an MSM Projects
  item opens the MSM Extension wizard.

msm ships a collection of extensions, `msmCoreExt`
(`msm_plugin/extensions/msm_core_extensions_plugin`), one module each. Use
them as models:

- `msmCoreExt.generateAuditLogTriggers` creates an `audit_log` table and
  writes three triggers per table into a generated file: the model for any
  extension that derives SQL from the tables.
- `msmCoreExt.exportSchemaOverview` writes a Markdown or HTML overview of
  the schema into a folder outside the project: the model for an extension
  that only reads the project (a `directory` parameter, `get_object_sql`,
  `wrote`).
- `msmCoreExt.colorFigures` colours the figures selected on a diagram: the
  model for the `diagram` target.

Extensions need a MariaDB Shell whose `@plugin_function` takes `msm=` (a
release after 26.12.1).

## Running one

```text
msm.list_extensions(schema_project_path, target?)
  -> extensions: [{extension, caption, description, targets, objects | object,
                   diagram, parameters, last_run, stale}], problems
msm.run_extension(extension, schema_project_path, objects?, object?, options?,
                  diagram?)
  -> {message, files, warnings, diagrams, result}
```

- `objects` is the selection, `{"tables": ["orders", "customer"]}`; leave it
  out for the extension's own default. `object` is one object,
  `{"kind": "view", "name": "v_open"}`. `options` are its other parameters.
  `diagram` is for an extension that works on a diagram (`diagram: {}` in
  its listing): `{"name": "main", "figures": [figure ids]}`, the figures the
  user means (ids from `msm.get_schema_diagrams`). `diagrams` in the answer
  names the diagrams it changed.
- `last_run` holds the arguments of the previous run in this project: reuse
  them when the user says "run it again". `stale: true` means the schema
  changed since that run: tell the user, and offer to run it again.
- An MCP server started without `--gui` offers these two tools only for the
  extensions the user allowed with
  `mariadb-shell -- mcp setup --msmExtensions=<id>[,<id>]`. If the tools or
  the extension are missing, say that; do not run `mariadb-shell -- msm
  run-extension` from a shell instead.

## Writing one

An extension is an ordinary shell plugin: a folder with `init.py` (see the
`create-shell-plugin` skill of the contributor plugin, where installed, for
the plugin and docstring rules in full). Keep the SQL
generation in a module without shell imports, so it can be tested with plain
pytest.

```text
order_history_plugin/
  init.py          # the @plugin object; imports the extension modules
  history.py       # builds the SQL from a schema snapshot; no shell imports
  extension.py     # the run, with its @plugin_function(msm=...)
  README.md
```

Give each extension a module of its own that carries its
`@plugin_function`, as `msmCoreExt` does; `init.py` declares the plugin
object and imports the modules. Adding an extension is then one module and
one import line.

```python
# init.py
from mysqlsh.plugin_manager import plugin


@plugin
class orderHistory:
    """History tables for MSM schema projects."""


# Import the modules here, while the plugin loads: the shell takes the
# plugins folder off sys.path again afterwards. Each registers its extension
from order_history_plugin import extension  # noqa: E402, F401
```

```python
# extension.py
from mysqlsh.plugin_manager import plugin_function

from order_history_plugin import history


@plugin_function(
    "orderHistory.addHistoryTables",
    shell=True,
    cli=True,
    msm={
        "caption": "Add history tables",
        "icon": "history",
        "targets": ["project", "schema", "table"],
        "objects": {"kinds": ["tables"], "default": "none"},
        "parameters": {"suffix": {"caption": "Table suffix", "choices": ["_history", "_log"]}},
    },
)
def add_history_tables(schema_project_path, objects=None, suffix="_history"):
    """Adds a history table and its triggers for each table selected.

    Args:
        schema_project_path (str): The path to the schema project.
        objects (dict): The tables, {"tables": [names]}, in their order.
            Defaults to every table.
        suffix (str): What the history tables' names end with.

    Returns:
        A message, the warnings and the tables done.
    """
    from msm_plugin.lib import extension_api

    snapshot = extension_api.get_schema_snapshot(schema_project_path)
    tables = extension_api.select_objects(snapshot, objects, ["tables"]).get("tables", [])
    ...
```

### The rules msm checks

- The **first parameter is `schema_project_path`**.
- **`objects`** (with `msm={"objects": {"kinds": [...]}}`) receives the
  selection as `{kind: [names]}`, in the order the user chose; None when the
  caller gave none, and the extension decides what "all" means. Kinds:
  `tables`, `views`, `procedures`, `functions`, `triggers`, `events`,
  `sequences`. `default` (`all` or `none`) is what the wizard selects first.
- **`object`** (with `msm={"object": {"kinds": ["view"]}}`) receives one
  object, `{kind, name}` (`table` too for a trigger). An extension takes
  `objects` or `object`, never both, and the parameter and the `msm` key go
  together.
- **`diagram`** (with `msm={"diagram": {}}`, default None) receives the
  diagram the user started it from: `{name, figures: [ids], objects: {kind:
  [names]}}`, `objects` being what the selected figures show (the project's
  own tables, views, sequences, and the routines and events of group
  figures). It combines with `objects`. Only an extension that takes it may
  list the target `diagram`. msm keeps only the diagram's name in the last
  run.
- **Every other parameter** is a wizard field and an MCP `options` key: its
  type, text and default come from the docstring's `Args:` entry and the
  signature. Give drop-downs with `parameters: {name: {"choices": [...]}}`.
  `parameters: {name: {"input": "directory"}}` makes a parameter a folder:
  the wizard shows a folder picker, and msm passes the function the
  absolute folder (`~` expanded, a relative one the project folder's) while
  the last run keeps it as typed.
- `targets`: where the wizard offers it: `project`, `schema`, an object
  kind (`table`, `view`, ...), or `diagram`. An extension with a table selection should
  list `table` too: the wizard then pre-selects the table the user clicked.
- `caption`: the name in the list (the docstring's first line by default);
  `icon`: a codicon name.
- Return a dict: `message` (one line), `warnings` (a list of texts), anything
  else comes back as `result`. Raise `ValueError` with a message the user can
  act on to refuse: msm then records nothing.

`msm.list_extensions` reports a definition that breaks a rule under
`problems`, with the reason: check it after loading the plugin.

### Reading and writing the project

Only through `msm_plugin.lib.extension_api`, imported **inside** the
function (msm may load after your plugin). Never open the project's SQL files
or msm.project.json yourself.

| Call | Use |
| --- | --- |
| `get_schema_snapshot(path)` | The schema objects as the scripts define them now: `tables` (each with `columns` (`name`, `type` as written, `nullable`, `generated`, ...), `indexes` (`kind` `primary`/`unique`/`index`, `columns`), `foreign_keys`, `options.comment`), `views`, `routines` (`kind`), `triggers`, `events`, `sequences`, in script order. |
| `get_project_settings(path)` | msm.project.json. |
| `get_state(path)` / `set_state(path, state)` | Your own JSON in msm.project.json, e.g. the file you generate into. |
| `apply_statements(path, [sql, ...], expect=[...])` | Objects created once and then the user's: a `CREATE TABLE` of a table the extension needs. msm places each statement and migrates it once released. Read the snapshot again afterwards. |
| `write_generated_part(path, section_id, file_name, sql, title=)` | Everything the extension writes again on every run (triggers, views derived from the tables). |
| `list_diagrams(path)` / `get_diagram(path, name)` | The diagrams with their hashes; one diagram's `document`, `hash` and the stored schema snapshot. |
| `create_diagram`, `layout_diagram`, `edit_diagram(path, name, edits, base_hash=)` | Diagram changes through msm's own code, as `msm.edit_schema_diagram`'s create, layout and edit (same edit ops; a stale `base_hash` is refused). Never write a diagram document yourself. |
| `select_objects(snapshot, objects, kinds)` | The snapshot's objects the run's `objects` names, `{kind: [objects]}`, in the order named; every object of the kinds for None; refuses a name the schema lacks. Use it rather than matching names yourself. |
| `get_object_sql(path, kind, name, snapshot=)` | An object's statement as the script writes it, `{sql, comment, file, line}`; `comment` is its doc comment right above it, without msm's banners and group headings. Pass the snapshot when reading many. |
| `directory_path(path, directory)` | A folder as msm resolves a directory parameter, for a function also called directly. |
| `wrote(paths)` | Names files you write yourself (an export outside the project) in the answer's `files`. |
| `warn(message)` | A warning for the answer. |

**Generated parts** are whole breakout files in `development/sections/` that
the extension owns:

- Section 150 for views, routines, triggers and events; name the file after
  the standard parts (`150-10_procedures_functions.sql` ... `150-40_events.sql`),
  e.g. `150-50_audit_log_triggers.sql`, and keep the name in `state`.
- The SQL is a whole part: its own `DELIMITER %%` ... `DELIMITER ;` block,
  and `DROP <kind> IF EXISTS` before each `CREATE` (Section 150 runs on every
  deployment, a fresh one and an upgrade).
- msm adds the `SOURCE` line to the section, keeps the header of a file the
  section already included (so a hand-written part can be taken over), never
  places the user's new objects into the file, and once the project has a
  release drops what left the file in the pending update script.
- Write the same text for the same input: the file is compared byte for byte,
  and an unchanged one is not written.

Never write Section 240 (update steps) or the release files from an
extension: msm does that.

### Testing

```python
import sys
from msm_plugin.lib import extensions, management, modeling

sys.path.insert(0, "<folder holding order_history_plugin>")
from order_history_plugin import extension


def test_history_tables(tmp_path):
    path = management.create_schema_project_folder(
        schema_name="shop", target_path=str(tmp_path), copyright_holder="X", license="MIT")
    dev_file = management.get_schema_development_file_path(path)
    management.set_section_sql_content("140", "\nCREATE TABLE `orders` (`id` INT PRIMARY KEY);\n", dev_file)
    modeling.update_schema_definition(path)
    with extensions.running("orderHistory.addHistoryTables", path) as run:
        result = extension.add_history_tables(path, None, "_history")
    assert result["tables"] == ["orders"]
    assert any(file.endswith("150-50_history.sql") for file in run.files)
```

- Run the tests inside the MariaDB Shell (`mariadb-shell --py -f run_tests.py`,
  as msm_plugin's own runner does); `mariadb-lsp` must be on the PATH.
- Test the pure SQL module against a snapshot saved as JSON
  (`extension_api.get_schema_snapshot` of a sample project, dumped once).
- Porting a generator (a Workbench GRT plugin, a script)? Run the extension
  on a copy of a project whose output exists and compare the file byte for
  byte before replacing the old generator. Pass the old object order as the
  `objects` selection if it was not the script's order.
- Then load it for real: `msm.listExtensions()` shows it, or its problem.

### Publishing

1. Put the plugin folder in a GitHub repository with a
   `mariadb-shell-plugins-manifest.json` (the shell's plugin manager format).
2. Declare the first shell with `msm=` as `@plugin(shell_version_min=...)` on
   the plugin object (a release after 26.12.1).
3. Users install it with
   `plugins.repositories.add("github/<user>/<repo>")` and
   `plugins.install("<name>")`, then restart the shell (and the MCP server).
4. Agents run it once the user allows it: `mcp setup --msmExtensions=<id>`.

## Gotchas

- A docstring line inside `Args:` that ends with `:` is read as a new
  parameter, and the function is not registered: rephrase it.
- The plugin's own modules must be imported at load time in `init.py`; a
  lazy `import order_history_plugin.x` inside a function fails once the
  shell restored `sys.path`.
- Names in generated SQL: quote with backticks (`` `name` ``) unless they are
  plain identifiers; trigger names are limited to 64 characters.
- The snapshot's `type` is the type as written (`BIGINT UNSIGNED`, `BIT(1)`,
  `UUID`); compare it upper-cased.

## See Also

- `mariadb-schema-management` — the section model and the `msm.*` tools.
- `mariadb-schema-management-develop` — changing objects by hand with
  `msm.set_schema_statements`.
- `mariadb-schema-management-diagrams` — the diagrams and figures an extension
  with the `diagram` target works on.
- `create-shell-plugin` (contributor plugin) — the shell plugin structure and
  the docstring grammar in full.
