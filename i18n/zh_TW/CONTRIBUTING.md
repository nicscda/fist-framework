# 如何貢獻

[![English](https://img.shields.io/badge/lang-English-blue)](/i18n/en_US/CONTRIBUTING.md)
[![繁體中文](https://img.shields.io/badge/lang-繁體中文-red)](/i18n/zh_TW/CONTRIBUTING.md)

請先讀本篇與[行為準則](https://www.contributor-covenant.org/zh-tw/version/2/1/code-of-conduct)。

> [!IMPORTANT]
>
> 提交貢獻即表示您擔保：
>
> (一) 您為該貢獻之原始著作人，或已取得合法授權；
> (二) 您同意依專案之 [LICENSE](/LICENSE) 授權您的貢獻。
>
> 詳情請參閱[開發者原創證書 (DCO)](https://developercertificate.org)。

## 議題討論

請從[清單](https://github.com/nicscda/fist-framework/issues/new/choose)選擇合適的主題。

## 開發測試

需要 Git、Python 3.12 以上、uv。本機建網站還需要 Ruby，版本見 `.ruby-version`。

若系統沒有 `python` 指令，使用 `python3`。`pyproject.toml` 要求 uv `==0.12.1`。若本機 uv 版本不同，改用 `uvx uv@0.12.1`。

目前請從原始碼執行命令列工具：

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli --help
```

不要依賴 `fist` 指令或 PyPI 安裝。現況見 [套件說明](/i18n/zh_TW/src/README.md)。

### 工作流程

1. 從最新 `main` 開分支。分支名稱必須是 `feature/`、`bugfix/`、`hotfix/` 或 `test/` 開頭，後面只能用小寫英數與連字號。

2. 新增資料。互動指令的 `--output-dir` 預設是 `out`。要寫進 `data/`，必須加上 `--output-dir data`：

   ```sh
   uvx uv@0.12.1 run --frozen python3 -m src.cli add -R data --output-dir data
   ```

   也可以複製 [範本](/i18n/zh_TW/templates/) 後手動編輯。

3. 本機建置：

   ```sh
   uvx uv@0.12.1 run --frozen python3 -m src.cli build -R data --clean --output-dir out
   ```

4. 若要預覽網站，先組成 `site/`，再用 Ruby 或官方 `ruby:4.0.5` 映像建置。步驟見 [開發手冊](/i18n/zh_TW/HANDBOOK.md)。

`make start` 會呼叫本機的 `uv`。若本機 uv 不是 `0.12.1`，這個目標會失敗。

## 提交變更

請建立 [PR](https://github.com/nicscda/fist-framework/compare)，並使用倉庫提供的 PR 範本。

PR 標題與 commit 訊息須符合：

- 類型為 `build`、`chore`、`ci`、`docs`、`feat`、`fix`、`perf`、`refactor`、`revert`、`style`、`test`
- 主旨以小寫英文字母開頭
- 主旨最多約 50 個字元
- 主旨結尾不是句點

PR 內文必須包含四個段落：說明、變更類型、驗證測試、自我檢核。說明與驗證測試不可空白。變更類型至少勾一項。自我檢核必須全部勾選。

合併 `main` 需要核准、必要檢查 `Lint Code` 與 `Check PR Body`，以及預覽部署 `github-preview-pages`。完整規則見 [開發手冊](/i18n/zh_TW/HANDBOOK.md)。

要把變更發到公開倉庫，見 [發布流程](/i18n/zh_TW/RELEASE.md)。從 1.x 升級，見 [升級說明](/i18n/zh_TW/UPGRADING.md)。
