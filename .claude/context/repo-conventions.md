# Repo conventions

[← Project Context](../PROJECT_CONTEXT.md)

## Remotes

- **`origin`** = `mariadb-corporation/ai-plugins`, the source of truth; *our* PRs are opened here.
- **`fork`** = `MariaDB/ai-plugins`, the public tracking fork and the install-facing org the READMEs name (`mariadb/ai-plugins`). The remote can go missing from a clone — check `git remote -v`. Use the canonical casing `git@github.com:MariaDB/ai-plugins.git`: GitHub prints "This repository moved" on every push to a differently-cased URL (fetches and the web UI accept both). The lowercase references in READMEs and manifests stay, since users only fetch.
- **The fork is the community front door**: community issues and PRs are filed on `mariadb/ai-plugins`, then transferred by hand and landed on `origin`. The DevHub's GitHub/Issues links point there deliberately.
- **The Hermes catalog pins commits of the fork** (the public repo), so a commit must be on `fork/main` before a catalog entry can name it — `/release` step 12 checks this.

## Fork sync

- The fork's `main` is the same commit as `origin/main`; a sync is a **fast-forward** of `fork/main` to `origin/main` (diff empty), done by `/release` after each release.
- **Never sync by cherry-pick**: a cherry-picked fork leaves the next merge conflicting. If a sync conflicts and the fork holds nothing `origin` lacks, resetting `fork/main` with `--force-with-lease` is the fix — the user's call.

## DevHub hosting

- Both repos could serve the DevHub from GitHub Pages (`main` + `/docs`), but a custom domain belongs to one repo. **Only the fork's Pages serves `ai-plugins.mariadb.org`** (DNS: CNAME to `mariadb.github.io`); `origin`'s Pages is off. `mariadb.github.io/ai-plugins/` 301s to the domain. With no CNAME claimed, the site would fall back to `mariadb.github.io/ai-plugins/`, where `baseurl: ""` 404s every asset.

## Branches and PRs

- **Delete a merged branch only after comparing its head against the `headRefOid` GitHub merged**: a squash merge leaves the branch commits unreachable from `main`, so `git branch -d` refuses them (and `-D` skips the very check you want).
- **Transferring a fork PR**: `git fetch fork pull/<N>/head:fork-pr-<N>`, branch from `origin/main`, **cherry-pick only the contributor's commits** (`git log main..fork-pr-<N>` also lists the fork's sync commits, which stay out). Cherry-pick keeps the original author and date. Our fixes go on top as separate commits, never amended into theirs. The PR body opens with `Transferred from MariaDB/ai-plugins#<N> by @<login>`, then their description; close the fork PR with a link once ours merges. Rebasing onto a `main` that moved needs the overlaps checked by hand — a clean rebase can silently revert newer edits in a restructured file.
- **Rebasing an open PR means a force-push**, which auto mode blocks: ask the user first, and push with `--force-with-lease=<branch>:<old head>`. After a rebase of a skill PR, re-run `scripts/sync-skills.sh`: the vendored copies and the `skills_synced` count in each `skills-source.json` must match the new `main`.
- **No `Co-Authored-By` lines in commit messages** (the user's rule for all repos; it overrides the harness's attribution reminder). A squash merge needs an explicit `--subject`/`--body`, or GitHub copies such lines from the branch commits.
- Commits and PRs that touch only `.claude/` or docs may carry `[bypass-ci]` in the subject or PR title: `.github/workflows/bypass-ci.yml` (called by every `*-test.yml`) then skips the static and db jobs, for a PR by its title and for a push by the commit message or the branch's open PR's title; scheduled and manual runs are never skipped; checkpoints are committed straight to `main` when the user says so.

## Releases

- Annotated tags `v<version>` (`v`-prefixed, while manifests and CHANGELOG headings use the bare version), subject `MariaDB AI Plugins <version>`, pushed to `origin` **and** `fork` as the same object; each published as a **prerelease** on both repos with the tag body as notes. The full flow, incl. CHANGELOGs in every plugin and the Hermes catalog bump, is `.claude/commands/release.md`. Tags start at `v26.9.0`; earlier versions have none.
- A feature PR that changes what a plugin does adds its entry to a `## [Unreleased]` section at the top of each affected plugin's CHANGELOG; `/release` step 6 carries it into the version's section. Put a new entry first under `### Changed`: a parallel PR that appends after the existing entries then merges without a conflict. When two PRs did conflict there, keep both entries.
- **Release ai-plugins only after a MariaDB Shell release carries all the shell-side work its skills teach** (the user's rule). So a skill PR may merge before the shell change it teaches is released; the skills mark such features "newer than <last shell release>", and `/release` raises the shell floor to the release that has them.
