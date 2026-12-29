# Upgrading from 1.x to 2.0.0

[![English](https://img.shields.io/badge/lang-English-red)](/i18n/en_US/UPGRADING.md)
[![繁體中文](https://img.shields.io/badge/lang-繁體中文-blue)](/i18n/zh_TW/UPGRADING.md)

This guide is for downstream users of FIST framework data or the STIX bundle. Framework development and publishing are described in the [handbook](/i18n/en_US/HANDBOOK.md) and the [release process](/i18n/en_US/RELEASE.md).

2.0.0 changes object ids, some field values, and some technique names. If downstream code treats old ids, the old `source_name`, old tactic names, or old technique names as stable keys, those mappings must be updated.

## Breaking changes

### a. All STIX object ids changed

What changed: every object id in the bundle was regenerated. `attack-pattern` and `course-of-action` now use the exchange-specification dedup key. Other types and relationships now use stable UUIDv4 values.

Why: the old algorithm did not meet the exchange specification rules for object ids.

What downstream users should do: stop using 1.x STIX ids. Map old ids to new ids with [docs/migration/stix-id-map.md](/docs/migration/stix-id-map.md). The algorithm is described in [docs/migration/stix-id-rules.md](/docs/migration/stix-id-rules.md).

### b. Framework `source_name` changed from `FIST` to `fist`

What changed: the framework's own `external_references` now use lowercase `fist` as `source_name`. `kill_chain_name` is also `fist`.

Why: the exchange specification requires the fraud-domain `source_name` to be `fist`.

What downstream users should do: match the framework reference with `source_name == "fist"`. Do not look for `FIST`. The technique id is still in `external_id`.

### c. `phase_name` and `x_mitre_shortname` are now English lowercase kebab case

What changed: these two fields no longer use the Chinese tactic name. They now use the tactic English name in lowercase kebab case.

The nine values are:

- `reconnaissance`
- `content-development`
- `delivery`
- `lure-and-manipulation`
- `command-and-control`
- `execution`
- `reinforcement-and-expansion`
- `concealment-and-removal`
- `proceeds-transfer`

Why: the exchange specification requires `phase_name` to be a stable English short name, not a display name in Chinese.

What downstream users should do: if you filter kill chain or tactics by the Chinese tactic name, switch to the nine values above. The Chinese name is still in the tactic object's `name`.

### d. `attack-pattern` `name` now has an id prefix

What changed: exported technique names now use the form `[id] name`, for example `[T0001] 搜尋封閉資源`.

Why: the exchange specification requires the attack-pattern name to include the framework id.

What downstream users should do: do not use the full `name` as a unique key. Use the `external_id` whose `source_name` is `fist`.

### e. `x_fist_id`, `x_fist_version`, and `x_mitre_id` were removed

What changed: exported objects no longer include these three custom fields.

Why: `x_fist_id` and `x_fist_version` were not registered in the exchange specification field list. `x_mitre_id` was filled with the FIST id, which is not the original use of that field.

What downstream users should do:

- Read the technique id from `external_id`
- Read the version from the build output `version.json`, or from the GitHub Release tag
- Stop reading `x_mitre_id`

### f. 15 techniques were renamed. Ids did not change

What changed: the Chinese names below were rewritten. The ids stayed the same.

| Id | Old name | New name |
| --- | --- | --- |
| T0017.001 | 利用貪婪 | 以高報酬利誘 |
| T0017.002 | 利用感情脆弱 | 建立情感依附 |
| T0017.003 | 利用生理需求 | 以性或健康相關誘因引誘 |
| T0017.004 | 利用信任 | 騙取信任 |
| T0017.005 | 利用緊張 | 製造時間壓力 |
| T0017.006 | 利用恐懼 | 恐嚇施壓 |
| T0018 | 利用被害人行為習慣 | 利用慣常行為模式 |
| T0018.001 | 利用缺乏安全意識 | 利用資訊不對等 |
| T0018.002 | 利用日常行為 | 利用日常活動或習慣操作 |
| T0018.003 | 利用服從性 | 假借權威要求配合 |
| T0018.004 | 利用安全疲勞/貪圖方便 | 以省略安全步驟為誘因 |
| T0020.004 | 利用遵守法律 | 假借法律義務施壓 |
| T0020.005 | 利用宗教信仰 | 假借宗教名義 |
| T0020.006 | 利用善心捐款 | 假借公益勸募 |
| T0039 | 利用被害者人際網路 | 誘導受害者引介親友 |

Why: names now state what the offender did. They no longer use victim weaknesses as technique names.

What downstream users should do: if you matched techniques by Chinese name, switch to the id or the new name.

## Additions

- Techniques `T0063` Induce Actions Under Fake Transaction Verification, `T0064` Request Screen Sharing or Remote Control, and `T0065` Extort Victims with Intimate Images
- English names and English descriptions for framework records. All 53 tools have an English name
- Links from techniques to mitigations, detection components, and tools
- 10 fraud types
- 22 scripts
- 165 case statistics in `evidence/165-2026/`
- Scripts and fraud types that have at least one script are exported as STIX `grouping`. This representation is a trial and may change after the exchange specification defines it

## Known differences from the exchange specification

- Relationship objects omit `start_time` and `stop_time`. The framework YAML has no observation interval for these relationships. The specification forbids guessing times that the source did not provide, so export leaves these fields out.
- PAP markings are not added. PAP is not a STIX 2.1 standard vocabulary.
- TLP markings reuse the STIX 2.1 standard object. The id currently used is `marking-definition--613f2e26-407d-48c7-9eca-b8e91df99dc9`.
- The fraud domain currently marks `grouping` as unused. This framework exports scripts and types as a trial, using only STIX 2.1 standard properties.
- The specification dedup key for `grouping` includes `name`, `context`, and `created`. This branch keeps the existing rule and assigns a stable UUIDv4 from the registry, so the id does not change when `created` changes.
- Trial `grouping` objects use TLP CLEAR, the same marking as the other public framework objects. The specification default for unlisted objects is AMBER.
- Script membership in a fraud type and a family is written in `labels` as `category:<vocabulary value>`, `category-secondary:<vocabulary value>`, and `family:<family_id>`. The specification does not define this label format. Type membership is also expressed by the type `grouping` `object_refs`.
- Script-to-technique `relationship` objects are not added. The specification relationship tables do not list `grouping` to `attack-pattern`, and STIX 2.1 has no standard stage-order property. Stage order is written as a numbered list in `description`.

## Known limitations

- Technique `platforms` are filled only for the 4 techniques whose definitions themselves limit the platform: `T0013` and `T0021` use `android` and `iOS`; `T0012.002` and `T0049.005` use `IaaS`. Other techniques stay empty because their definitions do not limit a vocabulary platform.
- Technique `permissions` stay empty. This field reuses the ATT&CK operating-system privilege vocabulary (`Administrator`, `root`, `User`) and describes the system privilege needed to execute a technique. Most fraud techniques act on people rather than gaining system privilege, so the concept does not apply.
- `T0063`, `T0064`, and `T0065` now have mitigation and detection links. Tools stay empty because the current tool list has no item that clearly matches these three techniques.
- `OTHER` has no scripts. STIX `grouping` requires a non-empty `object_refs` list, so this type remains a vocabulary value and is not exported as an object.
- The STIX representation of fraud types and scripts is a trial. The exchange specification fraud domain currently does not use grouping, and the representation may change after the specification defines it.
- Limits of the case statistics are described in [evidence/165-2026/METHODS.en.md](/evidence/165-2026/METHODS.en.md).
- PyPI publishing has not resumed. Use the command-line tool from source.
