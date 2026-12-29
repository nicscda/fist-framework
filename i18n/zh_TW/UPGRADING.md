# 從 1.x 升級到 2.0.0

[![English](https://img.shields.io/badge/lang-English-blue)](/i18n/en_US/UPGRADING.md)
[![繁體中文](https://img.shields.io/badge/lang-繁體中文-red)](/i18n/zh_TW/UPGRADING.md)

這份說明給使用 FIST 框架資料或 STIX bundle 的下游。框架本身的開發與發布見 [開發手冊](/i18n/zh_TW/HANDBOOK.md) 與 [發布流程](/i18n/zh_TW/RELEASE.md)。

2.0.0 改了物件 id、部分欄位名稱與手法名稱。若下游把舊 id、舊 `source_name`、舊戰術名或舊手法名稱當成穩定鍵，升級後必須改對應。

## 破壞性變更

### a. 所有 STIX 物件 id 改變

改了什麼：bundle 裡的物件 id 全部重算。`attack-pattern` 與 `course-of-action` 改用交換規格的 dedup key。其餘型別與關係改用穩定 UUIDv4。

為什麼：舊算法不符合交換規格對物件 id 的要求。

下游要做什麼：不要再使用 1.x 的 STIX id。用對照表把舊 id 換成新 id。對照表在 [docs/migration/stix-id-map.md](/docs/migration/stix-id-map.md)。算法說明在 [docs/migration/stix-id-rules.md](/docs/migration/stix-id-rules.md)。

### b. 自身參照的 `source_name` 由 `FIST` 改為 `fist`

改了什麼：框架自己寫入 `external_references` 的 `source_name` 改為小寫 `fist`。`kill_chain_name` 也是 `fist`。

為什麼：交換規格要求詐騙領域的 `source_name` 為 `fist`。

下游要做什麼：比對自身參照時改查 `source_name == "fist"`，不要再查 `FIST`。手法編號仍在 `external_id`。

### c. `phase_name` 與 `x_mitre_shortname` 改為英文小寫連字號

改了什麼：這兩個欄位不再使用中文戰術名，改為戰術英文名的小寫連字號。

九個值：

- `reconnaissance`
- `content-development`
- `delivery`
- `lure-and-manipulation`
- `command-and-control`
- `execution`
- `reinforcement-and-expansion`
- `concealment-and-removal`
- `proceeds-transfer`

為什麼：交換規格要求 `phase_name` 使用穩定的英文短名，而不是顯示用的中文名稱。

下游要做什麼：若用中文戰術名過濾 kill chain 或戰術，改用上列九個值。中文名稱仍在戰術物件的 `name`。

### d. `attack-pattern` 的 `name` 加上編號前綴

改了什麼：手法匯出名稱改為 `[編號] 名稱`，例如 `[T0001] 搜尋封閉資源`。

為什麼：交換規格要求 attack-pattern 名稱帶框架編號。

下游要做什麼：不要再用完整 `name` 當唯一鍵。請改用 `external_references` 裡 `source_name` 為 `fist` 的 `external_id`。

### e. 移除 `x_fist_id`、`x_fist_version`、`x_mitre_id`

改了什麼：匯出物件不再帶這三個自訂欄位。

為什麼：`x_fist_id` 與 `x_fist_version` 未列入交換規格的欄位登錄。`x_mitre_id` 被填成 FIST 編號，不符合該欄位原本的用途。

下游要做什麼：

- 手法編號改讀 `external_id`
- 版本號改讀建置產出的 `version.json`，或 GitHub Release 的 tag
- 不要再讀 `x_mitre_id`

### f. 15 個手法改名，編號不變

改了什麼：下列手法的中文名稱改寫。編號沒有改。

| 編號 | 舊名 | 新名 |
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

為什麼：名稱改寫加害者做了什麼，不再用被害人弱點當手法名稱。

下游要做什麼：若用中文名稱對應手法，改用編號，或改對新名稱。

## 新增內容

- 手法 `T0063` 以假交易驗證為由誘導操作、`T0064` 要求螢幕分享或遠端操控、`T0065` 以私密影像威脅勒索
- 各類資料補上英文名稱與英文描述。53 個工具都有英文名稱
- 手法到緩解措施、偵測元件與工具的連結
- 詐騙類型 10 筆
- 劇本 22 筆
- 165 案件數據，放在 `evidence/165-2026/`
- 劇本與有劇本的詐騙類型匯出為 STIX `grouping`。這是試行表示法，待交換規格定義後可能調整

## 與交換規格的已知差異

- 關係物件不填 `start_time` 與 `stop_time`。框架 YAML 沒有這些關係的觀察起訖時間。規格要求不得猜測來源未提供的時間，所以匯出時省略這兩個欄位。
- 未加入 PAP 標記。PAP 不是 STIX 2.1 標準詞彙。
- TLP 標記沿用 STIX 2.1 的標準物件。目前使用的 id 是 `marking-definition--613f2e26-407d-48c7-9eca-b8e91df99dc9`。
- 詐騙領域目前把 `grouping` 標為不使用。本框架以試行方式匯出劇本與類型，只用 STIX 2.1 標準屬性。
- `grouping` 的規格 dedup key 含 `name`、`context`、`created`。本輪依分支既有規則，用登記檔配發穩定 UUIDv4，避免 `created` 變動時 id 跟著改。
- 試行 `grouping` 與其他公開框架物件一樣標 TLP CLEAR。規格對未列物件的預設是 AMBER。
- 劇本所屬類型與五大類型寫在 `labels`，格式為 `category:<詞彙值>`、`category-secondary:<詞彙值>`、`family:<family_id>`。規格沒有規定這類 label 格式。類型歸屬同時由類型 `grouping` 的 `object_refs` 表達。
- 不另建劇本到手法的 `relationship`。規格關係表沒有 `grouping` 到 `attack-pattern`，STIX 2.1 也沒有標準的階段序屬性。階段順序寫在 `description` 的編號清單。

## 已知限制

- 手法 `platforms` 只填定義本身就限定平台的 4 筆：`T0013`、`T0021` 為 `android` 與 `iOS`，`T0012.002`、`T0049.005` 為 `IaaS`。其餘手法的定義沒有限定詞彙表中的平台，所以維持空陣列。
- 手法 `permissions` 維持空白。這個欄位沿用 ATT&CK 的作業系統權限詞彙（`Administrator`、`root`、`User`），描述執行手法所需的系統權限。多數詐騙手法是對人的操作，不是取得系統權限，所以這個概念不適用。
- `T0063`、`T0064`、`T0065` 已補緩解措施與偵測元件。工具仍空白，因為現有工具清單沒有能直接對上這三個手法的項目。
- `OTHER` 沒有任何劇本。STIX `grouping` 要求非空的 `object_refs`，所以這個類型只作為詞彙保留，不另建物件。
- 詐騙類型與劇本的 STIX 表示法是試行版。交換規格的詐騙領域目前未使用 grouping，待規格定義後可能調整。
- 案件數據的限制見 [evidence/165-2026/METHODS.md](/evidence/165-2026/METHODS.md)。
- PyPI 尚未恢復發佈。請從原始碼使用命令列工具。
