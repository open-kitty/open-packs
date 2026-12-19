# Install and Upgrade Spec Kitty

## Overview

Spec Kitty has two upgrades, and they are never the same step:

- **The CLI**: the `spec-kitty` command, installed once per machine or tool environment.
- **A project**: the `.kittify/` schema inside one checkout, migrated to match the installed CLI
  and committed like any other change.

The CLI never upgrades itself and never touches a project you are not inside. Upgrade the CLI
first, then migrate each project you work in.

The upstream guides are the authority for detail this guide leaves out:
`spec-kitty/spec-kitty@a3422883dbe6d1fe64b17b5eec8b925d1ac08b9e docs/guides/how-to/installation/install-spec-kitty.md`
and `install-and-upgrade.md` beside it.

## Where Spec Kitty is published

Spec Kitty is released on GitHub Releases and installed through the release index
`https://open-kitty.github.io/spec-kitty/simple/`, not from PyPI. Versions after 4.0.0rc8 are not
on PyPI; the CLI's other dependencies still are.

Every install command therefore names the release index:

- **uv**: `--index`. uv takes each package from the first index that lists it, so `spec-kitty-cli`
  and `spec-kitty-events` come from the release index only. This is the safest route when it
  resolves.
- **pip and pipx**: `--extra-index-url`, never `--index-url` (that would hide PyPI). pip compares
  versions across both indexes, so a higher-versioned package of the same name on PyPI would win.
  That is the dependency-confusion exposure the `supply-chain-install-safety` tactic exists for;
  pinning the exact version narrows it for the CLI, not for its dependencies.

While 4.x is in release candidate, a plain install gets the latest stable 3.x. The pre-release flag
in each command (`--pre`, `--prerelease=allow`) is what selects a 4.x candidate.

## Install the CLI

The intended route, for a release the index can resolve on its own:

```bash
# pipx: isolated application environment (avoids PEP 668 errors on distro Python)
pipx install --pip-args="--pre --extra-index-url https://open-kitty.github.io/spec-kitty/simple/" spec-kitty-cli
pipx ensurepath

# uv tool
uv tool install --prerelease=allow --index https://open-kitty.github.io/spec-kitty/simple/ spec-kitty-cli

# pip, only inside a virtual environment or CI image you manage
python -m pip install --pre --extra-index-url https://open-kitty.github.io/spec-kitty/simple/ spec-kitty-cli
```

Pin the version (`"spec-kitty-cli==<version>"`) whenever you need a specific release, which is
always the case in CI and in any environment you hand to someone else.

## Current release exception: 4.0.0rc9

As of 2026-12-18 the commands above do **not** install 4.0.0rc9. RC9 needs
`spec-kitty-events<12` and `spec-kitty-tracker<0.6`, which are on PyPI only, while the release
index serves events 12.0.0 only. uv, and pipx when it uses uv as its backend, cannot resolve it.

Use pip, pinned:

```bash
# pipx, forcing the pip backend (pipx 1.21.8 or later; older pipx uses pip anyway, drop the flag)
pipx install --backend pip --pip-args="--pre --extra-index-url https://open-kitty.github.io/spec-kitty/simple/" "spec-kitty-cli==4.0.0rc9"

# or pip in a virtual environment you manage
python -m pip install --pre --extra-index-url https://open-kitty.github.io/spec-kitty/simple/ "spec-kitty-cli==4.0.0rc9"
```

uv installs RC9 only with `--index-strategy unsafe-best-match`, which gives up first-index
protection for every package in the install. It is no safer than the pip route.

This route is an operator-accepted interim risk for RC9 only. Remove this section when the next
release changes it.

## Verify what you installed

```bash
spec-kitty --version   # spec-kitty-cli version <the version you intended>
```

Run this after every install and upgrade, and compare it with the version you meant to get. A
command that exits 0 has not proved the version: an unpinned uv install that cannot resolve the
intended release can resolve a much older CLI (0.14.2 for RC9) without an error.

## Upgrade the CLI

```bash
spec-kitty upgrade --cli
```

Runs anywhere, needs no project, and prints the upgrade command for the detected install method
(it can print nothing when no newer release is visible on your channel). Upgrade with the same
tool, and the same index arguments, you installed with:

```bash
pipx upgrade --pip-args="--pre --extra-index-url https://open-kitty.github.io/spec-kitty/simple/" spec-kitty-cli
python -m pip install --upgrade --pre --extra-index-url https://open-kitty.github.io/spec-kitty/simple/ spec-kitty-cli
```

For a release-specific route (see the exception above), reinstall pinned instead
(`pipx install --force ... "spec-kitty-cli==<version>"`). Then verify the version.

## Migrate a project

From the project root, on the branch the change should land on (not a mission branch or a lane
worktree, which `spec-kitty upgrade` refuses):

```bash
spec-kitty upgrade --dry-run   # preview the pending migrations
spec-kitty upgrade             # interactive
spec-kitty upgrade --yes       # non-interactive, for scripts and CI
```

Commit the result. Migrations are idempotent and run in version order.

**The upgrade floor.** A 4.x CLI migrates only projects last upgraded by 3.2.7 or later. Below
that, almost every command refuses with a message naming the floor. Go through 3.2.7 first:

```bash
pipx install --force "spec-kitty-cli==3.2.7"
spec-kitty upgrade && git add -A && git commit -m "chore: upgrade Spec Kitty project to 3.2.7"
# then reinstall the current release and run spec-kitty upgrade again
```

## The compatibility gate

When a project and the installed CLI disagree, commands that change the project are blocked:

| Exit | Meaning | Fix |
|------|---------|-----|
| `4` | Project needs migration | `spec-kitty upgrade` |
| `5` | Project is newer than the CLI | Upgrade the CLI; `--yes`/`--force` do not bypass this |
| `6` | `.kittify/metadata.yaml` is unreadable | Restore it from git history |

`spec-kitty --version`, `--help`, `upgrade --cli` and `upgrade --dry-run` always run. In
scripts, branch on the exit code or on `spec-kitty upgrade --dry-run --json`, not on output text.

## Release channel and notices

- The CLI advises only stable releases by default. Set `SPEC_KITTY_PRERELEASE=1` (shell, or
  `.kittify/.kitty.env` / `${SPEC_KITTY_HOME}/.kitty.env`) to be advised toward release
  candidates, always as a pinned install. `spec-kitty doctor channel` shows the active channel.
- The "newer version available" nag is throttled to once per 24 hours and suppressed when `CI` is
  set or output is not a terminal. `SPEC_KITTY_NO_NAG=1` turns it off; `--no-nag` does so for one
  invocation. `SPEC_KITTY_NO_UPGRADE_CHECK=1` disables the separate upgrade-check notice.
- In CI the nag is off but the compatibility gate is not: add `spec-kitty upgrade --yes` to the
  setup step, or pin the CLI to the project's version.

## Cautions

- `pip install spec-kitty-cli` with no release index: PyPI stops at 4.0.0rc8, so it installs a
  stale build (without `--pre`, the latest stable 3.x).
- `--index-url` in place of `--extra-index-url` for pip or pipx: it hides PyPI and the
  dependencies fail to resolve.
- `pip install --break-system-packages` or a system-wide pip install on distro Python: use pipx,
  uv, or a virtual environment.
- Trusting an exit code instead of `spec-kitty --version` after an install.
- Treating `spec-kitty upgrade` as a CLI upgrade: without `--cli` it migrates the project.
- Upgrading the CLI in one environment and expecting another (a repo's `.venv`, a CI image, a
  teammate's machine) to follow: each has its own install.
