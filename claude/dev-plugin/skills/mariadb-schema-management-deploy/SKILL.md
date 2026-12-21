---
name: mariadb-schema-management-deploy
description: "Deploy a MariaDB Schema Management (MSM) schema version onto a live server with msm.deploy_schema — running the generated deployment script over an open db.connect connection to create the schema fresh or upgrade any prior released version to the target, optionally taking a backup first, with the ALTER TABLE statements of an upgrade run online within the project's onlineAlter limits, and refusing an upgrade when the server's schema drifted from its deployed release (check_drift). Use when installing or upgrading an MSM-managed schema on a MariaDB server, applying a schema deployment/migration, tuning online ALTER TABLE for a deployment, or checking which versions are deployable, or checking a server for drift before an upgrade. Read mariadb-schema-management first for the section model."
---

# MSM — Deploying a Schema Version

The final lifecycle step: apply a generated deployment script to a MariaDB
server. One script both **creates a fresh schema** and **upgrades any older
released version** to the target. Driven by `msm.*` + `db.*` tools of the
`mariadb-shell` MCP server. See `mariadb-schema-management` for the model.
Assume MariaDB 11.8.

## Prerequisite

The deployment script for the target version must already exist
(`releases/deployment/<schema>_deployment_<version>.sql`), i.e. the release was
prepared, its update script filled, and the deployment script generated — see
`mariadb-schema-management-release`.

**Check the project first** with `msm.get_project_information`. Besides the
settings it returns the versions, as `"x.y.z"`, oldest first:

- `releasedVersions` and `deploymentScriptVersions` (what is deployable);
- `missingDeploymentScripts`: released versions without a deployment script.
  Generate each with `msm.generate_deployment_script(version="x.y.z")` before
  deploying;
- `unreleasedDeploymentScripts`: deployment scripts of no release. Don't
  delete or change them yourself: tell the user which versions they are and
  let them decide.

`msm.deploy_schema` refuses while either list is non-empty, and its refusal
names the versions.

## Deploy

```text
1. conn = db.connect(uri="root@host:port")        # open a connection first
2. msm.deploy_schema(
       connection_id=conn,
       version="1.1.0",        # optional; defaults to the latest generated script
       backup=True,            # optional; dump an existing schema before upgrading
       backup_directory="...", # optional; where the backup is written
       online_alter={...},     # optional; this deployment's online ALTER limits
       check_references=True,  # optional; see "Referenced schemas"
       check_drift=True,       # optional; see "Drift check"
       verify=True,            # optional, the default; see "Verification"
   )
```

`msm.deploy_schema` runs the deployment script on that connection. It requires an
open connection (that is why the tool is only available alongside the `db.*`
group). With `backup=True`, an existing schema is dumped first so a failed
upgrade can be restored. `check_references`, `check_drift` and `verify` need a
MariaDB Shell newer than 26.12.1.

## Create-or-upgrade semantics

The deployment script decides what to do from the target schema's state:

