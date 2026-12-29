# FIST Framework

[![English](https://img.shields.io/badge/lang-English-red)](/i18n/en_US/README.md)
[![繁體中文](https://img.shields.io/badge/lang-繁體中文-blue)](/i18n/zh_TW/README.md)

FIST is a technique framework organized around the fraud activity lifecycle. Data is stored as YAML. It can be built into a STIX 2.1 bundle and a documentation site.

New contributors should start with the [handbook](/i18n/en_US/HANDBOOK.md). For upgrades from 1.x, read the [upgrading guide](/i18n/en_US/UPGRADING.md). Publishing to the public repository is described in the [release process](/i18n/en_US/RELEASE.md).

## Contents

Current counts in `data/`:

| Kind | Count | Location |
| --- | ---: | --- |
| Phases | 4 | `data/phases/` |
| Tactics | 9 | `data/tactics/` |
| Techniques (active) | 162 | `data/techniques/` |
| Techniques (revoked) | 4 | `data/techniques/` |
| Mitigations | 12 | `data/mitigations/` |
| Detection sources | 4 | `data/detections/` |
| Detection components | 36 | `data/detections/` |
| Tools | 53 | `data/tools/` |
| Fraud types | 10 | `data/categories/` |
| Scripts | 22 | `data/scripts/` |

There are 166 techniques in total. The revoked techniques are `T0010`, `T0010.001`, `T0010.002`, and `T0010.003`. Revoked records stay in the repository and the bundle, marked `revoked`.

Fraud types and scripts appear on the site and in the build JSON. They are also exported as STIX `grouping` objects. This representation is a trial and may change after the exchange specification defines it.

## What 2.0.0 added

- English names and English descriptions for framework records. All 53 tools have an English name.
- Fraud types and scripts.
- 165 case statistics in `evidence/165-2026/`. Original case-summary text is not included.
- Links from techniques to mitigations, detection components, and tools.
- STIX object ids generated according to the exchange specification. The mapping is in `docs/migration/stix-id-map.md`.

## Site and STIX download

- Public documentation site: <https://nicscda.github.io/fist-framework/>
- Public STIX bundle: download `bundle.json` from [fist-framework Releases](https://github.com/nicscda/fist-framework/releases)
- Development repository: <https://github.com/nicscda/fist-framework>
- Pull request preview: `https://nicscda.github.io/fist-framework-preview/pr-{PR number}`

GitHub Pages for the development repository is not a public reading entry point. Use the public documentation site.

## Relationship to the exchange specification

Techniques are represented as STIX `attack-pattern` objects. The framework's own reference is stored in `external_references`:

- `source_name` is `fist`
- `external_id` is the technique id, for example `T0001`

Tactic membership is stored in `kill_chain_phases`:

- `kill_chain_name` is `fist`
- `phase_name` is the tactic English name in lowercase kebab case, for example `reconnaissance`

The `attack-pattern` `name` uses the form `[id] name`, for example `[T0001] 搜尋封閉資源`.

Object ids follow the exchange specification. `attack-pattern` and `course-of-action` use the specification dedup key. Other types and relationships use stable UUIDv4 values recorded in `registry/stix-ids.yaml`. See `docs/migration/stix-id-rules.md`.

The bundle contains `attack-pattern`, `course-of-action`, `tool`, `identity`, `relationship`, `grouping`, `marking-definition`, and the existing MITRE custom types. Scripts and fraud types that have at least one script are exported as `grouping`. `OTHER` currently has no script and remains a vocabulary value only.

## Quick start

You need:

- Git
- Python 3.12 or later. If the system has no `python` command, use `python3`
- uv. `pyproject.toml` requires `==0.12.1`. If the version does not match, `uv sync` fails. Use `uvx uv@0.12.1`. Do not change the version requirement in the repository

Build from the repository root:

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli build -R data --clean --output-dir out
```

After a successful build:

- The STIX bundle is `out/bundle.json`
- Site JSON files are also in `out/`, for example `out/techniques.json` and `out/version.json`

Search whether a technique is in the bundle:

```sh
rg -n 'T0063' out/bundle.json
```

A local site build needs Ruby. The version is in `.ruby-version`. You can use the official Ruby image:

```sh
docker pull ruby:4.0.5
```

After the JSON build, assemble `docs/` and `out/` into a site directory, then run Jekyll. See the [handbook](/i18n/en_US/HANDBOOK.md).

## Sources and acknowledgements

- Scripts come from the fraud scripts compiled by the National Tsing Hua University team.
- Case statistics come from public cases on the 165 anti-fraud dashboard.
- The framework design references [MITRE ATT&CK®](https://attack.mitre.org).

This project references portions of the MITRE ATT&CK® framework.

© 2025 The MITRE Corporation. This work is reproduced and distributed with the permission of The MITRE Corporation.

THE MITRE CORPORATION DOES NOT ENDORSE ANY COMMERCIAL PRODUCT, PROCESS, OR SERVICE.

For complete terms, see: <https://attack.mitre.org/resources/terms-of-use/>

## License

This repository is licensed under the [MIT License](/LICENSE).
