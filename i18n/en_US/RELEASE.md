# Release Process

[![English](https://img.shields.io/badge/lang-English-red)](/i18n/en_US/RELEASE.md)
[![繁體中文](https://img.shields.io/badge/lang-繁體中文-blue)](/i18n/zh_TW/RELEASE.md)

This document explains how to publish changes from the development repository to the public repository. Day-to-day work is described in the [handbook](/i18n/en_US/HANDBOOK.md).

Merging to `main` in `fist-framework-dev` does not update `fist-framework`. Someone must run **Asset Sync** in the development repository.

## Two version lines

| | Development repository `fist-framework-dev` | Public repository `fist-framework` |
| --- | --- | --- |
| Purpose | Internal development | Public release |
| Current version | Read `.github/release-please/.release-please-manifest.json` in the development repository | Read the same manifest path in the public repository |
| Who bumps the version | release-please opens a pull request after merge to `main` | The `Release-As` footer written by Asset Sync, then release-please in the public repository |
| Documentation site | Not a public reading entry point | <https://nicscda.github.io/fist-framework/> |

The two `.github/release-please/.release-please-manifest.json` files are versioned separately. If the public repository already has this manifest, sync does not overwrite it.

The public version is set by Asset Sync `release_as`:

- If you pass `X.Y.Z`, the sync commit gets `Release-As: X.Y.Z`
- If you leave `-`, the script reads the public manifest and increments the patch number
- Do not put `Release-As` in the commit message. The script rejects that

The sync commit message must be `feat:` or `fix:` so release-please opens a release pull request. `docs:`, `chore:`, and `build:` usually update files without opening a new release.

## What counts as a breaking change

The following changes break existing downstream consumers. The public version should then bump the major number:

- STIX object ids change
- The framework `source_name` changes
- `phase_name` or tactic `x_mitre_shortname` changes
- A technique is removed or renumbered
- The `attack-pattern` `name` format changes
- A custom field that downstream code uses is removed

Adding techniques, descriptions, or links is usually not breaking. If downstream code treats names or old ids as stable keys, read the [upgrading guide](/i18n/en_US/UPGRADING.md) first.

## Steps

### 1. Merge in the development repository

1. Create a branch from the latest `main`, make the change, and validate locally.
2. Open a pull request, wait for checks and review, then merge to `main`.
3. Confirm that the data to publish is on `main` in the development repository.

Local build:

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli build -R data --clean --output-dir out
```

release-please in the development repository may open an internal release pull request. That is not required for a public release. Asset Sync copies files from the branch or tag you select.

### 2. Start the sync

On the GitHub website:

1. Open `fist-framework-dev` → **Actions** → **Asset Sync** → **Run workflow**
2. Set **Use workflow from** to a ref that already contains the current `sync.yml`, usually `main`
3. Fill in the inputs and run the workflow

| Input | Value |
| --- | --- |
| `target_repository` | `fist-framework` |
| `co_authors` | `-` if not needed |
| `commit_message` | Default: `feat: :rocket: sync framework assets to production`. It must match the commit message rule, and must not contain `Release-As` |
| `release_as` | The public version to publish, for example the next major version. Leave `-` to increment only the current public patch number |
| `action` | Choose `sync` first |

Terminal:

```sh
gh workflow run sync.yml \
  --repo nicscda/fist-framework \
  --ref main \
  -f target_repository=fist-framework \
  -f co_authors=- \
  -f commit_message='feat: :rocket: sync framework assets to production' \
  -f release_as=X.Y.Z \
  -f action=sync
```

Replace `X.Y.Z` with the public version to publish. This command starts a workflow. Only the person responsible for the release should run it.

After a successful sync:

- The public `main` branch should contain a sync commit
- The commit footer should contain `Release-As: X.Y.Z`
- A new GitHub Release usually does not exist yet

### 3. Check the public release pull request

After sync, release-please in the public repository should open a pull request titled like `chore(main): :bookmark: release X.Y.Z`.

Before merge, confirm:

- CHANGELOG and the `pyproject.toml` version match the version you intend to publish
- The data files to publish are in the public repository
- If the version is not the expected value, do not merge. Check `Release-As` on the sync commit

### 4. Merge the release pull request

Merge that release pull request in the public repository. After merge, the matching tag and GitHub Release should appear.

### 5. Documentation site deploy

**Pages Build and Deploy** in the public repository runs when a Release is published, not on every push. It:

1. Checks out that tag
2. Builds the data and the site
3. Uploads `bundle.json` to that Release
4. Deploys GitHub Pages

### 6. Post-release checks

- [ ] The public documentation site shows this version
- [ ] `bundle.json` can be downloaded from that Release
- [ ] If object ids changed, `docs/migration/stix-id-map.md` still maps old ids to new ids
- [ ] Chinese and English pages open, with no obvious missing pages

## Which files sync overwrites

`sync.sh` copies files from the development repository to the public repository, and rewrites repository names and Pages URLs in selected documents and settings.

These paths are not synced:

- `.cursor/*`
- `.github/**/preview.*`
- `.github/**/sync.*`
- `.github/copilot-instructions.md`
- `.github/dependabot.yml`
- `.github/scripts/_*`
- `.vscode/*`
- `CHANGELOG.md`
- `CITATION.cff`
- If the public repository already has `.github/release-please/.release-please-manifest.json`, that file is not overwritten

The public CHANGELOG, CITATION, and version manifest therefore stay under public-repository maintenance.

## Common errors

| Symptom | Likely cause | What to do |
| --- | --- | --- |
| Public files updated, but no new Release | The sync commit used `docs:`, `chore:`, or `build:` | Sync again with a `feat:` or `fix:` message, and set `release_as` |
| The release pull request has the wrong version | `release_as` was left as `-`, or filled incorrectly | Do not merge. Sync again with the correct `release_as` |
| Sync fails with Duplicate tag | `release_as` points at a tag that already exists | Use a version that has not been published |
| Sync fails because the commit message does not match | The message does not match the ruleset | Use a valid `feat:` or `fix:` subject |
| Sync fails because `Release-As` is in the footer | The version was written into `commit_message` | Put the version only in `release_as` |
| Preview page returns 404 | The pull request was just opened, or is still a draft | Wait for deploy. Draft, release-please, and dependabot pull requests do not get a preview |
| Asset Sync fails with a permission error | The App credentials for sync are missing | Ask someone with organization access. Do not put keys in the repository |
| The public site is missing data added in this release | **Use workflow from** selected an old ref | Select a branch or tag that already contains that data |

## PyPI

The public repository currently has no PyPI publish credentials. The `PyPI Publish` workflow runs after a Release is published, but the latest runs failed. Publishing is planned to resume after the package is renamed.

Until then, do not treat PyPI install as a working way to get the tool. Use the source tree. See the [package notes](/i18n/en_US/src/README.md).
