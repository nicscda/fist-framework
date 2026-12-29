# 標註與彙總程式

本目錄收錄產生本證據包所用的程式、最後選用的提示與 v3 定義。
程式不含本機路徑，也不含案件摘要原文。
案件摘要只應留在執行環境，由呼叫端以參數傳入，不得寫進本倉庫。

## 程式

- `make_subset.py`：依案件類型分層抽樣。輸入是只有 `id` 與 `case_type` 的 CSV，不含摘要。
- `label.py`：用做法 D 的提示標註手法。只連 `127.0.0.1`。輸入是含 `id` 與 `summary` 的 JSONL，該檔不得放入本倉庫。
- `classify.py`：用 v3 定義做九大分類。只連 `127.0.0.1`。輸入同樣是含摘要的 JSONL，不得放入本倉庫。
- `aggregate.py`：讀取本證據包內的標註、類型索引與對照表，重算加權分布與網站用彙總。
- `label_prompt.md`：最後選用的手法標註提示。手法清單以 `{{TECHNIQUE_CATALOG}}` 占位。
- `classify_prompt.md`：分類提示前言。
- `definitions_v3.md`：分類用的 v3 定義全文。

## 執行順序

1. 準備不含摘要的案件索引 CSV，以及只留在本機的摘要 JSONL。
2. 執行 `make_subset.py`，得到子集案件編號。
3. 執行 `label.py`，對子集摘要做手法標註。
4. 執行 `classify.py`，對同一批摘要做九大分類。
5. 把公開欄位寫入上層的 `labels.jsonl` 與 `subset_types.csv` 後，執行 `aggregate.py`。

範例：

```bash
python3 programs/make_subset.py --cases case_index.csv --out subset_ids.txt
python3 programs/label.py --cases local_summaries.jsonl --ids subset_ids.txt --out labels_raw.jsonl
python3 programs/classify.py --cases local_summaries.jsonl --ids subset_ids.txt --out categories_raw.jsonl
python3 programs/aggregate.py
```

`aggregate.py` 只讀本證據包已公開的檔案，可在沒有摘要的環境重跑。
