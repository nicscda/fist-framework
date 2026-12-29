# 發布流程

[![English](https://img.shields.io/badge/lang-English-blue)](/i18n/en_US/RELEASE.md)
[![繁體中文](https://img.shields.io/badge/lang-繁體中文-red)](/i18n/zh_TW/RELEASE.md)

這份文件說明如何把開發倉庫的變更發布到公開倉庫。日常開發見 [開發手冊](/i18n/zh_TW/HANDBOOK.md)。

合進 `fist-framework-dev` 的 `main` 不會自動更新 `fist-framework`。必須有人在開發倉庫手動執行 **Asset Sync**。

## 兩條版本線

| | 開發倉庫 `fist-framework-dev` | 公開倉庫 `fist-framework` |
| --- | --- | --- |
| 用途 | 內部開發 | 對外發布 |
| 目前版號 | 看開發倉庫 `.github/release-please/.release-please-manifest.json` | 看公開倉庫同一路徑的 manifest |
| 誰升版 | 合進 `main` 後，release-please 開 PR | Asset Sync 寫入的 `Release-As`，再由公開倉庫的 release-please 開 PR |
| 文件站 | 目前不能當成公開閱讀入口 | <https://nicscda.github.io/fist-framework/> |

兩邊的 `.github/release-please/.release-please-manifest.json` 分開計算。同步時若公開倉庫已有這份 manifest，就不會覆蓋它。

公開版號由 Asset Sync 的 `release_as` 決定：

- 填 `X.Y.Z` 時，同步 commit 會加上 `Release-As: X.Y.Z`
- 留 `-` 時，腳本讀公開倉庫目前的 manifest，把 patch 加 1
- 不要在 commit 訊息裡自己寫 `Release-As`，腳本會拒絕

同步用的 commit 訊息必須是 `feat:` 或 `fix:`，release-please 才會開新的發版 PR。`docs:`、`chore:`、`build:` 通常只更新檔案，不開新版。

## 什麼變更算破壞性

下列變更會讓既有下游對不上，公開版應升主版號：

- STIX 物件 id 改變
- 自身參照的 `source_name` 改變
- `phase_name` 或戰術 `x_mitre_shortname` 改變
- 移除手法，或重新編號手法
- `attack-pattern` 的 `name` 格式改變
- 移除下游正在使用的自訂欄位

只新增手法、補描述、補連結，通常不是破壞性變更。若下游把名稱或舊 id 當穩定鍵，仍應先看 [升級說明](/i18n/zh_TW/UPGRADING.md)。

## 步驟

### 1. 在開發倉庫合併

1. 從最新 `main` 開分支，完成修改與本機驗證。
2. 開 PR，通過檢查與審查後合併進 `main`。
3. 確認這次要公開的資料已在開發倉庫的 `main`。

本機建置：

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli build -R data --clean --output-dir out
```

開發倉庫自己的 release-please 可能會再開內部發版 PR。這不是公開發布的必要條件。Asset Sync 從你選的 branch 或 tag 拷檔。

### 2. 觸發同步

在 GitHub 網頁：

1. 打開 `fist-framework-dev` → **Actions** → **Asset Sync** → **Run workflow**
2. **Use workflow from** 選已含目前 `sync.yml` 的 ref，通常是 `main`
3. 填寫輸入後執行

| 輸入 | 填什麼 |
| --- | --- |
| `target_repository` | `fist-framework` |
| `co_authors` | 不需要就填 `-` |
| `commit_message` | 預設 `feat: :rocket: sync framework assets to production`。必須符合 commit 訊息規則，且不要寫 `Release-As` |
| `release_as` | 這次要發的公開版號，例如下一個主版號。留 `-` 則只把目前公開版的 patch 加 1 |
| `action` | 先選 `sync` |

終端機：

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

把 `X.Y.Z` 換成這次要發的公開版號。這條指令會觸發 workflow，只有負責發布的人可以執行。

同步成功後：

- 公開倉庫 `main` 應出現一筆同步 commit
- commit footer 應有 `Release-As: X.Y.Z`
- 此時通常還沒有新的 GitHub Release

### 3. 檢查公開倉庫的發版 PR

同步後，公開倉庫的 release-please 應開出標題類似 `chore(main): :bookmark: release X.Y.Z` 的 PR。

合併前確認：

- CHANGELOG 與 `pyproject.toml` 的 version 是這次要發的版號
- 這次要公開的資料檔已在公開倉庫
- 若版號不是預期值，先不要合，回頭查同步 commit 的 `Release-As`

### 4. 合併發版 PR

在公開倉庫合併該發版 PR。合併後應出現對應的 tag 與 GitHub Release。

### 5. 文件站部署

公開倉庫的 **Pages Build and Deploy** 在 Release 發布後執行，不是每一次 push 都跑。它會：

1. checkout 該 tag
2. 建置資料與網站
3. 把 `bundle.json` 上傳到該 Release
4. 部署 GitHub Pages

### 6. 發版後驗證

- [ ] 公開文件站看得到這次的版本號
- [ ] 該 Release 可下載 `bundle.json`
- [ ] 若這次改了物件 id，`docs/migration/stix-id-map.md` 仍可對上新舊 id
- [ ] 中文頁與英文頁都能打開，沒有明顯缺頁

## 同步會覆蓋哪些檔

`sync.sh` 會把開發倉庫的檔案同步到公開倉庫，並改寫部分文件與設定裡的倉庫名稱與 Pages 網址。

不會同步的路徑：

- `.cursor/*`
- `.github/**/preview.*`
- `.github/**/sync.*`
- `.github/copilot-instructions.md`
- `.github/dependabot.yml`
- `.github/scripts/_*`
- `.vscode/*`
- `CHANGELOG.md`
- `CITATION.cff`
- 公開倉庫若已有 `.github/release-please/.release-please-manifest.json`，也不覆蓋

因此公開倉庫的 CHANGELOG、CITATION 與版號清單會留在公開倉庫自己維護。

## 常見錯誤

| 現象 | 可能原因 | 怎麼辦 |
| --- | --- | --- |
| 公開倉庫檔案更新了，但沒有新 Release | 同步 commit 用了 `docs:`、`chore:` 或 `build:` | 再同步一次，訊息改用 `feat:` 或 `fix:`，並填 `release_as` |
| 發版 PR 的版號不是預期值 | `release_as` 留了 `-`，或填錯 | 不要合。用正確的 `release_as` 再同步 |
| 同步失敗，提示 Duplicate tag | `release_as` 指到公開倉庫已存在的 tag | 改成尚未使用的版號 |
| 同步失敗，提示 commit 訊息不符 | 訊息不符合 ruleset | 改成合格的 `feat:` 或 `fix:` 主旨 |
| 同步失敗，提示不要在 footer 寫 `Release-As` | 把版號寫進了 `commit_message` | 版號只填 `release_as` |
| 預覽頁 404 | PR 剛建立，或 PR 仍是 draft | 等部署完成。draft、release-please、dependabot 的 PR 不會建預覽 |
| Asset Sync 權限失敗 | 缺少同步用的 App 憑證 | 請有組織權限的人處理。不要把金鑰寫進倉庫 |
| 公開站沒有這次新增的資料 | **Use workflow from** 選到舊 ref | 改選已含該資料的 branch 或 tag |

## PyPI

公開倉庫目前沒有設定 PyPI 發佈憑證。`PyPI Publish` workflow 會在 Release 發布後執行，但最近幾次都失敗。套件預計改名後再恢復發佈。

在恢復之前，不要把 PyPI 安裝當成可用的取得方式。請從原始碼使用，見 [套件說明](/i18n/zh_TW/src/README.md)。
