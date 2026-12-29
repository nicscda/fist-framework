# FIST 框架

[![English](https://img.shields.io/badge/lang-English-blue)](/i18n/en_US/README.md)
[![繁體中文](https://img.shields.io/badge/lang-繁體中文-red)](/i18n/zh_TW/README.md)

FIST 是一套以詐騙活動生命週期整理的手法框架。資料以 YAML 保存，可建成 STIX 2.1 bundle，也可建成文件網站。

第一次參與開發請讀 [開發手冊](/i18n/zh_TW/HANDBOOK.md)。從 1.x 升級請讀 [升級說明](/i18n/zh_TW/UPGRADING.md)。發布到公開倉庫請讀 [發布流程](/i18n/zh_TW/RELEASE.md)。

## 內容概覽

目前 `data/` 的筆數如下。手法合計 166 筆，其中現行 162 筆、已廢止 4 筆。

| 種類 | 筆數 | 位置 |
| --- | ---: | --- |
| 階段 | 4 | `data/phases/` |
| 戰術 | 9 | `data/tactics/` |
| 手法（現行） | 162 | `data/techniques/` |
| 手法（已廢止） | 4 | `data/techniques/` |
| 緩解措施 | 12 | `data/mitigations/` |
| 偵測來源 | 4 | `data/detections/` |
| 偵測元件 | 36 | `data/detections/` |
| 工具 | 53 | `data/tools/` |
| 詐騙類型 | 10 | `data/categories/` |
| 劇本 | 22 | `data/scripts/` |

已廢止手法是 `T0010`、`T0010.001`、`T0010.002`、`T0010.003`。廢止資料仍留在倉庫與 bundle 中，並標 `revoked`。

詐騙類型與劇本會出現在網站與建置 JSON，也會匯出成 STIX `grouping` 物件。這是試行表示法，待交換規格定義後可能調整。

## 2.0.0 新增的內容

- 各類資料補上英文名稱與英文描述。53 個工具都有英文名稱。
- 新增詐騙類型與劇本。
- 新增 165 案件數據，放在 `evidence/165-2026/`。案件摘要原文未收錄。
- 補上手法到緩解措施、偵測元件與工具的連結。
- STIX 物件 id 改依交換規格產生。對照表在 `docs/migration/stix-id-map.md`。

## 網站與 STIX 下載

- 公開文件站：<https://nicscda.github.io/fist-framework/>
- 公開 STIX bundle：在 [fist-framework Releases](https://github.com/nicscda/fist-framework/releases) 下載 `bundle.json`
- 開發倉庫：<https://github.com/nicscda/fist-framework>
- PR 預覽：`https://nicscda.github.io/fist-framework-preview/pr-{PR編號}`

開發倉庫的 GitHub Pages 目前不能當成公開閱讀入口。對外閱讀請用公開文件站。

## 與交換規格的關係

手法以 STIX `attack-pattern` 表示。自身參照寫在 `external_references`：

- `source_name` 為 `fist`
- `external_id` 為手法編號，例如 `T0001`

戰術對應寫在 `kill_chain_phases`：

- `kill_chain_name` 為 `fist`
- `phase_name` 為戰術英文名的小寫連字號，例如 `reconnaissance`

`attack-pattern` 的 `name` 格式為 `[編號] 名稱`，例如 `[T0001] 搜尋封閉資源`。

物件 id 依交換規格產生。`attack-pattern` 與 `course-of-action` 使用規格的 dedup key。其餘型別與關係使用 `registry/stix-ids.yaml` 登記的穩定 UUIDv4。細節見 `docs/migration/stix-id-rules.md`。

bundle 內含 `attack-pattern`、`course-of-action`、`tool`、`identity`、`relationship`、`grouping`、`marking-definition`，以及既有的 MITRE 自訂型別。劇本與有劇本的詐騙類型匯出為 `grouping`。`OTHER` 目前沒有劇本，只作為詞彙保留。

## 快速開始

需要：

- Git
- Python 3.12 以上。若系統沒有 `python` 指令，使用 `python3`
- uv。`pyproject.toml` 要求 `==0.12.1`。版本不符時，`uv sync` 會失敗。改用 `uvx uv@0.12.1`，不要改倉庫裡的版本要求

在倉庫根目錄建置：

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli build -R data --clean --output-dir out
```

成功後：

- STIX bundle 在 `out/bundle.json`
- 網站用 JSON 也在 `out/`，例如 `out/techniques.json`、`out/version.json`

搜尋某個手法是否已進入 bundle：

```sh
rg -n 'T0063' out/bundle.json
```

本機要看網站時需要 Ruby，版本見 `.ruby-version`。可用官方 Ruby 映像：

```sh
docker pull ruby:4.0.5
```

建置 JSON 之後，還要把 `docs/` 與 `out/` 組成網站目錄，再交給 Jekyll。步驟見 [開發手冊](/i18n/zh_TW/HANDBOOK.md)。

## 資料來源與致謝

- 劇本源自清華大學團隊整理的詐騙劇本。
- 案件數據來自 165 打詐儀表板的公開案例。
- 框架設計參考 [MITRE ATT&CK®](https://attack.mitre.org)。

本專案引用 MITRE ATT&CK® 框架之部分內容。

© 2025 The MITRE Corporation. This work is reproduced and distributed with the permission of The MITRE Corporation.

The MITRE Corporation 並未對本專案之任何衍伸商業產品、流程或服務提供認可或背書。

完整使用條款見：<https://attack.mitre.org/resources/terms-of-use/>

## 授權

本倉庫以 [MIT License](/LICENSE) 授權。
