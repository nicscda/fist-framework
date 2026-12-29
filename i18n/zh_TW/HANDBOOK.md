# FIST 開發手冊

[![English](https://img.shields.io/badge/lang-English-blue)](/i18n/en_US/HANDBOOK.md)
[![繁體中文](https://img.shields.io/badge/lang-繁體中文-red)](/i18n/zh_TW/HANDBOOK.md)

這份手冊給第一次接手這個倉庫的人。讀完應能在本機建置資料、新增一筆手法，並知道變更如何進入公開倉庫。

發布步驟見 [發布流程](/i18n/zh_TW/RELEASE.md)。貢獻與 PR 見 [如何貢獻](/i18n/zh_TW/CONTRIBUTING.md)。從 1.x 升級見 [升級說明](/i18n/zh_TW/UPGRADING.md)。

## 三個倉庫

日常只改開發倉庫。公開倉庫由同步流程覆蓋，不要把日常開發直接推到公開倉庫。

| 倉庫 | 角色 |
| --- | --- |
| [fist-framework-dev](https://github.com/nicscda/fist-framework) | 開發用。開分支、改資料與程式、開 PR。 |
| [fist-framework](https://github.com/nicscda/fist-framework) | 公開發布用。由維護者手動跑 Asset Sync 更新。合進開發倉庫的 `main` 不會自動出現在這裡。 |
| [fist-framework-preview](https://github.com/nicscda/fist-framework-preview) | PR 預覽用。非 draft 的 PR 會把預覽頁推到這裡。PR 關閉後，對應的 `pr-編號` 目錄會被刪除。 |

內容流向：

1. 在開發倉庫開分支並合併進 `main`。
2. 維護者在開發倉庫手動執行 Asset Sync，把檔案同步到公開倉庫。
3. 公開倉庫的 release-please 開出發版 PR。合併後產生 GitHub Release，並部署公開文件站。

預覽網址：

`https://nicscda.github.io/fist-framework-preview/pr-{PR編號}`

公開文件站：

`https://nicscda.github.io/fist-framework/`

## 環境準備

需要 Git、Python 3.12 以上、uv。本機建網站還需要 Ruby，版本見 `.ruby-version`。

若系統沒有 `python` 指令，使用 `python3`。透過 uv 執行時，可以使用 `uv run ... python`。目前從原始碼安裝後，`fist` 指令可能無法匯入套件。本機請用 `python3 -m src.cli`。

`pyproject.toml` 要求 uv `==0.12.1`。若本機 `uv --version` 不是這個版本，改用：

```sh
uvx uv@0.12.1 --version
uvx uv@0.12.1 run --frozen python3 -m src.cli --help
```

### Git 身分與簽章

組織規則要求：

- commit 作者信箱必須符合 `@nics.nat.gov.tw`，或 bot 的 `[bot]@users.noreply.github.com`
- commit 必須簽章

用 SSH 金鑰簽章的設定步驟：

```sh
git config --global gpg.format ssh
git config --global user.signingkey ~/.ssh/id_ed25519.pub
git config --global commit.gpgsign true
git config --global user.email 'your-account@nics.nat.gov.tw'
```

把同一把公鑰登記成 GitHub 的簽章金鑰：

1. 打開 GitHub → Settings → SSH and GPG keys → New SSH key
2. Key type 選 Signing Key
3. 貼上公鑰內容

也可以用已登入且具備對應權限的 GitHub CLI：

```sh
gh ssh-key add ~/.ssh/id_ed25519.pub --type signing --title "signing key"
```

`gh` 需要的權限範圍至少包括 `repo`、`read:org`、`workflow`。若要用 CLI 登記簽章金鑰，還需要 `admin:ssh_signing_key`。

```sh
gh auth status
```

## 組織規則

以下規則來自目前的 GitHub ruleset，不是舊文件。只描述規則本身。

### 分支名稱

分支名稱必須符合：

`main`，或 `feature/`、`bugfix/`、`hotfix/`、`test/` 加上小寫英數與連字號。

格式：

```text
^(main|(feature|bugfix|hotfix|test)/[a-z0-9]+(-[a-z0-9]+){0,3})$
```

例如 `feature/docs-rewrite`。

### Commit 訊息

Commit 訊息與合格的 PR 標題使用同一套格式：

- 類型為 `build`、`chore`、`ci`、`docs`、`feat`、`fix`、`perf`、`refactor`、`revert`、`style`、`test`
- 可加範圍，例如 `docs(handbook)`
- 冒號後可接 gitmoji
- 主旨以小寫英文字母開頭
- 主旨最多約 50 個字元
- 主旨結尾不是句點

例如：

```text
docs(handbook): rewrite setup and data model
```

`CHANGELOG.md` 受路徑限制，不要手動改。

### PR 內文

PR 內文必須包含四個段落。檢查腳本接受中文或英文標題。

| 段落 | 通過條件 |
| --- | --- |
| 說明 / Description | 去掉註解後至少有一行非空白內容 |
| 變更類型 / Type of change | 至少勾選一項 |
| 驗證測試 / How Has This Been Tested? | 去掉註解後至少有一行非空白內容。若不適用，可寫 `N/A` |
| 自我檢核 / Checklist | 所有核取項目都已勾選 |

請使用倉庫提供的 PR 範本，不要刪除這四個標題。

### 合併條件

目前合併 `main` 需要：

- 至少 1 位核准
- 程式碼擁有者審查
- 推送新 commit 後，先前的核准會失效
- 未歸屬變更需要額外核准
- 討論串都已解決
- 必要檢查通過：`Lint Code`、`Check PR Body`
- 必要部署完成：`github-preview-pages`
- 分支與 `main` 保持最新

`data/*` 可由具寫入權限的人審查。其餘路徑的程式碼擁有者是 `@nicscda/fist-team`。

## 資料模型

每一筆資料是一個 YAML 檔。共用欄位：

| 欄位 | 意義 |
| --- | --- |
| `type` | 資料種類，不可改成別的種類 |
| `id` | 框架編號 |
| `name` | 中文名稱 |
| `name_en` | 英文名稱 |
| `description` | 中文描述 |
| `description_en` | 英文描述 |
| `external_references` | 外部參考 |
| `contributors` | 貢獻者 |
| `revoked` | 是否已廢止 |
| `created` / `modified` | 由 git 歷史推得，編輯時不必填 |

各種類的額外欄位：

| 種類 | 目錄 | 額外欄位 |
| --- | --- | --- |
| 階段 | `data/phases/` | 無 |
| 戰術 | `data/tactics/` | `phase_id` |
| 手法 | `data/techniques/` | `tactic_id`、`platforms`、`permissions`、`tools`、`mitigations`、`detection` |
| 緩解措施 | `data/mitigations/` | 無 |
| 偵測來源 | `data/detections/` | `platforms`、`collection_layers` |
| 偵測元件 | `data/detections/` | 編號形如 `D0001.001` |
| 工具 | `data/tools/` | `platforms`、`tool_types`、`tool_version` |
| 詐騙類型 | `data/categories/` | `inclusion`、`exclusion`、`judgment_order` 及對應英文欄位 |
| 劇本 | `data/scripts/` | `family_id`、`family_name`、`family_name_en`、`category_id`、`category_secondary`、`case_types`、`case_types_en`、`stages`、修訂說明 |
| 筆記 | `data/notes/` | `note_types`、`related_ids`。目前沒有筆記檔 |
| 貢獻者 | `data/contributors/` | 個人或組織欄位 |

手法的 `platforms` 只在定義本身限定平台時填寫。`permissions` 沿用作業系統權限詞彙，對多數詐騙手法不適用，維持空白。

### STIX id 登記檔

`registry/stix-ids.yaml` 保存需要穩定 UUIDv4 的物件 id。已寫入的值不得改寫。

新增需要登記的物件後：

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli allocate-ids -R data
```

一般建置若發現缺鍵會失敗。只有 `allocate-ids` 或 `build --allocate-ids` 會配發新的 UUIDv4。`attack-pattern` 與 `course-of-action` 使用規格 dedup key，不靠這份登記檔產生 id。

## 日常操作

### 新增或修改手法

1. 從最新 `main` 開符合命名規則的分支。
2. 複製範本 `i18n/zh_TW/templates/technique.yaml`，或使用互動指令：

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli add -R data --output-dir data
```

`add` 的 `--output-dir` 預設是 `out`。要把檔案寫進 `data/`，必須加上 `--output-dir data`。

3. 填寫 `id`、`name`、`name_en`、`tactic_id`、`description`、`description_en`。子手法編號必須接在父手法後面。
4. 空陣列寫 `[]`。廢止時設 `revoked: true`。
5. 若新增了需要登記的物件，先跑 `allocate-ids`。
6. 本機驗證後開 PR。

其他種類同樣放在 `data/` 對應目錄，範本在 `i18n/zh_TW/templates/` 與 `i18n/en_US/templates/`。

### 本機驗證

YAML 可對照 `.schema.json`。建置本身也會驗證資料。至少執行：

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli build -R data --clean --output-dir out
```

成功會印出匯入筆數，並寫出 `out/bundle.json`。搜尋手法：

```sh
rg -n 'T0063' out/bundle.json
```

程式檢查：

```sh
uvx uv@0.12.1 run --frozen ruff check .
uvx uv@0.12.1 run --frozen black --check .
uvx uv@0.12.1 run --frozen flake8 --config .github/linters/.flake8 src
uvx uv@0.12.1 run --frozen isort --check-only .
uvx uv@0.12.1 run --frozen mypy .
```

拼字檢查：

```sh
uvx codespell==2.4.3 --config .github/linters/.codespellrc
```

### 本機建置與預覽網站

先建置 JSON：

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli build -R data --clean --output-dir out
```

再組成網站目錄。這一步就是 Makefile 的 `assemble`：把 `docs/` 複製到 `site/`，再把 `out/` 放到 `site/_data/pages/`。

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

網站外掛會讀 `docs/_data/locales/`。倉庫裡已有 `zh-TW.yml` 與 `en-US.yml`，分別連到 `i18n/zh_TW/locale.yaml` 與 `i18n/en_US/locale.yaml`。重新編譯翻譯需要 GNU gettext。只預覽現有網站時，不必重跑翻譯。

本機若沒有符合版本的 Ruby，可用官方映像。不要讓容器直接寫工作樹時，先把倉庫複製到暫存目錄再掛載：

```sh
docker pull ruby:4.0.5
docker run --rm -v "$PWD":/work -w /work -e BUNDLE_PATH=/work/vendor/bundle ruby:4.0.5 \
  bash -lc 'bundle install && bundle exec jekyll build --source site'
```

Makefile 的 `serve` 目標使用 `bundle exec jekyll serve --source site`。只產生 STIX bundle 時不需要 Ruby。

`make start` 會呼叫本機的 `uv`。若本機 uv 不是 `0.12.1`，這個目標會失敗。

## 內容撰寫準則

- 名稱與描述寫加害者做了什麼，不寫被害人的弱點。
- 中英文同步更新。
- 英文名稱使用標題式寫法，不換行。
- 不得放入案件原文、被害人姓名、電話、帳號或其他個人資料。
- 案件數據只放彙總與方法說明，不放摘要原文。

## 常見的檢查失敗

| 現象 | 處理 |
| --- | --- |
| codespell 誤判專有名詞或縮寫 | 確認不是真的拼錯。若是誤判，把詞加入 `.github/linters/.codespellrc` 的忽略清單 |
| YAML 格式失敗 | 對照 `.schema.json`。字串含冒號或換行時改用引號，或多行區塊 |
| Markdown 行過長 | `.github/linters/.markdown-lint.yml` 的行長上限是 400 |
| Ruby 風格失敗 | 依 `.github/linters/.rubocop.yml` 修正 `docs/_plugins/` |
| PR 內文缺段或未勾選 | 補齊四個段落。說明與驗證測試不可空白。變更類型至少勾一項。自我檢核必須全部勾選 |

## STIX 匯出規則摘要

- 手法匯出為 `attack-pattern`，`name` 為 `[編號] 名稱`
- 自身參照的 `source_name` 為 `fist`，`external_id` 為框架編號
- `kill_chain_name` 為 `fist`
- `phase_name` 與戰術的 `x_mitre_shortname` 為戰術英文名的小寫連字號
- 緩解措施匯出為 `course-of-action`
- 物件 id 依交換規格產生
- 關係物件目前不填起訖日期
- 未加入 PAP 標記
- TLP 標記沿用 STIX 2.1 標準物件
- 劇本匯出為 `grouping`。`name` 為 `[劇本編號] 名稱`，`context` 為 `unspecified`，`object_refs` 指向該劇本用到的手法並去重
- 劇本 `description` 以編號清單寫出各階段的順序、標題、說明與手法編號。不另建劇本到手法的 `relationship`，因為規格關係表沒有這條關係，STIX 2.1 也沒有標準的階段序屬性
- 劇本 `labels` 使用 `category:<詞彙值>`、`category-secondary:<詞彙值>`、`family:<family_id>`
- 至少有一套劇本的詐騙類型匯出為 `grouping`。`name` 為 `[詞彙值] 中文名`，例如 `[CHARITY] 慈善捐款`。自身參照的 `external_id` 使用規格詞彙值，例如 `CHARITY`。`context` 為 `unspecified`。`object_refs` 收攏主分類或次分類屬於該類型的劇本
- 沒有劇本的類型不建 `grouping`，只作為詞彙保留。目前是 `OTHER`
- 劇本與類型的 `grouping` id 由登記檔配發穩定 UUIDv4，鍵為 `grouping:<編號>`
- 詐騙類型與劇本的 STIX 表示法是試行版。交換規格的詐騙領域目前未使用 grouping，待規格定義後可能調整

詐騙類型與劇本也會建成網站 JSON：`categories.json`、`scripts.json`。
