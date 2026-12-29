# FIST Command-Line Tool

[![English](https://img.shields.io/badge/lang-English-red)](/i18n/en_US/src/README.md)
[![繁體中文](https://img.shields.io/badge/lang-繁體中文-blue)](/i18n/zh_TW/src/README.md)

This package reads framework YAML, validates the data, and produces a STIX bundle plus site JSON.

## How to install now

PyPI publishing is currently unavailable. The public repository has no publish credentials, and the publish workflow fails. Publishing is planned to resume after the package is renamed.

Use the source tree in this repository. You need Python 3.12 or later, and uv `0.12.1`. If the local uv version differs, use `uvx uv@0.12.1`.

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli --help
```

After a source install, the `fist` command may fail to import the package. Use `python3 -m src.cli`. If the system has no `python` command, do not rewrite this as `python`.

## Usage example

From the repository root:

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli add -R data --output-dir data
uvx uv@0.12.1 run --frozen python3 -m src.cli build -R data --clean --output-dir out
```

`add` is interactive. The default `--output-dir` is `out`. To write new files into `data/`, you must pass `--output-dir data`.

After a successful build, the STIX bundle is `out/bundle.json`.

After adding an object that needs a stable STIX id:

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli allocate-ids -R data
```

## Configuration

When the same setting is provided by more than one source, the CLI uses this order, highest first:

| Priority | Source | How to set | Example |
| --- | --- | --- | --- |
| 1 | CLI options | Command flags | `--base-url <URL>` |
| 2 | Environment variables | System or CI | `FIST_BASE_URL=<URL>` |
| 3 | Custom `.env` | Environment file | `FIST_BASE_URL=<URL>` |
| 4 | Custom YAML | Configuration file | `base_url: <URL>` |
| 5 | Defaults | Built-in | Varies by field |

### Core environment variables

| Variable | Default | Description |
| --- | --- | --- |
| `FIST_YAML_FILE` | | Custom configuration file path |
| `FIST_PROJECT_NAME` | `FIST` | Framework identifier. Export converts it to lowercase kebab case for `source_name` and `kill_chain_name` |
| `FIST_BASE_URL` | `https://nicscda.github.io/fist-framework` | Base URL of the site |
| `FIST_SUBFOLDER` | | Output subdirectory and site subpath. Empty means the root |
| `FIST_ARTIFACT` | `bundle.json` | STIX bundle output filename |
| `LANGUAGE` | | Interface language. Supports `en` and `zh_TW` |

## Key commands

| Command | Description | Key options |
| --- | --- | --- |
| `add` | Interactive wizard to create a framework data file | `-R`, `--output-dir`, `--auto-increment/--no-auto-increment` |
| `allocate-ids` | Assign stable UUIDv4 values for STIX objects that need them | `-R` |
| `build` | Validate data and export the STIX bundle plus site JSON | `-R`, `--output-dir`, `--clean/--no-clean`, `--allocate-ids` |
| `config` | Manage the local configuration file | `list`, `edit`, `reset` |
| `transl` | Manage gettext translations | `--build/--no-build`, `--compile/--no-compile` |

Show detailed options:

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli --help
uvx uv@0.12.1 run --frozen python3 -m src.cli build --help
```

`transl` needs GNU gettext, including `xgettext`, `msginit`, and `msgfmt`.
