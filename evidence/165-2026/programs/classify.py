#!/usr/bin/env python3
"""Classify local case summaries into the nine categories."""

from __future__ import annotations

import argparse
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any
from urllib import request as urlreq

HERE = Path(__file__).resolve().parent
BASE = "http://127.0.0.1:8000/v1"
MODEL = "nvidia/GLM-5.3-Flash-FP4-Local"
NINE = [
    "CHARITY",
    "INVESTMENT",
    "JOBS_AND_EMPLOYMENT",
    "MONEY_MULES",
    "PRODUCT_AND_SERVICE",
    "ROMANCE",
    "UNEXPECTED_MONEY",
    "IMPERSONATION",
    "THREAT_AND_EXTORTION",
    "OTHER",
]
SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "primary": {"type": "string", "enum": NINE},
        "secondary": {"type": "string", "enum": NINE + [""]},
    },
    "required": ["primary", "secondary"],
}


def prompt_text() -> str:
    raw = (HERE / "classify_prompt.md").read_text(encoding="utf-8")
    start = raw.find("```text\n")
    end = raw.find("\n```", start + 8)
    preface = raw[start + 8 : end] if start >= 0 and end > start else raw
    definitions = (HERE / "definitions_v3.md").read_text(encoding="utf-8")
    return preface + "\n\n" + definitions


def call(messages: list[dict[str, str]]) -> dict[str, Any]:
    body = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0,
        "max_tokens": 280,
        "structured_outputs": {"json": SCHEMA, "whitespace_pattern": ""},
        "chat_template_kwargs": {"reasoning_effort": "low"},
        "thinking_token_budget": 80,
    }
    req = urlreq.Request(
        BASE + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urlreq.urlopen(req, timeout=300) as response:
        payload = json.load(response)
    message = payload["choices"][0]["message"]
    text = (
        message.get("content")
        or message.get("reasoning")
        or message.get("reasoning_content")
        or ""
    )
    output = json.loads(text)
    if output["secondary"] == output["primary"]:
        output["secondary"] = ""
    return output


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", required=True, help="local JSONL with id,summary")
    parser.add_argument("--ids", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--conc", type=int, default=16)
    args = parser.parse_args()
    if not BASE.startswith("http://127.0.0.1"):
        raise SystemExit("classification is allowed only on 127.0.0.1")

    system_prompt = prompt_text()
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
                    ]
                )
                record = {"id": case_id, "ok": True, "out": output}
                break
            except Exception as exc:  # noqa: BLE001
                error = repr(exc)[:300]
                time.sleep(3 * (attempt + 1))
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
