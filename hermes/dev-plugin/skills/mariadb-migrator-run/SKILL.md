---
name: mariadb-migrator-run
description: "Execute a MySQL-to-MariaDB migration with migrator.plan, migrator.run and migrator.resume — always plan first, omit `out` on a new run so a stale state.json cannot report every step SKIPPED at exit 0, check a finished run three ways (succeeded, every step DONE, the data actually on the target), read report.json/run.log in the artifacts directory, and hold the source baseline instead of publishing an interim report. Use when starting, timing out, resuming or diagnosing a migration run, or when a run reported success but nothing moved. Read mariadb-migrator first for the tools and preconditions."
---

# Migration — Plan, Then Run

```text
1. db.list_connections()                    # what may be named at all
2. migrator.set_config(mode=..., env=...)   # refused unless it is right
3. migrator.plan(mode=...)                  # executes nothing; validates
4. migrator.run(mode=...)                   # omit `out` — fresh directory
5. verify on the target with the db.* tools
```

Steps 1–2 are `mariadb-migrator-discovery` and `mariadb-migrator-configure`;
step 5 is `mariadb-migrator-verify`.

**Always `plan` first.** It costs nothing, reaches no server, and tells you
whether the mode and the configuration are complete — including which steps the
run will perform. Re-`plan` after every `merge=True` correction too.

**First, did the run stop at the load-failure gate?** `run` and `resume` are
invoked with `MIGRATOR_BLOCK_ON_LOAD_FAILURES=1` every time, so when the source
holds objects the target will reject, the run stops **before moving any data**
and the result carries `load_failures` with `decision_required: true`. That is a
precheck result, **not a tool error**: `succeeded` is false, `exit_code` is 1,
and nothing is wrong with the invocation. Do not retry, diagnose or "fix" it.

- **Show the operator the `load_failures.findings`** (and say which objects, in
  their words), then ask: fix them on the source, or go ahead anyway.
- **Fix on the source** → start a **new** `migrator.run` afterwards (omit `out`).
- **Go ahead** → call `migrator.run` again, or `migrator.resume` with the same
  `out` to keep steps already done, with `accept_load_failures=true`. The listed
  objects will then fail to load, and the target is left partly migrated.
- **Only the operator's explicit yes sets `accept_load_failures`.** Not "the user
  said run it" in the original request, and not so that the run gets past a stop.
- `plan` executes nothing, so it cannot show this gate; it only appears on
  `run`/`resume`.
- **`load_failures.detail` is the file that holds the findings — read it.** It
  is the path from the orchestrator's `Detail:` line, or, when the stop was
  recognised from `report.json` alone, `<install_dir>/<out_dir>/precheck/load_fail_objects.tsv`.
  Read the file; do not assume its columns.
- **`findings` can be empty, and `detail` can be `null`.** `findings` are the
  lines the orchestrator printed in its `LOAD FAILURES:` block, so a short list
  is the gate's headline, not the whole assessment, and a stop recognised from
  `report.json` alone has none. An empty `findings` is not "nothing found": read
  the `detail` file. If `detail` is `null` (the output named the gate but no
  `Detail:` file), read `load_failure_report.txt` and `report.json` under
  `<install_dir>/<out_dir>` instead. Those two also hold the complete, classed
  report.
- **The gate is recognised from either signal:** the printed
  `Stopping: MIGRATOR_BLOCK_ON_LOAD_FAILURES=1` line, or `report.json` carrying
  `Stopped at the load-failure gate.` So the decision can come back even when
  that line never reached the output. Treat it the same way.

**`resume` re-gates.** In modes 1, 2 and 4 the gate sits on the `precheck` step
and fires again even when that step is already marked `DONE`, so a resume can
stop at the gate where the first invocation went through. (Mode 3 is different:
its gate is inside `staged_load` and `dump_only` never reaches it — see
`mariadb-migrator-modes`.) Report it as a precheck result, not as the resume failing, and take the
operator through the same decision.

**Then check a run three ways**, because any one of them can pass while the
migration did nothing:

1. `succeeded is True` and `exit_code == 0` (a gate stop is neither — see above);
2. **every step in `report` has `status: "DONE"`** — all `SKIPPED` means a reused
   `out` directory, and the run exited 0;
3. the data is actually on the target — query it.

The run returns `out_dir`, `install_dir` and the parsed `report`; the run's own
`report.json` and `run.log` live in `<install_dir>/<out_dir>` and are the real
diagnosis when a step fails. `stdout`/`stderr` are only the tail.

The default timeout is one hour. A large migration can outrun it; the artifacts
directory is returned either way, so a run that is stopped can be picked up with
`migrator.resume(mode=..., out=<the same out_dir>)`. `out` is required for
`resume` and must stay relative to the install directory.

What `resume` does **not** resume is the data copy inside mode 2 — see
`mariadb-migrator-modes` before promising restartability.

## While a large run is still in progress

On a large migration, it's reasonable to gather the source-side baseline
(counts, silent-loss checks) while `run` is still working in the
background — that data doesn't change once the dump has started, so
collecting it early is efficient. But **collect it silently and hold it —
don't publish it as an interim report.** A standalone "here's what the
source looks like" table, or a rundown of which silent-loss risks were
ruled out, is noise while the actual outcome is still unknown, and it
duplicates work the operator will read again in the final report anyway.

Say only that the run is in progress and roughly what it's moving (e.g. "59M
rows, still running") if anything at all — hold everything else (the
baseline table, the silent-loss check results) for the **final comparison
table** in `mariadb-migrator-verify`, once the run completes and there's a
target side to put next to it. The source numbers you gathered early become
the "Source" column then; nothing about them needs to be said twice.

## See Also

- `mariadb-migrator` — the overview: tools, preconditions, modes at a glance.
- `mariadb-migrator-configure` — the configuration `plan` validates.
- `mariadb-migrator-modes` — mode 2's resume caveat and mode 3's phases.
- `mariadb-migrator-verify` — the verification and report that follow a run.
- `mariadb-migrator-troubleshooting` — what a failure message means and what to set.
- `mariadb-migrator-verify` — also reads the reserved-word findings from the assess report.
