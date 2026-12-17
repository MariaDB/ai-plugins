# Next steps

[← Project Context](../PROJECT_CONTEXT.md)

1. **Turn on "Enforce HTTPS" on the fork's Pages settings** — until then `mariadb.github.io/ai-plugins/` 301s to `http://` and plain-http visits aren't upgraded.
2. **Hero code cut-off on phones — finish or decide not to.** The longest sample line is ~391px of monospace against a ~278px panel at 390px, so no box-model change closes it. Options: (a) wrap long lines below the threshold (`white-space: pre-wrap` + a hanging indent) — the only one that shows everything at 320px; (b) shorten the sample in `docs/index.html`; (c) keep the horizontal scroll, which the `…` marker announces.
3. (Optional, a11y) **Make scrollable code blocks keyboard-reachable** — `tabindex="0"` + an accessible name, on every code block of the site.
4. **Check that the x86 Windows package of the current shell runs `mcp start-server`** (pywin32, see gotchas); only ARM64 is verified. (Hermes' `INSTALLER_COMMIT` now pins the mariadb-shell v26.11.3 commit, which has the installers' concurrency fix of PR #123; the next `/release` carries that move to the catalog entry, step 12.)
5. **Once a stable (non-prerelease) `mariadb-shell` release exists**, drop the prerelease guidance from the main README and the plugin READMEs; the launcher's prerelease fallback stays useful.
6. **Reference docs**: generate the MCP Tool Reference from the plugin's docstrings, document `rest.*`/`restd.*` once a shell release ships the renamed groups, then port to mariadb-docs. Ordered list in [reference docs](docs-ref.md#next-steps).
7. **SE video**: decide the pause after "MariaDB" (166 ms now; a 60 ms A/B clip is in the gitignored work dir). If the user prefers 60 ms, generalize `tts.py`'s `{pause:S}` into a marker that resizes the natural gap without speaking a comma. Before it goes beyond SE: the user watches it in full with sound and Marketing signs off on logo/colours; if it should be downloadable, attach the mp4 to a GitHub release (or Git LFS) rather than committing it (~52 MB).
8. (Optional) Propagate the REST/MSM e2e steps to the opencode suite (codex has them; pi can reach the server through codemode).
9. (Optional) Teach CI to use `run_tests.py` — needs a `mariadb-shell` on the runner.
10. (Optional) Verify the Hermes docs' Windows path (`.cmd` launcher) on a machine with enough disk for Hermes (~1.4 GB); it is untested.
11. **Harden `scripts/sync-skills.sh`**: sort with `LC_ALL=C` so the manifest order is the same on every machine (see gotchas), and make it work with jq 1.6, where `include` is a reserved word — it fails there after deleting the vendored skills (restore with `git checkout`).
12. **When a MariaDB Shell release ships the referenced-schema tools** (`msm.import_schema_reference`, `compare_schema(reference=)`, `check_references`, the linked-project rename), replace "newer than 26.12.1" in the MSM skills and "later than 26.12.1" in `docs-ref/.../msm-tools.md` with that release, and raise the launchers' shell floor with `/release` if agents should get them by default.
13. **When the launcher lock flake recurs**, read the launchers' `took/released/left the lock` lines in the test's failure output to find who removed the lock.