- **Empty / absent schema →** created fresh at the target version.
- **Existing MSM schema at an older released version →** upgraded by running each
  update step (the update scripts' 240) in sequence up to the target, then
  dropping the routines the update scripts' 260 remove, then applying the
  target's idempotent objects (150), authorization (the 270 steps, then 170),
  the REST drops (280), then REST endpoints (180).
- **Already at the target version →** nothing to change.

The `msm_schema_version` view is the source of truth for the installed version;
it is set to `0,0,0` while a create/upgrade is in progress. The script aborts
with a clear `SIGNAL` error when it cannot safely proceed:

- a non-MSM schema of the same name exists (no `msm_schema_version` view);
- the schema is stuck at `0,0,0` (a previous run failed or was interrupted;
  `msm.deploy_schema` reports that version `0.0.0` cannot be updated) — without
  `backup=True`, a failed upgrade leaves the schema in that state;
- the current version has no update path in this deployment script.

`msm.get_project_information` (`lastReleasedVersion`, `releasedVersions`,
`deploymentScriptVersions`, the two gap lists) reads the project folder, not
the server. To see what a server has, query the view through the connection:
``db.execute_sql(connection_id=conn, sql="SELECT * FROM `<schema>`.`msm_schema_version`")``.

## Referenced schemas

A project may have foreign keys and views that name tables of other schemas
(`schemaDependencies`, see `mariadb-schema-management-referenced-schemas`). The deployment never
creates those schemas, and the scripts run with foreign key checks off, so
without a check a missing referenced table is only found later.

`msm.deploy_schema(..., check_references=True)` checks, before any script
runs, that the server has the other schemas' tables, views and columns the
version's foreign keys and views name. Where something is missing, the
deployment is refused and nothing has run; the refusal names what is missing
and, for a linked project's schema, the project to deploy first. Deploy that
schema (a linked project with its own `msm.deploy_schema`), then deploy
again.

- Left out, the project's `checkReferences` setting decides (false where
  unset; `msm.get_project_information` shows it). An agent can't change that
  setting: pass `check_references` on each deployment instead. A user who
  wants another default sets it in the MariaDB extension (Edit MSM Project,
  Referenced Schemas, Check Referenced Schemas Before Deploying; an older
  extension lacks it).
  `check_references=False` turns the check off for one deployment.
- Pass `check_references=True` for a project with `schemaDependencies`
  unless the user wants the deployment to run without the other schemas.

## Drift check

`msm.deploy_schema(..., check_drift=True)` checks an upgrade before any
script runs:

- the schema on the server is still what its release deployed (nobody changed
  it by hand since);
- that release's version file wasn't changed after the deployment.

A schema deployed by an older msm has no record of what was deployed, so it
is compared with the release file instead (`against: release`). A first
deployment, or one already on the target version, is not checked and its
answer has no `driftCheck`. The check reads the deployment's fingerprint
first (see "Verification"). Where it matches (the objects only on the same
server version), no comparison runs and `mariadb-lsp` isn't needed; otherwise
the check needs `mariadb-lsp`.

- **Drift:** the deployment fails and nothing has run. The message names the
  objects that differ and the `msm.compare_schema` call that lists them
  (`expected` is `deployed` or a version, `actual` is `live` or a version); a
  changed version file is reported as "The release file of x.y.z was changed
  after it was deployed". Run that call and show the user what drifted. Then
  ask whether to bring the server back to its release, change the project to match, or deploy
  without the check. **Never retry without `check_drift` on your own.**
- **Could not run** (no `mariadb-lsp`, the version file missing, an
  `msm_metadata` VIEW the account can't read): the deployment also fails.
  Tell the user why; don't drop the check unasked.
- **Clean:** the answer has `driftCheck: {status: "clean", version, against:
  "deployed" | "release", method: "fingerprint" | "comparison"}` and a
  "Drift check:" sentence in `result`; report them (`fingerprint`: the
  fingerprint matched and no comparison ran). `uncertain`, when present,
  counts texts the server keeps in its own form (view `SELECT`s, `CHECK` and generated-column expressions) where msm
  can't tell a rewrite from a change. Mention it; it is not drift.
- Left out, the project's `checkDrift` setting decides (false where unset;
  `msm.get_project_information` shows it). An agent can't change that
  setting: pass `check_drift` on each deployment instead. Suggest that a team
  turns it on in the MariaDB extension (Edit MSM Project, Project, Check for
  Drift Before an Upgrade; an older extension lacks it).
  `check_drift=False` turns the check off for one deployment.
- Pass `check_drift=True` for upgrades of shared servers (staging,
  production).

## Verification

Once a deployment succeeded, `msm.deploy_schema` compares the schema on the
server with the release (`verify=True`, the default). Like the drift check's
comparison, this needs `mariadb-lsp`. `result` says what it found, and
`verification.status` is:

