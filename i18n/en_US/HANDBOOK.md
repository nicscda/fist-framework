# FIST Handbook

[![English](https://img.shields.io/badge/lang-English-red)](/i18n/en_US/HANDBOOK.md)
[![繁體中文](https://img.shields.io/badge/lang-繁體中文-blue)](/i18n/zh_TW/HANDBOOK.md)

This handbook is for someone taking over the repository for the first time. After reading it, you should be able to build the data locally, add a technique, and know how a change reaches the public repository.

Release steps are in the [release process](/i18n/en_US/RELEASE.md). Contribution and pull request rules are in [How to Contribute](/i18n/en_US/CONTRIBUTING.md). Upgrades from 1.x are in the [upgrading guide](/i18n/en_US/UPGRADING.md).

## The three repositories

Make day-to-day changes only in the development repository. The public repository is overwritten by the sync process. Do not push daily work directly to the public repository.

| Repository | Role |
| --- | --- |
| [fist-framework-dev](https://github.com/nicscda/fist-framework) | Development. Create branches, edit data and code, open pull requests. |
| [fist-framework](https://github.com/nicscda/fist-framework) | Public release. A maintainer updates it by running Asset Sync. Merging to `main` in the development repository does not update it automatically. |
| [fist-framework-preview](https://github.com/nicscda/fist-framework-preview) | Pull request previews. A non-draft pull request publishes preview pages here. When the pull request closes, the matching `pr-number` directory is removed. |

How content moves:

1. Open a branch in the development repository and merge it into `main`.
2. A maintainer runs Asset Sync in the development repository to copy files to the public repository.
3. release-please in the public repository opens a release pull request. After merge, a GitHub Release is created and the public documentation site is deployed.

Preview URL:

`https://nicscda.github.io/fist-framework-preview/pr-{PR number}`

Public documentation site:

`https://nicscda.github.io/fist-framework/`

## Environment setup

You need Git, Python 3.12 or later, and uv. A local site build also needs Ruby. The version is in `.ruby-version`.

If the system has no `python` command, use `python3`. Inside uv, `uv run ... python` works. After a source install, the `fist` command may fail to import the package. Use `python3 -m src.cli` locally.

`pyproject.toml` requires uv `==0.12.1`. If local `uv --version` is different, use:

```sh
uvx uv@0.12.1 --version
uvx uv@0.12.1 run --frozen python3 -m src.cli --help
```

### Git identity and signing

Organization rules require:

- The commit author email must match `@nics.nat.gov.tw`, or a bot `[bot]@users.noreply.github.com` address
- Commits must be signed

SSH signing setup:

```sh
git config --global gpg.format ssh
git config --global user.signingkey ~/.ssh/id_ed25519.pub
git config --global commit.gpgsign true
git config --global user.email 'your-account@nics.nat.gov.tw'
```

Register the same public key as a GitHub signing key:

1. Open GitHub → Settings → SSH and GPG keys → New SSH key
2. Set Key type to Signing Key
3. Paste the public key

You can also use GitHub CLI if the logged-in token has the required permission:

```sh
gh ssh-key add ~/.ssh/id_ed25519.pub --type signing --title "signing key"
```

`gh` needs at least the `repo`, `read:org`, and `workflow` scopes. Registering a signing key with the CLI also needs `admin:ssh_signing_key`.

```sh
gh auth status
```

## Organization rules

The rules below come from the current GitHub rulesets, not from older documents. This section describes the rules only.

### Branch names

A branch name must be `main`, or `feature/`, `bugfix/`, `hotfix/`, or `test/` followed by lowercase letters, digits, and hyphens.

Pattern:

```text
^(main|(feature|bugfix|hotfix|test)/[a-z0-9]+(-[a-z0-9]+){0,3})$
```

Example: `feature/docs-rewrite`.

### Commit messages

Commit messages and accepted pull request titles use the same format:

- The type is `build`, `chore`, `ci`, `docs`, `feat`, `fix`, `perf`, `refactor`, `revert`, `style`, or `test`
- An optional scope is allowed, for example `docs(handbook)`
- A gitmoji may follow the colon
- The subject starts with a lowercase English letter
- The subject is at most about 50 characters
- The subject does not end with a period

Example:

```text
docs(handbook): rewrite setup and data model
```

`CHANGELOG.md` is path-restricted. Do not edit it by hand.

### Pull request body

The pull request body must contain four sections. The check script accepts Chinese or English headings.

| Section | Pass condition |
| --- | --- |
| Description / 說明 | At least one non-blank line remains after comments are removed |
| Type of change / 變更類型 | At least one option is checked |
| How Has This Been Tested? / 驗證測試 | At least one non-blank line remains after comments are removed. If not applicable, write `N/A` |
| Checklist / 自我檢核 | Every checkbox is checked |

Use the repository pull request template. Do not remove these four headings.

### Merge requirements

Merging to `main` currently requires:

- At least 1 approving review
- Code owner review
- Stale approvals are dismissed after a new push
- Extra approval for unattributed changes
- All review threads resolved
- Required checks: `Lint Code` and `Check PR Body`
- Required deployment: `github-preview-pages`
- The branch is up to date with `main`

`data/*` can be reviewed by anyone with write access. The code owner for other paths is `@nicscda/fist-team`.

## Data model

Each record is one YAML file. Shared fields:

| Field | Meaning |
| --- | --- |
| `type` | Record kind. Do not change it to another kind |
| `id` | Framework id |
| `name` | Chinese name |
| `name_en` | English name |
| `description` | Chinese description |
| `description_en` | English description |
| `external_references` | External references |
| `contributors` | Contributors |
| `revoked` | Whether the record is revoked |
| `created` / `modified` | Derived from git history. Editors do not fill these |

Extra fields by kind:

| Kind | Directory | Extra fields |
| --- | --- | --- |
| Phase | `data/phases/` | None |
| Tactic | `data/tactics/` | `phase_id` |
| Technique | `data/techniques/` | `tactic_id`, `platforms`, `permissions`, `tools`, `mitigations`, `detection` |
| Mitigation | `data/mitigations/` | None |
| Detection source | `data/detections/` | `platforms`, `collection_layers` |
| Detection component | `data/detections/` | Ids look like `D0001.001` |
| Tool | `data/tools/` | `platforms`, `tool_types`, `tool_version` |
| Fraud type | `data/categories/` | `inclusion`, `exclusion`, `judgment_order`, and the matching English fields |
| Script | `data/scripts/` | `family_id`, `family_name`, `family_name_en`, `category_id`, `category_secondary`, `case_types`, `case_types_en`, `stages`, revision notes |
| Note | `data/notes/` | `note_types`, `related_ids`. There are currently no note files |
| Contributor | `data/contributors/` | Individual or organization fields |

Technique `platforms` are filled only when the definition itself limits the platform. `permissions` reuse an operating-system privilege vocabulary and do not apply to most fraud techniques, so they stay empty.

### STIX id registry

`registry/stix-ids.yaml` stores stable UUIDv4 values for objects that need them. Do not rewrite an existing value.

After adding an object that needs a registry entry:

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli allocate-ids -R data
```

A normal build fails if a key is missing. Only `allocate-ids` or `build --allocate-ids` assigns a new UUIDv4. `attack-pattern` and `course-of-action` use the specification dedup key and do not take their ids from this registry.

## Daily work

### Add or edit a technique

1. Create a branch from the latest `main` that matches the naming rule.
2. Copy `i18n/en_US/templates/technique.yaml`, or use the interactive command:

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli add -R data --output-dir data
```

The default `--output-dir` for `add` is `out`. To write files into `data/`, you must pass `--output-dir data`.

3. Fill in `id`, `name`, `name_en`, `tactic_id`, `description`, and `description_en`. A sub-technique id must follow its parent id.
4. Write empty arrays as `[]`. Set `revoked: true` to revoke a record.
5. If you added an object that needs a registry entry, run `allocate-ids` first.
6. Validate locally, then open a pull request.

Other kinds go in the matching `data/` directory. Templates are in `i18n/zh_TW/templates/` and `i18n/en_US/templates/`.

### Local validation

YAML can be checked against `.schema.json`. The build also validates the data. At minimum, run:

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli build -R data --clean --output-dir out
```

A successful build prints the import counts and writes `out/bundle.json`. Search for a technique:

```sh
rg -n 'T0063' out/bundle.json
```

Code checks:

```sh
uvx uv@0.12.1 run --frozen ruff check .
uvx uv@0.12.1 run --frozen black --check .
uvx uv@0.12.1 run --frozen flake8 --config .github/linters/.flake8 src
uvx uv@0.12.1 run --frozen isort --check-only .
uvx uv@0.12.1 run --frozen mypy .
```

Spell check:

```sh
uvx codespell==2.4.3 --config .github/linters/.codespellrc
```

### Local site build and preview

Build the JSON first:

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli build -R data --clean --output-dir out
```

Then assemble the site directory. This is the Makefile `assemble` step: copy `docs/` to `site/`, then copy `out/` to `site/_data/pages/`.

```sh
python3 - <<'PY'
import os, shutil, pathlib
docs, out, site = pathlib.Path('docs'), pathlib.Path('out'), pathlib.Path('site')
shutil.rmtree(site, ignore_errors=True)
os.makedirs(site, exist_ok=True)
shutil.copytree(docs, site, dirs_exist_ok=True)
pages = site / '_data' / 'pages'
shutil.rmtree(pages, ignore_errors=True)
shutil.copytree(out, pages, dirs_exist_ok=True)
PY
```

The site plugin reads `docs/_data/locales/`. The repository already has `zh-TW.yml` and `en-US.yml`, linked to `i18n/zh_TW/locale.yaml` and `i18n/en_US/locale.yaml`. Recompiling translations needs GNU gettext. Previewing the current site does not require regenerating translations.

If the local Ruby version does not match, use the official image. To keep the container from writing into the working tree, copy the repository to a temporary directory and mount that copy:

```sh
docker pull ruby:4.0.5
docker run --rm -v "$PWD":/work -w /work -e BUNDLE_PATH=/work/vendor/bundle ruby:4.0.5 \
  bash -lc 'bundle install && bundle exec jekyll build --source site'
```

The Makefile `serve` target uses `bundle exec jekyll serve --source site`. Ruby is not required if you only need the STIX bundle.

`make start` calls the local `uv`. If local uv is not `0.12.1`, that target fails.

## Writing rules

- Names and descriptions state what the offender did. Do not describe victim weaknesses.
- Update Chinese and English together.
- English names use title case and stay on one line.
- Do not include original case text, victim names, phone numbers, account numbers, or other personal data.
- Case statistics may include aggregates and methods notes only. Do not include original summaries.

## Common check failures

| Symptom | What to do |
| --- | --- |
| codespell flags a proper noun or abbreviation | Confirm it is not a real spelling error. If it is a false positive, add the word to the ignore list in `.github/linters/.codespellrc` |
| YAML format failure | Check `.schema.json`. Quote strings that contain a colon, or use a multiline block |
| Markdown line too long | The line length limit in `.github/linters/.markdown-lint.yml` is 400 |
| Ruby style failure | Fix `docs/_plugins/` according to `.github/linters/.rubocop.yml` |
| Pull request body missing a section or checkbox | Fill in all four sections. Description and testing notes cannot be empty. Check at least one change type. Check every checklist item |

## STIX export summary

- Techniques are exported as `attack-pattern`. The `name` is `[id] name`
- The framework reference uses `source_name` `fist` and `external_id` equal to the framework id
- `kill_chain_name` is `fist`
- `phase_name` and the tactic `x_mitre_shortname` are the tactic English name in lowercase kebab case
- Mitigations are exported as `course-of-action`
- Object ids follow the exchange specification
- Relationship objects currently omit start and stop times
- PAP markings are not added
- TLP markings reuse the STIX 2.1 standard object
- Scripts are exported as `grouping`. The `name` is `[script id] name`, `context` is `unspecified`, and `object_refs` points to the unique techniques used by that script
- The script `description` lists each stage in order, with its title, explanation, and technique ids. Script-to-technique `relationship` objects are not added, because the specification relationship tables do not list that link and STIX 2.1 has no standard stage-order property
- Script `labels` use `category:<vocabulary value>`, `category-secondary:<vocabulary value>`, and `family:<family_id>`
- A fraud type with at least one script is exported as `grouping`. The `name` is `[vocabulary value] Chinese name`, for example `[CHARITY] 慈善捐款`. The self-reference `external_id` uses the specification vocabulary value, for example `CHARITY`. The `context` is `unspecified`. `object_refs` collects scripts whose primary or secondary type is that value
- A type with no scripts is not exported as `grouping` and remains a vocabulary value. This currently applies to `OTHER`
- Script and type `grouping` ids are stable UUIDv4 values from the registry, keyed as `grouping:<id>`
- The STIX representation of fraud types and scripts is a trial. The exchange specification fraud domain currently does not use grouping, and the representation may change after the specification defines it

Fraud types and scripts are also built into site JSON as `categories.json` and `scripts.json`.
