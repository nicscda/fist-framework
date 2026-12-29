# STIX 物件 id 規則（規格 v2026.12.28）

本檔記錄框架匯出的每一種 STIX 型別，規格要求 `id` 如何產生，以及本輪實作採用的算法。規格書未改。

條文位置皆相對於 `disinfo-threat-intel-spec` tag `v2026.12.28`。

## 共通規則

- 所有物件 id 格式為 `<type>--<UUID>`。見 `docs/core/mechanisms/id-dedup.md` 第十二章開頭。
- SDO 的 wire ID **必須**為 UUIDv4。見 `id-dedup.md` §12.1、§12.5；`compliance-checklist.md` C.6。
- SRO 的 wire ID **必須**為 UUIDv4。見 `id-dedup.md` §12.1、§12.6；C.6。
- 生產端**可**以該型別的 dedup key（UUIDv5）作為 wire ID。見 `id-dedup.md` §12.1.1；C.6 除外條款。
- 本框架對已定義 dedup key 的型別採用 §12.1.1 的除外條款；其餘型別使用穩定 UUIDv4，登記於 `registry/stix-ids.yaml`。

## 各型別

| 匯出型別 | 規格角色 | 規格要求的 id | 條文位置 | 本框架算法 |
| --- | --- | --- | --- | --- |
| `attack-pattern` | SDO | wire ID 為 UUIDv4；生產端可以 dedup key 作為 wire ID。dedup key 為 `UUIDv5(OASIS, JCS({"external_id","source_name"}))`，值照錄。詐騙領域 `source_name` 為 `fist`。 | `id-dedup.md` §12.1、§12.1.1、§12.5.1；ADR-023；`docs/domains/fraud/f3-mapping.md`；C.6 | 以 dedup key 作為 wire ID |
| `course-of-action` | SDO | wire ID 為 UUIDv4；生產端可以 dedup key 作為 wire ID。dedup key 優先 `x_mitre_id`，否則 `name` 經 `.toLowerCase().trim()`。 | `id-dedup.md` §12.1、§12.1.1、§12.5.1；C.6；測試向量 TV26a／TV26b | 已移除 `x_mitre_id`，以正規化後的 `name` 計算 dedup key 並作為 wire ID |
| `identity` | SDO | UUIDv4。本版未定義 dedup key。 | `id-dedup.md` §12.1、§12.5、§12.5.1 未列表；C.6 | 登記檔 `identity:<框架編號>` |
| `tool` | SDO | UUIDv4。本版未定義 dedup key。 | 同上 | 登記檔 `tool:<框架編號>` |
| `note` | SDO | UUIDv4。本版未定義 dedup key。 | 同上 | 登記檔 `note:<框架編號>` |
| `grouping` | SDO | wire ID 為 UUIDv4；生產端可以 dedup key 作為 wire ID。dedup key 為 `name`、`context`、`created`。 | `id-dedup.md` §12.1、§12.1.1、§12.5.1；C.6 | 試行匯出依分支既有規則，使用登記檔 `grouping:<框架編號>` 的穩定 UUIDv4，避免 `created` 變動時 id 跟著改 |
| `relationship` | SRO | UUIDv4。 | `id-dedup.md` §12.1、§12.6；C.6 | 登記檔 `relationship:<關係型別>:<起點框架編號>:<終點框架編號>` |
| `marking-definition`（TLP） | Meta | TLP:CLEAR 使用 STIX 標準固定 id `marking-definition--613f2e26-407d-48c7-9eca-b8e91df99dc9`。 | `docs/core/mechanisms/tlp-pap.md`「TLP marking-definition（固定 ID 清單）」 | 沿用 `stix2.TLP_WHITE`（與 TLP:CLEAR 同一枚 id） |
| `marking-definition`（著作權聲明） | Meta | STIX 2.1 要求合法 UUID；本規格 C.6 未把 marking-definition 列為 SDO／SRO。 | STIX 2.1 §7.2；C.6 未列 | 登記檔 `marking-definition:copyright`，UUIDv4 |
| `x-mitre-data-component` | 自訂型別 | 規格未定義此型別。 | 規格物件清單無此型別 | 登記檔，UUIDv4 |
| `x-mitre-data-source` | 自訂型別 | 規格未定義此型別。 | 同上 | 登記檔，UUIDv4 |
| `x-mitre-tactic` | 自訂型別 | 規格未定義此型別。 | 同上 | 登記檔，UUIDv4 |
| `x-mitre-matrix` | 自訂型別 | 規格未定義此型別。 | 同上 | 登記檔，UUIDv4 |

框架目前不匯出 SCO。SCO 的 UUIDv5 規則見 `id-dedup.md` §12.2，本輪不適用。

## 建置決定性

同一份 YAML 與同一份 `registry/stix-ids.yaml` 重跑時，除 bundle 頂層 `id` 外，物件內容相同。登記檔缺項時，一般建置失敗並列出缺鍵；`fist allocate-ids -R data` 或 `fist build --allocate-ids` 才配發新的 UUIDv4。既有登記值不得改寫。