- **`verified`:** the server has what the release defines. msm writes a
  fingerprint into the server's `msm_metadata` VIEW, which the next drift check
  reads first.
- **`differs`:** report `objects` (`kind`, `name`); the deployment still
  stands. For the details, run `msm.compare_schema` with the release's version
  as `expected`.
- **`failed`:** `reason` says why (for example no `mariadb-lsp`).

`uncertain` counts as in the drift check. With `verify=False`, `differs` or
`failed`, or when writing the fingerprint fails (the message says so), there
is no fingerprint, and the next drift check compares the schema in full.

## Online ALTER TABLE

For an upgrade, `msm.deploy_schema` runs the update steps itself and each
top-level `ALTER TABLE` of a 240 the least disruptive way the server accepts:
`ALGORITHM=INSTANT`, then `NOCOPY`, `INPLACE` and `COPY` with `LOCK=NONE`, then
a Galera NBO where allowed, then `LOCK=SHARED` and `LOCK=EXCLUSIVE`. A step the
server refuses changes nothing; lock wait timeouts are retried. The scripts
keep plain ALTERs, so the same deployment script run without msm (e.g. the
`mariadb` client) runs them as plain, possibly blocking ALTERs, and a fresh
install is unaffected.

- **On by default.** The limits come from `onlineAlter` in `msm.project.json`
  — `enabled`, `maxRebuildBytes` (largest table for an INPLACE or COPY
  rebuild; default 10 GiB, `0` = never, `null` = no limit), `galeraMaxBytes`
  (default 256 MiB), `nboLock` (`SHARED` or `EXCLUSIVE` to allow a Galera NBO;
  off by default), `maxLockedBytes` (largest table for a step that blocks
  writes; default no limit), `lockWait` (seconds per attempt, default 5),
  `maxRetries` (default 10), and `tables: {<table>: {the same keys}}`. Read
  the project's setting with `msm.get_project_information`; it is changed in
  the MariaDB extension (an agent sets limits per deployment instead).
- **Per deployment:** `online_alter=` takes the same keys. The most specific
  value wins, and the deployment's over the project's at the same level, so
  `{"enabled": false}` runs every ALTER as written except of the tables the
  project's `tables` entries turn on.
- **When no allowed step can run an ALTER**, the deployment stops with
  `NeedsExternalToolError`: the statements before it have run and the schema
  stays at `0.0.0`. Use `backup=True` so it can be restored. On Galera an ALTER
  of a table over `galeraMaxBytes` that is not INSTANT stops this way unless
  `nboLock` is set, `galeraMaxBytes` raised or online ALTER turned off for it.

## Guidelines

- Follow the table-design defaults in mariadb-schema-management when adding tables.
- Deploy the **generated** script only; never a hand-edited deployment file.
- Keep `verify` on (the default): its fingerprint makes the next drift check
  fast and lets it run without `mariadb-lsp`.
- Use `backup=True` for production upgrades so a failure is recoverable.
- On large tables or Galera, check the project's `onlineAlter` before an
  upgrade; set the limits that depend on the environment with `online_alter=`.
- Upgrades are only possible along the released-version chain — if a server is on
  a version with no update script leading toward the target, the deployment will
  refuse it. Ensure every release was prepared with its update script filled.
- A schema the project refers to is never created by the deployment: deploy
  with `check_references=True` so a missing one is found before anything
  runs (see "Referenced schemas").
- Upgrade shared servers (staging, production) with `check_drift=True`, and
  stop and ask the user when it finds drift (see "Drift check").
- Re-running the same version is safe (idempotent objects re-create cleanly; the
  create/upgrade dispatcher is version-guarded).

## See Also

- `mariadb-schema-management` — lifecycle overview and full section model.
- `mariadb-schema-management-release` — generating the deployment script this step runs.
- `mariadb-schema-management-develop` — the development script releases are cut from.
- `mariadb-schema-management-referenced-schemas` — the other schemas `check_references` looks for, and keeping them in step with the server.
