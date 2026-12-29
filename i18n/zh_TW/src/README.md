# FIST 命令列工具

[![English](https://img.shields.io/badge/lang-English-blue)](/i18n/en_US/src/README.md)
[![繁體中文](https://img.shields.io/badge/lang-繁體中文-red)](/i18n/zh_TW/src/README.md)

這個套件讀取框架 YAML，驗證資料，並產生 STIX bundle 與網站用 JSON。

## 目前如何安裝

PyPI 發佈目前不可用。公開倉庫沒有設定發佈憑證，發佈 workflow 會失敗。套件預計改名後再恢復發佈。

請從本倉庫原始碼使用。需要 Python 3.12 以上，以及 uv `0.12.1`。若本機 uv 版本不同，改用 `uvx uv@0.12.1`。

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli --help
```

目前從原始碼安裝後，`fist` 指令可能無法匯入套件。請使用 `python3 -m src.cli`。若系統沒有 `python` 指令，不要改寫成 `python`。

## 使用範例

在倉庫根目錄：

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli add -R data --output-dir data
uvx uv@0.12.1 run --frozen python3 -m src.cli build -R data --clean --output-dir out
```

`add` 是互動指令。`--output-dir` 預設是 `out`。要把新檔寫進 `data/`，必須加上 `--output-dir data`。

建置成功後，STIX bundle 在 `out/bundle.json`。

新增需要穩定 STIX id 的物件後：

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli allocate-ids -R data
```

## 組態

當多個來源提供相同設定時，CLI 依照以下優先順序決定最終值（由高至低）：

| 優先序 | 來源 | 設定方式 | 範例 |
| --- | --- | --- | --- |
| 1 | CLI 選項 | 指令參數 | `--base-url <URL>` |
| 2 | 環境變數 | 系統或 CI | `FIST_BASE_URL=<URL>` |
| 3 | 自訂 `.env` | 透過環境變數檔 | `FIST_BASE_URL=<URL>` |
| 4 | 自訂 YAML | 透過設定檔 | `base_url: <URL>` |
| 5 | 預設值 | 內建 | 依欄位而異 |

### 核心環境變數

| 變數 | 預設值 | 說明 |
| --- | --- | --- |
| `FIST_YAML_FILE` | | 自訂設定檔路徑 |
| `FIST_PROJECT_NAME` | `FIST` | 框架識別碼。匯出時會轉成小寫連字號，作為 `source_name` 與 `kill_chain_name` |
| `FIST_BASE_URL` | `https://nicscda.github.io/fist-framework` | 網站基礎網址 |
| `FIST_SUBFOLDER` | | 輸出子目錄與網站子路徑。留空表示根目錄 |
| `FIST_ARTIFACT` | `bundle.json` | 輸出的 STIX bundle 檔名 |
| `LANGUAGE` | | 介面語言。支援 `en` 與 `zh_TW` |

## 常用指令

| 指令 | 說明 | 主要選項 |
| --- | --- | --- |
| `add` | 互動式建立框架資料檔 | `-R`、`--output-dir`、`--auto-increment/--no-auto-increment` |
| `allocate-ids` | 為需要穩定 UUIDv4 的 STIX 物件配發 id | `-R` |
| `build` | 驗證資料並輸出 STIX bundle 與網站 JSON | `-R`、`--output-dir`、`--clean/--no-clean`、`--allocate-ids` |
| `config` | 管理本地設定檔 | `list`、`edit`、`reset` |
| `transl` | 管理多語系翻譯 | `--build/--no-build`、`--compile/--no-compile` |

查看詳細選項：

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli --help
uvx uv@0.12.1 run --frozen python3 -m src.cli build --help
```

`transl` 需要 GNU gettext，包含 `xgettext`、`msginit`、`msgfmt`。
