#!/usr/bin/env python3
"""Label techniques with the chosen local-model prompt. Summaries stay local."""

from __future__ import annotations

import argparse
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any
from urllib import request as urlreq

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = "http://127.0.0.1:8000/v1"
MODEL = "nvidia/GLM-5.3-Flash-FP4-Local"
PLACEHOLDER = "{{TECHNIQUE_CATALOG}}"

PLATFORMS = ["android", "linux", "macos", "windows"]
CHANNELS = [
    "LINE",
    "Facebook",
    "Instagram",
    "Threads",
    "Telegram",
    "TikTok",
    "YouTube",
    "微信",
    "其他通訊軟體",
    "其他社群平台",
    "交友軟體",
    "電商或拍賣平台",
    "遊戲或遊戲交易平台",
    "電話",
    "簡訊",
    "電子郵件",
    "網站",
    "手機App",
    "實體面對面",
    "實體郵件",
    "其他",
]
PAYMENTS = [
    "銀行轉帳匯款",
    "ATM轉帳",
    "無卡提款或存款",
    "現金面交",
    "信用卡刷卡",
    "虛擬貨幣",
    "點數卡或禮品卡",
    "電子支付",
    "超商代碼繳費",
    "貨到付款",
    "黃金或貴重物品",
    "支票",
    "寄送金融卡或帳戶",
    "其他",
]
IMPERSONATED = [
    "檢警或司法機關",
    "其他政府機關",
    "銀行或金融機構",
    "電商或物流客服",
    "投資顧問或投顧",
    "名人",
    "親友或熟人",
    "公司主管或同事",
    "賣家",
    "買家",
    "雇主或人資",
    "網友或戀人",
    "應召或色情業者",
    "慈善機構",
    "其他",
]


def enum_list(values: list[str], max_items: int) -> dict[str, Any]:
    return {
        "type": "array",
        "items": {"type": "string", "enum": values},
        "maxItems": max_items,
    }


def load_yaml_dir(folder: Path) -> list[dict[str, Any]]:
    return [
        yaml.safe_load(path.read_text(encoding="utf-8"))
        for path in sorted(folder.glob("*.yaml"))
    ]


def short_text(text: str) -> str:
    compact = " ".join((text or "").split())
    compact = compact.rstrip("。…")
    if len(compact) <= 45:
        return compact
    return compact[:45] + "…"


def catalog() -> tuple[str, list[str]]:
    tactics = {
        item["id"]: item.get("name", item["id"])
        for item in load_yaml_dir(ROOT / "data" / "tactics")
    }
    techniques = load_yaml_dir(ROOT / "data" / "techniques")
    techniques.sort(key=lambda item: (item.get("tactic_id", ""), item["id"]))
    lines: list[str] = []
    current = None
    ids: list[str] = []
    for item in techniques:
        technique_id = item["id"]
        ids.append(technique_id)
        tactic_id = item.get("tactic_id", "")
        if tactic_id != current:
            current = tactic_id
            lines.append(f"\n## {tactic_id} {tactics.get(tactic_id, tactic_id)}")
        indent = "  " if "." in technique_id else ""
        lines.append(
            f"{indent}{technique_id} {item.get('name', technique_id)}："
            f"{short_text(item.get('description', ''))}"
        )
    return "\n".join(lines), ids


def schema(ids: list[str]) -> dict[str, Any]:
    return {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "techniques": {
                "type": "array",
                "maxItems": 12,
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "id": {"type": "string", "enum": ids},
                        "ev": {"type": "string", "minLength": 2, "maxLength": 24},
                    },
                    "required": ["id", "ev"],
                },
            },
            "platforms": enum_list(PLATFORMS, 2),
            "channels": enum_list(CHANNELS, 5),
            "payment": enum_list(PAYMENTS, 4),
            "impersonated": enum_list(IMPERSONATED, 3),
            "gaps": {
                "type": "array",
                "items": {"type": "string", "minLength": 2, "maxLength": 24},
                "maxItems": 3,
            },
        },
        "required": [
            "techniques",
            "platforms",
            "channels",
            "payment",
            "impersonated",
            "gaps",
        ],
    }


def prompt_text() -> str:
    raw = (HERE / "label_prompt.md").read_text(encoding="utf-8")
    start = raw.find("```text\n")
    end = raw.rfind("\n```")
    body = raw[start + 8 : end] if start >= 0 and end > start else raw
    catalog_text, _ids = catalog()
    filled = body.replace(PLACEHOLDER, catalog_text)
    if PLACEHOLDER in filled:
        raise SystemExit("technique catalog placeholder was not replaced")
    return filled


def call(messages: list[dict[str, str]], sch: dict[str, Any]) -> dict[str, Any]:
    body = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0,
        "max_tokens": 1350,
        "structured_outputs": {"json": sch, "whitespace_pattern": ""},
        "chat_template_kwargs": {"reasoning_effort": "low"},
        "thinking_token_budget": 150,
    }
    req = urlreq.Request(
        BASE + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urlreq.urlopen(req, timeout=900) as response:
        payload = json.load(response)
    message = payload["choices"][0]["message"]
    text = message.get("content") or ""
    return json.loads(text)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", required=True, help="local JSONL with id,summary")
    parser.add_argument("--ids", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--conc", type=int, default=16)
    args = parser.parse_args()
    if not BASE.startswith("http://127.0.0.1"):
        raise SystemExit("labeling is allowed only on 127.0.0.1")

    catalog_text, ids = catalog()
    del catalog_text
    system_prompt = prompt_text()
    sch = schema(ids)
    wanted = [
        line.strip()
        for line in Path(args.ids).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    cases = {}
    with Path(args.cases).open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if row["id"] in set(wanted):
                cases[row["id"]] = row

    done = set()
    out_path = Path(args.out)
    if out_path.exists():
        kept = []
        for line in out_path.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if row.get("ok"):
                done.add(row["id"])
                kept.append(json.dumps(row, ensure_ascii=False))
        out_path.write_text("\n".join(kept) + ("\n" if kept else ""), encoding="utf-8")

    todo = [case_id for case_id in wanted if case_id not in done]
    print(f"total={len(wanted)} done={len(done)} todo={len(todo)}", flush=True)
    lock = threading.Lock()
    handle = out_path.open("a", encoding="utf-8")
    started = time.time()
    counts = [0, 0]

    def work(case_id: str) -> None:
        error = None
        record: dict[str, Any]
        for attempt in range(3):
            try:
                output = call(
                    [
                        {"role": "system", "content": system_prompt},
                        {
                            "role": "user",
                            "content": "摘要：" + cases[case_id]["summary"],
                        },
                    ],
                    sch,
                )
                record = {"id": case_id, "ok": True, "out": output}
                break
            except Exception as exc:  # noqa: BLE001
                error = repr(exc)[:300]
                time.sleep(5 * (attempt + 1))
        else:
            record = {"id": case_id, "ok": False, "err": error}
        with lock:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            handle.flush()
            counts[0] += 1
            counts[1] += 0 if record["ok"] else 1
            if counts[0] % 50 == 0 or counts[0] == len(todo):
                elapsed = time.time() - started
                rate = counts[0] / elapsed * 60 if elapsed else 0
                print(
                    f"{counts[0]}/{len(todo)} fail={counts[1]} rate={rate:.1f}/min",
                    flush=True,
                )

    with ThreadPoolExecutor(args.conc) as pool:
        list(pool.map(work, todo))
    handle.close()
    print("finished", flush=True)


if __name__ == "__main__":
    main()
